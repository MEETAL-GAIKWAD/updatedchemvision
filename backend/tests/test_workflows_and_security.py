"""Comprehensive end-to-end API workflow, chemistry validation, and security tests."""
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
TEMP = tempfile.TemporaryDirectory(prefix="chemvision-wf-test-")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{Path(TEMP.name) / 'wf_test.db'}")
os.environ.setdefault("UPLOAD_DIR", str(Path(TEMP.name) / "uploads"))
os.environ.setdefault("JWT_SECRET_KEY", "test-only-secret-not-for-production-1234567890")
os.environ.setdefault("FRONTEND_ORIGINS", "http://testserver")
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))


def _cleanup():
    try:
        from app.database import engine
        engine.dispose()
    except Exception:
        pass
    TEMP.cleanup()


atexit.register(_cleanup)

from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402
from app.main import app  # noqa: E402
from app.core.config import Settings  # noqa: E402


class WorkflowAndSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        res_a = cls.client.post("/api/auth/signup", json={
            "full_name": "Workflow User A",
            "email": "wf.user.a@example.com",
            "password": "StrongPassword123!",
        })
        assert res_a.status_code == 201, res_a.text
        cls.user_a = res_a.json()["user"]
        cls.headers_a = {"Authorization": f"Bearer {res_a.json()['access_token']}"}

        res_b = cls.client.post("/api/auth/signup", json={
            "full_name": "Workflow User B",
            "email": "wf.user.b@example.com",
            "password": "StrongPassword123!",
        })
        assert res_b.status_code == 201, res_b.text
        cls.headers_b = {"Authorization": f"Bearer {res_b.json()['access_token']}"}

    def test_workflow_a_upload_ocr_correct_visualize_history_and_isolation(self):
        img = BytesIO()
        Image.new("RGB", (64, 64), "white").save(img, format="PNG")
        with patch("app.services.hybrid_resolver.extract_reaction_from_image", return_value={
            "ocr_available": True, "raw_text": "CH4 + O2 -> ?", "normalized_text": "CH4 + O2 -> ?",
            "confidence": 0.41, "segments": [], "parsed_equation": None,
            "parsed_conditions": {}, "needs_user_review": True,
        }):
            up = self.client.post(
                "/api/reactions/upload",
                headers=self.headers_a,
                files={"file": ("uncertain.png", img.getvalue(), "image/png")},
            )
        self.assertEqual(up.status_code, 201, up.text)
        rxn_id = up.json()["id"]
        self.assertEqual(up.json()["prediction_source"], "UNSUPPORTED_INPUT")
        self.assertTrue(up.json()["requires_verification"])

        # User B cannot view, image-fetch, reanalyze, or delete User A's reaction
        self.assertEqual(self.client.get(f"/api/reactions/{rxn_id}", headers=self.headers_b).status_code, 404)
        self.assertEqual(self.client.get(f"/api/reactions/{rxn_id}/image", headers=self.headers_b).status_code, 404)
        self.assertEqual(
            self.client.post(f"/api/reactions/{rxn_id}/reanalyze", headers=self.headers_b, json={"equation": "2H2 + O2 -> 2H2O"}).status_code,
            404,
        )
        self.assertEqual(self.client.delete(f"/api/reactions/{rxn_id}", headers=self.headers_b).status_code, 404)

        # User A corrects OCR equation -> USER_CORRECTED_INPUT + RDKit 3D
        fixed = self.client.post(
            f"/api/reactions/{rxn_id}/reanalyze",
            headers=self.headers_a,
            json={"equation": "CH4 + 2O2 -> CO2 + 2H2O"},
        )
        self.assertEqual(fixed.status_code, 200, fixed.text)
        fj = fixed.json()
        self.assertEqual(fj["prediction_source"], "USER_CORRECTED_INPUT")
        self.assertFalse(fj["requires_verification"])
        self.assertEqual(fj["visualization_data"]["engine"], "rdkit")

        # Present in User A history, absent in User B history
        hist_a = self.client.get("/api/reactions", headers=self.headers_a).json()
        hist_b = self.client.get("/api/reactions", headers=self.headers_b).json()
        self.assertTrue(any(item["id"] == rxn_id for item in hist_a))
        self.assertFalse(any(item["id"] == rxn_id for item in hist_b))

    def test_workflows_bcd_easy_medium_hard_demos_and_validation(self):
        demos = {
            "easy": "rxn_easy_acid_base_neutralization",
            "medium": "rxn_med_sn2_substitution",
            "hard": "rxn_hard_diels_alder",
        }
        for tier, rid in demos.items():
            an = self.client.post(
                "/api/reaction/analyze",
                headers=self.headers_a,
                json={"reaction_id": rid, "save_history": True},
            )
            self.assertEqual(an.status_code, 200, an.text)
            body = an.json()
            self.assertTrue(body["success"])
            self.assertEqual(body["difficulty"], tier)
            self.assertTrue(body["visualization_available"])
            self.assertEqual(body["visualization_data"]["engine"], "rdkit")

            val = self.client.post("/api/reaction/validate", json={"equation": body["equation"]})
            self.assertEqual(val.status_code, 200)
            vj = val.json()
            self.assertTrue(vj["valid"])
            self.assertEqual(vj["validation_levels"]["mechanism_validation"]["status"], "CURATED_MECHANISM_VERIFIED")

    def test_workflows_ef_quiz_validation_flashcards_studio_and_progress(self):
        qs = self.client.get("/api/quizzes/questions?difficulty=hard", headers=self.headers_a).json()
        self.assertTrue(qs)
        q0 = qs[0]

        # Duplicate question IDs -> 422
        dup = self.client.post("/api/quizzes/submit", headers=self.headers_a, json={
            "topic": q0["topic"], "difficulty": "hard",
            "answers": [
                {"question_id": q0["id"], "choice_id": q0["choices"][0]["id"]},
                {"question_id": q0["id"], "choice_id": q0["choices"][0]["id"]},
            ],
        })
        self.assertEqual(dup.status_code, 422)

        # Choice belonging to wrong/invalid ID -> 422
        bad_choice = self.client.post("/api/quizzes/submit", headers=self.headers_a, json={
            "topic": q0["topic"], "difficulty": "hard",
            "answers": [{"question_id": q0["id"], "choice_id": 999999}],
        })
        self.assertEqual(bad_choice.status_code, 422)

        # Valid submission
        sub = self.client.post("/api/quizzes/submit", headers=self.headers_a, json={
            "topic": q0["topic"], "difficulty": "hard",
            "answers": [{"question_id": q0["id"], "choice_id": q0["choices"][0]["id"]}],
        })
        self.assertEqual(sub.status_code, 201)

        # Flashcard review + revision mode
        cards = self.client.get("/api/flashcards", headers=self.headers_a).json()
        self.assertGreaterEqual(len(cards), 12)
        rev = self.client.post(f"/api/flashcards/{cards[0]['id']}/review", headers=self.headers_a, json={
            "state": "needs_revision", "correct": False,
        })
        self.assertEqual(rev.status_code, 200)
        rev_list = self.client.get("/api/flashcards?mode=revision", headers=self.headers_a).json()
        self.assertTrue(any(c["id"] == cards[0]["id"] for c in rev_list))

        # Studio validate & save (including RDKit properties + 2D SVG)
        val_mol = self.client.post("/api/studio/validate", headers=self.headers_a, json={"query": "CCO", "name": "Ethanol"})
        self.assertEqual(val_mol.status_code, 200)
        vj = val_mol.json()
        self.assertEqual(vj["formula"], "C2H6O")
        self.assertIn("exact_mass", vj["properties"])
        self.assertIn("ring_count", vj["properties"])
        self.assertIn("<svg", vj["visualization_data"]["molecules"]["reactants"][0]["svg_2d"])
        saved_mol = self.client.post("/api/studio/molecules", headers=self.headers_a, json={
            "name": "Ethanol", "smiles": "CCO", "source": "RDKit",
        })
        self.assertEqual(saved_mol.status_code, 201)

        # Vision sample images endpoint
        samples = self.client.get("/api/vision/samples")
        self.assertEqual(samples.status_code, 200)
        self.assertEqual(len(samples.json()["samples"]), 3)
        for item in samples.json()["samples"]:
            img_res = self.client.get(f"/api/vision/samples/{item['id']}")
            self.assertEqual(img_res.status_code, 200)
            self.assertEqual(img_res.headers["content-type"], "image/png")
            self.assertGreater(len(img_res.content), 200)
        self.assertEqual(self.client.get("/api/vision/samples/nonexistent").status_code, 404)

        # Profile progress reflects all actions and real learning streak
        prog = self.client.get("/api/profile/progress", headers=self.headers_a).json()
        self.assertGreaterEqual(prog["total_quizzes_attempted"], 1)
        self.assertGreaterEqual(prog["flashcards_reviewed"], 1)
        self.assertGreaterEqual(prog["saved_molecules"], 1)
        self.assertGreaterEqual(prog["saved_reactions"], 3)
        self.assertGreaterEqual(prog["learning_streak_days"], 1)

    def test_security_headers_upload_limits_and_production_config_guards(self):
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.headers.get("x-content-type-options"), "nosniff")
        self.assertEqual(health.headers.get("x-frame-options"), "SAMEORIGIN")

        # Empty upload rejected
        empty_up = self.client.post(
            "/api/vision/upload",
            headers=self.headers_a,
            files={"file": ("empty.png", b"", "image/png")},
        )
        self.assertEqual(empty_up.status_code, 400)

        # Production config rejects placeholder secret and non-HTTPS origins
        with patch.dict(os.environ, {
            "ENVIRONMENT": "production",
            "JWT_SECRET_KEY": "dev-only-change-this-secret",
            "FRONTEND_ORIGINS": "https://chemvision.example.com",
        }):
            with self.assertRaises(ValueError):
                Settings()

        with patch.dict(os.environ, {
            "ENVIRONMENT": "production",
            "JWT_SECRET_KEY": "a-very-strong-unique-production-secret-key-9999",
            "FRONTEND_ORIGINS": "http://localhost:8080",
        }):
            with self.assertRaises(ValueError):
                Settings()

        with patch.dict(os.environ, {
            "ENVIRONMENT": "production",
            "JWT_SECRET_KEY": "a-very-strong-unique-production-secret-key-9999",
            "FRONTEND_ORIGINS": "https://chemvision.example.com",
            "DATABASE_URL": "postgres://user:pass@dpg-host.render.com/chemvision",
        }):
            prod_settings = Settings()
            self.assertEqual(prod_settings.environment, "production")
            self.assertEqual(prod_settings.frontend_origins, ["https://chemvision.example.com"])
            self.assertTrue(prod_settings.database_url.startswith("postgresql+psycopg://"))

        # Render automatic RENDER_EXTERNAL_URL fallback when FRONTEND_ORIGINS is omitted
        with patch.dict(os.environ, {
            "ENVIRONMENT": "production",
            "JWT_SECRET_KEY": "a-very-strong-unique-production-secret-key-9999",
            "FRONTEND_ORIGINS": "",
            "RENDER_EXTERNAL_URL": "https://chemvision-ai.onrender.com/",
        }):
            render_settings = Settings()
            self.assertEqual(render_settings.frontend_origins, ["https://chemvision-ai.onrender.com"])

        # Same-origin frontend serving works while blocking sensitive backend/env files
        root_res = self.client.get("/", follow_redirects=False)
        self.assertIn(root_res.status_code, (200, 307))
        self.assertEqual(self.client.get("/home.html").status_code, 200)
        self.assertEqual(self.client.get("/visualizer.html").status_code, 200)
        self.assertEqual(self.client.get("/js/api.js").status_code, 200)
        self.assertEqual(self.client.get("/theme-polish.css").status_code, 200)
        self.assertEqual(self.client.get("/.env").status_code, 404)
        self.assertEqual(self.client.get("/render.yaml").status_code, 404)
        self.assertEqual(self.client.get("/backend/app.db").status_code, 404)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
