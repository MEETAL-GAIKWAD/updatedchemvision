# ChemVision AI — Complete Project Audit

**Audit Date:** 2026-12-10  
**Repository:** `https://github.com/MEETAL-GAIKWAD/updatedchemvision` (local HEAD `04fe183`)  
**Environment Audited:** Windows, Python 3.12.14 (`backend/.venv`), FastAPI 0.115.6, SQLAlchemy 2.0.36, RDKit 2024.9.4, PyTorch 2.14.0 (CPU), TorchVision 0.29.0, EasyOCR 1.7.2, SQLite (`backend/app.db` with 17 users, 51 reactions, 8 saved molecules, 10 flashcards, 6 quiz questions, 7 quiz attempts, 7 flashcard reviews).

---

## 1. Executive Summary

This audit is based strictly on direct inspection of the source code, checkpoints, database schema, datasets, and actual execution of `backend/tests` via `python -m unittest discover -s backend\tests -v`.

**Baseline Test Execution Result (Pre-Fix):**
- `Ran 14 tests in 9.243s — FAILED (errors=1)`
- 13 tests passed; 1 test (`test_recognized_reaction_upload_persists_for_visualizer`) failed with:
  `TypeError: 'reagents' is an invalid keyword argument for Reaction` in `backend/app/routes/reactions.py:46`.
- In addition, `test_05_real_easyocr_on_generated_equation_image` passed despite EasyOCR failing with `PermissionError` on `C:\Users\Meetal Gaikwad/.EasyOCR//model\craft_mlt_25k.pth` because the test did not assert `ocr["ocr_available"]` or extracted text.

---

## 2. Feature Matrix

| Feature | Existing status | Problem | Required action | Test |
|---|---|---|---|---|
| Authentication | Implemented | `signup.html` contains dead `Forgot password?` (`#`), dead `Continue with Google` button, and `#` brand link. `datetime.utcnow()` deprecation warnings from `python-jose`. | Remove/replace dead auth UI links; verify signup/login/logout/session flows end-to-end. | `test_smoke.py`, E2E & Playwright |
| Dashboard | Implemented with gaps | Mobile viewport (`<=980px`) hides `.nav` and `.exit` with no mobile navigation menu. | Add responsive mobile navigation drawer/bar; verify all difficulty tabs, text/SMILES input, and image upload. | Playwright desktop & mobile |
| Image upload | Broken on legacy route | `POST /api/reactions/upload` passes `**data` directly to `Reaction(...)` without `_reaction_db_fields`, crashing if extra hybrid keys (`reagents`, etc.) are present. | Filter with `_reaction_db_fields(data)` in `upload_reaction`; add regression test. | `test_smoke.py` + upload tests |
| OCR | Partially working / untestable in sandbox | `easyocr_engine.py` hardcodes default user-home `~/.EasyOCR` path (fails in sandboxed/restricted envs without `EASYOCR_MODULE_PATH` / configurable `model_storage_directory`); `test_05` does not verify actual OCR output. | Make EasyOCR model storage directory configurable via env/default; fix `test_05` assertions; evaluate OCR accuracy on test images. | `test_hybrid_system.py` + OCR eval |
| ML inference | Experimental / below gate | EfficientNet-B0 (`32` classes) achieves **1.85% top-1 accuracy (1/54)** and **0.0085 macro-F1** on complete test manifest (`34.04%` class coverage). Faster R-CNN (`sa_rxndiagram_detector`) is evaluated (`0.5959` micro-F1) but only detects `structure`/`text` boxes and is not wired into live inference. | Keep EfficientNet-B0 gated as experimental auxiliary signal; wire Faster R-CNN region detection into image analysis (reporting bounding boxes honestly as region localization, not SMILES transcription). | `ml/evaluate.py`, `test_hybrid_system.py` |
| Reaction matching | Implemented, wrong source labels | Uses `CURATED_REACTION_MATCH` / `USER_SELECTED_DEMO_REACTION` / `UNSUPPORTED_REACTION` instead of prompt-specified provenance labels (`MODEL_PREDICTION`, `OCR_ASSISTED_MATCH`, `CURATED_LIBRARY_MATCH`, `USER_CORRECTED_INPUT`, `UNSUPPORTED_INPUT`). | Standardize prediction source labels across backend, DB, schemas, and frontend. | Hybrid resolver unit & API tests |
| Chemistry validation | Partial | `validate_reaction_balance` checks atom & charge conservation only; does not distinguish molecular validity, stoichiometric balance, plausibility, and mechanism validation, nor report per-species formulas/MWs. | Upgrade `reaction_validator.py` to return 4-tier validation status + clear messages without falsely rejecting ionic/catalytic/redox reactions. | `chemistry` unit & API tests |
| RDKit | Implemented | Conformer embedding (`ETKDGv3` + MMFF94/UFF) and ionic separation work across all 17 curated reactions; `molecular_properties.py` unused in validation endpoint. | Verify every molecule in all 17 reactions; expose properties & validation cleanly; guard edge cases. | `test_hybrid_system.py` |
| 3D visualization | Implemented with leaks & minor bugs | `renderMoleculeScene` leaks previous `requestAnimationFrame`, listeners, and WebGL renderer on re-analyze; `modePill` not reset from `SOURCE IMAGE`; `bookmarkBtn` is a no-op; `studio.html` lacks full element legend and style switcher. | Fix WebGL disposal & `modePill` reset on re-analyze; wire or clean up `bookmarkBtn`; test all 17 reactions (Easy/Medium/Hard) in headless Chromium. | Playwright WebGL/canvas checks |
| Quizzes | Partial (empty filters) | `quiz.html` offers `Inorganic chemistry`, `Physical chemistry`, and `hard` difficulty, but `QUIZ_QUESTIONS` only seeds 6 questions (0 hard, 0 inorganic, 0 physical), causing empty-result `alert()`s. | Expand `QUIZ_QUESTIONS` idempotently to cover all listed topics & easy/medium/hard tiers; replace `alert`/`confirm` with inline UI feedback where appropriate. | API + Playwright Workflow E |
| Flashcards | Implemented with UI bugs | `flashcards-page.js` fragile `childNodes[1]` text update; Revision Mode with 0 cards wipes topic filter chips; failed review logs to console only; no completion feedback on last card. | Fix mode button DOM update, preserve topic list, show inline error/completion feedback. | API + Playwright Workflow F |
| User progress | Implemented with layout/UI bugs | `profile.html` places Learning Progress card outside `.shell` grid; `quizStats` stays `"Loading..."` when 0 attempts; static dummy values (`Dr. Maya Chen`, `24`, `8.4 h`) shown on first paint. | Move Learning Progress inside `.main .content`; handle 0-attempt state; clear placeholder text; add reopen links for reactions/molecules. | API + Playwright |
| Reaction history | Implemented | Works via `/api/reactions` with user ownership checks; `reanalyze` only accepts equation text (not SMILES) and uses legacy provenance label. | Support `USER_CORRECTED_INPUT` provenance and SMILES/text re-analysis; verify user isolation. | API ownership & history tests |
| Deployment | Partial | `backend/.env.example` exists; `config.py` enforces production JWT/HTTPS checks; no `Dockerfile` / `render.yaml` / `Procfile` / `requirements-lock` or verified production startup script; `ml` packages (`torch`) are in `.venv` but omitted from `backend/requirements.txt`. | Add production deployment configs (`Dockerfile`, `docker-compose.yml`, startup/migration check, backup script/docs), pin/document ML optional dependencies, verify production build & startup. | Build & health-check verification |

---

## 3. Security Findings Observed

1. **Positive Controls Already Present**:
   - Passwords hashed with `bcrypt` via `passlib`.
   - JWT bearer tokens validated in `get_current_user` with active-user check.
   - `ENVIRONMENT=production` rejects placeholder `JWT_SECRET_KEY` and non-HTTPS or `"null"` `FRONTEND_ORIGINS`.
   - Uploaded images validated by MIME type, size limit (`8 MB`), and Pillow byte decode (`image.verify()`), and served only through authenticated owner-checked `/api/reactions/{id}/image` with path-traversal guard (`image_path.parent == upload_root`).
2. **Remaining Risks / Improvements**:
   - `backend/app/routes/auth.py` lacks rate-limiting or email/password normalization checks beyond Pydantic `EmailStr` and `min_length=8`; `signup` accepts empty `full_name` whitespace if length >= 2 (`"  "` passes `min_length=2` before `.strip()`!).
   - `backend/uploads/` contains untracked test artifacts and `.png` with empty stem; ensure `.gitignore` excludes runtime uploads and `app.db` backups.
   - `python-jose` emits `datetime.utcnow()` deprecation warning on Python 3.12; consider switching or documenting/maintaining clean JWT handling.
   - No `X-Content-Type-Options: nosniff` or security headers middleware on FastAPI responses.
