"""Small local smoke suite; uses a temporary database and never opens app.db."""
from __future__ import annotations

import atexit
import os
import sys
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent
TEMP = tempfile.TemporaryDirectory(prefix="chemvision-test-")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{Path(TEMP.name) / 'test.db'}")
os.environ.setdefault("UPLOAD_DIR", str(Path(TEMP.name) / "uploads"))
os.environ.setdefault("JWT_SECRET_KEY", "test-only-secret-not-for-production-1234567890")
os.environ.setdefault("FRONTEND_ORIGINS", "http://testserver")
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
if str(ROOT / "ml") not in sys.path:
    sys.path.insert(0, str(ROOT / "ml"))


def _cleanup_smoke_temp():
    try:
        from app.database import engine
        engine.dispose()
    except Exception:
        pass
    TEMP.cleanup()


atexit.register(_cleanup_smoke_temp)

from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402
from app.main import app  # noqa: E402
from app.services.molecule_lookup import validate_smiles  # noqa: E402
from app.services.reaction_processor import match_common_reaction, normalize_ocr_text, parse_equation, _recover_curated_equation  # noqa: E402
from app.services.reaction_processor import _matched_result  # noqa: E402
from app.services.common_reactions import COMMON_REACTIONS  # noqa: E402
from app.services.molecule_service import build_visualization_data  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import Reaction  # noqa: E402
from audit_dataset import audit_split  # noqa: E402


class ChemVisionSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.auth_headers = None

    def test_dataset_manifest_accounting_and_split_coverage(self):
        train = audit_split(ROOT / "CHEMVISION.v7i.coco", "train")
        valid = audit_split(ROOT / "CHEMVISION.v7i.coco", "valid")
        test = audit_split(ROOT / "CHEMVISION.v7i.coco", "test")
        self.assertEqual((train["manifest_images"], train["included_samples"], train["excluded_samples"]), (153, 153, 0))
        self.assertEqual((valid["manifest_images"], valid["included_samples"], valid["excluded_samples"]), (14, 14, 0))
        self.assertEqual((test["manifest_images"], test["included_samples"], test["excluded_samples"]), (54, 54, 0))
        self.assertEqual(valid["canonical_class_counts"].get("Iodoform Reaction"), 3)

    def test_rdkit_validation_and_geometry(self):
        molecule = validate_smiles("C", "methane")
        self.assertEqual(molecule["formula"], "CH4")
        geometry = molecule["visualization_data"]["molecules"]["reactants"][0]
        self.assertEqual(len(geometry["atoms"]), 5)
        self.assertEqual(len(geometry["bonds"]), 4)
        with self.assertRaises(ValueError):
            validate_smiles("not-a-smiles")

    def test_simple_reaction_equation_match_and_filename_conflict_rejection(self):
        equation = parse_equation(normalize_ocr_text("CH₄ + 2O₂ → CO₂ + 2H₂O"))
        self.assertIsNotNone(equation)
        matched = match_common_reaction(equation["equation"], "upload.png", equation)
        self.assertEqual(matched["reaction_name"], "Methane Combustion")

        unbalanced = parse_equation("CH4 + O2 -> CO2 + H2O")
        self.assertIsNone(
            match_common_reaction(unbalanced["equation"], "methane_combustion.png", unbalanced)
        )

    def test_curated_equations_match_and_build_3d_data(self):
        self.assertGreaterEqual(len(COMMON_REACTIONS), 17)
        for reaction in COMMON_REACTIONS:
            with self.subTest(reaction=reaction["reaction_name"]):
                parsed = parse_equation(normalize_ocr_text(reaction["equation"]))
                self.assertIsNotNone(parsed)
                matched = match_common_reaction(parsed["equation"], "upload.png", parsed)
                self.assertEqual(matched["reaction_name"], reaction["reaction_name"])
                data = build_visualization_data(matched)
                self.assertEqual(data["engine"], "rdkit")
                self.assertTrue(data["molecules"]["reactants"])
                self.assertTrue(data["molecules"]["products"])

    def test_ocr_lookalike_recovery_is_limited_to_a_clear_curated_match(self):
        self.assertEqual(
            _recover_curated_equation("CHBCOOH + CZHSOH -> CHBCOOC2HS5 + H2O")["reaction_name"],
            "Fischer Esterification",
        )
        self.assertEqual(
            _recover_curated_equation("2H202 -> 2H2O + O2")["reaction_name"],
            "Hydrogen Peroxide Decomposition",
        )
        self.assertIsNone(_recover_curated_equation("CH4 + Cl2 -> CH3Cl + HCl"))

    def test_recognized_reaction_upload_persists_for_visualizer(self):
        signup = self.client.post("/api/auth/signup", json={
            "full_name": "Reaction Upload Student", "email": "reaction.upload@example.com", "password": "StrongPass123"
        })
        headers = {"Authorization": f"Bearer {signup.json()['access_token']}"}
        result = _matched_result(
            COMMON_REACTIONS[0], "CH4 + 2O2 -> CO2 + 2H2O", 0.99, "formula_match"
        )
        image_bytes = BytesIO()
        Image.new("RGB", (12, 12), "white").save(image_bytes, format="PNG")
        image_bytes.seek(0)

        with patch("app.routes.reactions.process_reaction_image", return_value=result):
            uploaded = self.client.post(
                "/api/reactions/upload", headers=headers,
                files={"file": ("combustion.png", image_bytes.getvalue(), "image/png")},
            )
        self.assertEqual(uploaded.status_code, 201, uploaded.text)
        reaction_id = uploaded.json()["id"]
        self.assertEqual(uploaded.json()["equation"], "CH4 + 2O2 -> CO2 + 2H2O")
        self.assertEqual(uploaded.json()["visualization_data"]["engine"], "rdkit")

        opened = self.client.get(f"/api/reactions/{reaction_id}", headers=headers)
        self.assertEqual(opened.status_code, 200, opened.text)
        self.assertEqual(opened.json()["id"], reaction_id)
        self.assertEqual(len(opened.json()["visualization_data"]["molecules"]["reactants"]), 2)

    def test_api_auth_learning_and_profile_persistence(self):
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["database"], "available")

        signup = self.client.post("/api/auth/signup", json={
            "full_name": "Smoke Student", "email": "cv.smoke@example.com", "password": "StrongPass123"
        })
        self.assertEqual(signup.status_code, 201, signup.text)
        token = signup.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        self.assertEqual(self.client.get("/api/profile", headers=headers).status_code, 200)

        private_image = Path(os.environ["UPLOAD_DIR"]) / "owned.png"
        private_image.parent.mkdir(parents=True, exist_ok=True)
        private_image.write_bytes(b"private test image")
        with SessionLocal() as db:
            reaction = Reaction(
                user_id=signup.json()["user"]["id"],
                reaction_name="Private test reaction",
                image_path="/uploads/owned.png",
                requires_verification=True,
            )
            db.add(reaction)
            db.commit()
            db.refresh(reaction)
            reaction_id = reaction.id
        own_reaction = self.client.get(f"/api/reactions/{reaction_id}", headers=headers)
        self.assertEqual(own_reaction.status_code, 200)
        self.assertEqual(own_reaction.json()["image_path"], f"/api/reactions/{reaction_id}/image")
        own_image = self.client.get(own_reaction.json()["image_path"], headers=headers)
        self.assertEqual(own_image.status_code, 200)
        self.assertEqual(own_image.content, b"private test image")
        self.assertEqual(self.client.get("/uploads/owned.png").status_code, 404)

        second_signup = self.client.post("/api/auth/signup", json={
            "full_name": "Second Student", "email": "second.smoke@example.com", "password": "StrongPass123"
        })
        other_headers = {"Authorization": f"Bearer {second_signup.json()['access_token']}"}
        denied = self.client.get(f"/api/reactions/{reaction_id}/image", headers=other_headers)
        self.assertEqual(denied.status_code, 404)
        removed = self.client.delete(f"/api/reactions/{reaction_id}", headers=headers)
        self.assertEqual(removed.status_code, 204)
        self.assertFalse(private_image.exists())

        cards = self.client.get("/api/flashcards", headers=headers)
        self.assertEqual(cards.status_code, 200, cards.text)
        self.assertTrue(cards.json())
        card = cards.json()[0]
        reviewed = self.client.post(f"/api/flashcards/{card['id']}/review", headers=headers, json={"state": "known", "correct": True})
        self.assertEqual(reviewed.status_code, 200, reviewed.text)
        self.assertEqual(reviewed.json()["review_count"], 1)

        questions = self.client.get("/api/quizzes/questions?limit=1", headers=headers)
        self.assertEqual(questions.status_code, 200, questions.text)
        question = questions.json()[0]
        submitted = self.client.post("/api/quizzes/submit", headers=headers, json={
            "topic": question["topic"], "difficulty": question["difficulty"],
            "answers": [{"question_id": question["id"], "choice_id": question["choices"][0]["id"]}],
        })
        self.assertEqual(submitted.status_code, 201, submitted.text)
        self.assertEqual(submitted.json()["total_questions"], 1)
        progress = self.client.get("/api/profile/progress", headers=headers)
        self.assertEqual(progress.status_code, 200, progress.text)
        self.assertEqual(progress.json()["total_quizzes_attempted"], 1)
        self.assertEqual(progress.json()["flashcards_reviewed"], 1)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
