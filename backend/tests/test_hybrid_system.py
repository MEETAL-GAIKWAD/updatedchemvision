"""Comprehensive hybrid system & Part 14 verification suite (uses temporary SQLite DB)."""
from __future__ import annotations

import atexit
import math
import os
import sys
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent
TEMP = tempfile.TemporaryDirectory(prefix="chemvision-hybrid-test-")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{Path(TEMP.name) / 'hybrid_test.db'}")
os.environ.setdefault("UPLOAD_DIR", str(Path(TEMP.name) / "uploads"))
os.environ.setdefault("JWT_SECRET_KEY", "test-only-secret-not-for-production-1234567890")
os.environ.setdefault("FRONTEND_ORIGINS", "http://testserver")
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))


def _cleanup_temp():
    try:
        from app.database import engine
        engine.dispose()
    except Exception:
        pass
    TEMP.cleanup()


atexit.register(_cleanup_temp)

from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from app.main import app  # noqa: E402
from app.services.common_reactions import COMMON_REACTIONS  # noqa: E402
from app.services.ml_classifier import validate_model_prediction  # noqa: E402
from app.services.molecule_service import build_visualization_data  # noqa: E402
from chemistry.reaction_validator import validate_reaction_balance  # noqa: E402
from chemistry.smiles_validator import validate_smiles_string  # noqa: E402
from vision.condition_parser import parse_reaction_conditions  # noqa: E402


class HybridSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        signup = cls.client.post(
            "/api/auth/signup",
            json={
                "full_name": "Hybrid Tester",
                "email": "hybrid.tester@example.com",
                "password": "StrongPassword123!",
            },
        )
        assert signup.status_code == 201, signup.text
        cls.headers = {"Authorization": f"Bearer {signup.json()['access_token']}"}

    def test_01_all_curated_reactions_easy_medium_hard_individually(self):
        tiers = {t: 0 for t in ("easy", "medium", "hard")}
        for rxn in COMMON_REACTIONS:
            tiers[rxn["difficulty"]] += 1
            with self.subTest(reaction_id=rxn["reaction_id"]):
                # 1 & 2: Valid reactant & product SMILES
                for smi in rxn["smiles"]["reactants"] + rxn["smiles"]["products"]:
                    v = validate_smiles_string(smi)
                    self.assertTrue(v["valid"])

                # 3: Atom & charge balance
                bal = validate_reaction_balance(
                    rxn["smiles"]["reactants"],
                    rxn["smiles"]["products"],
                    rxn["coefficients"]["reactants"],
                    rxn["coefficients"]["products"],
                )
                self.assertTrue(bal["valid"], bal)

                # 4, 5, 6: RDKit 3D coordinates + bond info
                viz = build_visualization_data(rxn)
                self.assertEqual(viz["engine"], "rdkit")
                for mol in viz["molecules"]["reactants"] + viz["molecules"]["products"]:
                    self.assertTrue(mol["atoms"])
                    for atom in mol["atoms"]:
                        x, y, z = atom["position"]
                        self.assertTrue(all(math.isfinite(c) for c in (x, y, z)))

                # 7: Backend GET example + POST analyze + POST visualize
                ex_resp = self.client.get(f"/api/reaction/examples/{rxn['reaction_id']}")
                self.assertEqual(ex_resp.status_code, 200, ex_resp.text)
                ex_json = ex_resp.json()
                self.assertTrue(ex_json["success"])
                self.assertTrue(ex_json["visualization_available"])
                self.assertEqual(ex_json["prediction_source"], "CURATED_LIBRARY_MATCH")
                self.assertIn("beginner", ex_json["explanations"])
                self.assertIn("detailed", ex_json["explanations"])
                self.assertTrue(rxn.get("scientific_references"))
                self.assertTrue(rxn.get("mechanism_steps"))
                self.assertTrue(rxn.get("bond_changes"))

                an_resp = self.client.post(
                    "/api/reaction/analyze",
                    headers=self.headers,
                    json={"reaction_id": rxn["reaction_id"], "save_history": True},
                )
                self.assertEqual(an_resp.status_code, 200, an_resp.text)
                an_json = an_resp.json()
                self.assertIsNotNone(an_json["id"])
                self.assertEqual(an_json["difficulty"], rxn["difficulty"])

        self.assertGreaterEqual(tiers["easy"], 3)
        self.assertGreaterEqual(tiers["medium"], 3)
        self.assertGreaterEqual(tiers["hard"], 3)

    def test_02_direct_equation_and_smiles_analysis_and_validation(self):
        # Curated text equation
        resp = self.client.post(
            "/api/reaction/analyze",
            headers=self.headers,
            json={"equation": "C2H4 + H2 -> C2H6", "save_history": False},
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["success"])
        self.assertEqual(data["reaction_id"], "rxn_easy_ethene_hydrogenation")
        self.assertEqual(data["prediction_source"], "CURATED_LIBRARY_MATCH")

        # Direct SMILES reaction for SN2
        smi_resp = self.client.post(
            "/api/reaction/analyze",
            headers=self.headers,
            json={"smiles": "CCBr.[OH-]>>CCO.[Br-]", "save_history": False},
        )
        self.assertEqual(smi_resp.status_code, 200)
        smi_data = smi_resp.json()
        self.assertTrue(smi_data["success"])
        self.assertEqual(smi_data["reaction_id"], "rxn_med_sn2_substitution")

        # Validate balanced vs unbalanced SMILES and 4-tier validation levels
        ok_val = self.client.post(
            "/api/reaction/validate",
            json={"reactant_smiles": ["C=C", "[H][H]"], "product_smiles": ["CC"]},
        )
        self.assertEqual(ok_val.status_code, 200)
        ok_json = ok_val.json()
        self.assertTrue(ok_json["valid"])
        self.assertTrue(ok_json["validation_levels"]["molecular_validity"]["valid"])
        self.assertTrue(ok_json["validation_levels"]["stoichiometric_balance"]["valid"])
        self.assertEqual(ok_json["validation_levels"]["reaction_plausibility"]["status"], "PLAUSIBLE_BALANCED")
        self.assertEqual(ok_json["validation_levels"]["mechanism_validation"]["status"], "STOICHIOMETRY_ONLY")

        # Ionic neutralization must not be rejected
        ionic_val = self.client.post(
            "/api/reaction/validate",
            json={"reactant_smiles": ["Cl", "[Na+].[OH-]"], "product_smiles": ["[Na+].[Cl-]", "O"]},
        )
        self.assertEqual(ionic_val.status_code, 200)
        self.assertTrue(ionic_val.json()["valid"])
        self.assertTrue(ionic_val.json()["validation_levels"]["reaction_plausibility"]["ionic_or_charged"])

        bad_val = self.client.post(
            "/api/reaction/validate",
            json={"reactant_smiles": ["C=C"], "product_smiles": ["CC"]},
        )
        self.assertEqual(bad_val.status_code, 200)
        self.assertFalse(bad_val.json()["valid"])

    def test_03_invalid_smiles_and_unsupported_reactions(self):
        bad_smi = self.client.post(
            "/api/reaction/analyze",
            headers=self.headers,
            json={"smiles": "INVALID_SMILES_XXX>>YYY", "save_history": False},
        )
        self.assertEqual(bad_smi.status_code, 200)
        self.assertFalse(bad_smi.json()["success"])
        self.assertEqual(bad_smi.json()["prediction_source"], "UNSUPPORTED_INPUT")
        self.assertFalse(bad_smi.json()["visualization_available"])

        unsupported = self.client.post(
            "/api/reaction/analyze",
            headers=self.headers,
            json={"equation": "Xe + Au -> Pt + U", "save_history": False},
        )
        self.assertEqual(unsupported.status_code, 200)
        self.assertFalse(unsupported.json()["success"])
        self.assertEqual(unsupported.json()["prediction_source"], "UNSUPPORTED_INPUT")

    def test_04_invalid_image_uploads_and_ocr_failure_fallback(self):
        # Corrupt image bytes with PNG MIME
        bad_img = self.client.post(
            "/api/reactions/upload",
            headers=self.headers,
            files={"file": ("spoof.png", b"not-an-image", "image/png")},
        )
        self.assertEqual(bad_img.status_code, 400)

        # Unsupported MIME
        bad_mime = self.client.post(
            "/api/vision/upload",
            headers=self.headers,
            files={"file": ("doc.txt", b"hello", "text/plain")},
        )
        self.assertEqual(bad_mime.status_code, 400)

        # Blank image (OCR failure -> UNSUPPORTED_REACTION + editable re-analysis)
        blank = BytesIO()
        Image.new("RGB", (120, 60), "white").save(blank, format="PNG")
        blank.seek(0)
        with patch("app.services.hybrid_resolver.extract_reaction_from_image", return_value={
            "ocr_available": True, "raw_text": "", "normalized_text": "",
            "confidence": 0.0, "segments": [], "parsed_equation": None,
            "parsed_conditions": parse_reaction_conditions(""), "needs_user_review": True,
        }):
            up = self.client.post(
                "/api/vision/recognize?save_history=true",
                headers=self.headers,
                files={"file": ("blank.png", blank.getvalue(), "image/png")},
            )
        self.assertEqual(up.status_code, 200, up.text)
        body = up.json()
        self.assertFalse(body["success"])
        self.assertEqual(body["prediction_source"], "UNSUPPORTED_INPUT")
        self.assertTrue(body["requires_verification"])
        self.assertIsNotNone(body["id"])

        # Editable OCR correction re-analyzes saved reaction with USER_CORRECTED_INPUT provenance
        reanalyzed = self.client.post(
            f"/api/reactions/{body['id']}/reanalyze",
            headers=self.headers,
            json={"equation": "C6H6 + HNO3 -> C6H5NO2 + H2O"},
        )
        self.assertEqual(reanalyzed.status_code, 200, reanalyzed.text)
        rj = reanalyzed.json()
        self.assertEqual(rj["reaction_id"], "rxn_hard_benzene_nitration")
        self.assertEqual(rj["prediction_source"], "USER_CORRECTED_INPUT")
        self.assertFalse(rj["requires_verification"])
        self.assertEqual(rj["visualization_data"]["engine"], "rdkit")

    def test_05_real_easyocr_on_generated_equation_image(self):
        # Draw a crisp digital reaction equation image and run real EasyOCR
        img = Image.new("RGB", (640, 140), "white")
        draw = ImageDraw.Draw(img)
        draw.text((40, 50), "2H2 + O2 -> 2H2O", fill="black")
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)

        resp = self.client.post(
            "/api/vision/upload",
            headers=self.headers,
            files={"file": ("h2_test.png", buf.getvalue(), "image/png")},
        )
        self.assertEqual(resp.status_code, 200, resp.text)
        data = resp.json()
        self.assertTrue(data["success"])
        self.assertIn("ocr", data)
        if data["ocr"].get("ocr_available"):
            self.assertTrue(data["ocr"].get("raw_text"), "Expected EasyOCR to extract text from crisp equation image")

    def test_08_faster_rcnn_diagram_detector_and_quiz_coverage(self):
        from app.services.ml_classifier import detect_diagram_regions
        img = Image.new("RGB", (320, 120), "white")
        tmp_img = Path(TEMP.name) / "det_sample.png"
        img.save(tmp_img, format="PNG")
        det = detect_diagram_regions(tmp_img)
        self.assertTrue(det["does_not_transcribe_smiles"])
        self.assertTrue(det["executed"], det.get("error"))

        for topic in ("Inorganic chemistry", "Physical chemistry", "Organic chemistry"):
            res = self.client.get(f"/api/quizzes/questions?topic={topic}", headers=self.headers)
            self.assertEqual(res.status_code, 200)
            self.assertTrue(res.json(), f"Expected quiz questions for topic {topic}")

        hard_res = self.client.get("/api/quizzes/questions?difficulty=hard", headers=self.headers)
        self.assertEqual(hard_res.status_code, 200)
        self.assertTrue(hard_res.json(), "Expected hard quiz questions")

        bad_signup = self.client.post("/api/auth/signup", json={
            "full_name": "   ", "email": "ws@example.com", "password": "StrongPassword123"
        })
        self.assertEqual(bad_signup.status_code, 422)

    def test_06_condition_parser_and_ml_validation_gate(self):
        conds = parse_reaction_conditions("C6H6 + HNO3 -> C6H5NO2 + H2O conc. H2SO4 55 C 1 atm")
        self.assertIn("H2SO4 (sulfuric acid)", conds["catalysts"])
        self.assertIn("HNO3", conds["reagents"])
        self.assertIsNotNone(conds["temperature"])
        self.assertIsNotNone(conds["pressure"])

        # Empty / unreliable classifier predictions must never be accepted autonomously
        self.assertFalse(validate_model_prediction(None, None)["accepted"])
        self.assertFalse(validate_model_prediction("Aldol Condensation", 0.99)["accepted"])

    def test_07_models_status_and_health(self):
        h = self.client.get("/api/health")
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.json()["status"], "ok")

        ms = self.client.get("/api/models/status")
        self.assertEqual(ms.status_code, 200)
        mj = ms.json()
        self.assertTrue(mj["rdkit"]["installed"])
        self.assertFalse(mj["reaction_classifier"]["authoritative_in_live_pipeline"])

    @classmethod
    def tearDownClass(cls):
        cls.client.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
