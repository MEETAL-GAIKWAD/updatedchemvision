# ChemVision AI — Existing Architecture Report

## 1. Repository Overview

ChemVision AI is an academic B.Tech CSE (AI) web application for chemical reaction recognition, analysis, 3D molecular visualization, and chemistry learning. The workspace (`finalchem/`) contains a vanilla HTML/CSS/JS frontend, a FastAPI + SQLAlchemy backend, PyTorch ML training/evaluation scripts, a COCO-format classification dataset (`CHEMVISION.v7i.coco`), and evaluation figures/docs.

## 2. Frontend Architecture

- **Framework**: Static multi-page HTML5 + CSS3 + vanilla JavaScript (no React/Vite bundler; Three.js `r128` loaded via CDN `<script>`).
- **Pages**:
  - `home.html`: Landing page with hero interactive 3D methoxyethane demo, capabilities overview, and workflow preview.
  - `signup.html`: Authentication page (Sign In / Sign Up) backed by JWT tokens.
  - `dashboard.html` + `js/dashboard-page.js`: Authenticated user dashboard with drag-and-drop image upload dropzone, recent reactions grid, stats cards, and quick access links.
  - `visualizer.html` + `js/visualizer-page.js`: Reaction 3D visualizer (Three.js ball-and-stick scene, play/pause/replay transport, insight tabs for Steps/Details/Atoms, reaction information, compound list, safety note).
  - `studio.html` + `js/studio-page.js`: Molecular Studio with SMILES validation, PubChem search, saved molecules list, and standalone Three.js 3D viewer.
  - `flashcards.html` + `js/flashcards-page.js`: Spaced-repetition flashcard deck with topic/difficulty filters and review persistence.
  - `quiz.html` + `js/quiz-page.js`: Server-scored chemistry quiz with topic/difficulty filtering and attempt history.
  - `profile.html` + `js/profile-page.js`: User profile editor and aggregated learning progress.
- **Shared Frontend Modules**:
  - `js/api.js`: Centralized `fetch` wrapper (`ChemVisionAPI`) managing `Authorization: Bearer <token>`, `localStorage` session, error handling, and chemical equation subscript formatting.
  - `js/theme.js`: Light/dark theme persistence (`localStorage` + `prefers-color-scheme`) complemented by `theme-polish.css`.
  - `js/molecule-viewer.js`: Reusable lightweight Three.js molecule renderer.

## 3. Backend Architecture

- **Framework**: FastAPI `0.115.6`, Uvicorn `0.34.0`, Pydantic `2.10.4`, SQLAlchemy `2.0.36`.
- **Database**: SQLite (`backend/app.db`, configurable via `DATABASE_URL` for PostgreSQL).
  - Existing tables (9): `users`, `reactions`, `saved_molecules`, `flashcards`, `flashcard_reviews`, `quiz_questions`, `quiz_choices`, `quiz_attempts`, `quiz_responses`.
  - `app.db` currently stores 17 user records and 48 reaction records.
- **Authentication & Security**:
  - `backend/app/core/security.py` & `routes/auth.py`: Passlib/bcrypt password hashing, HS256 JWT bearer tokens, `get_current_user` dependency, and owner-scoped authorization checks.
  - `backend/app/core/config.py`: Environment settings with production checks for `JWT_SECRET_KEY` and HTTPS `FRONTEND_ORIGINS`.
- **API Routes**:
  - `/api/auth/signup`, `/api/auth/login`
  - `/api/profile`, `/api/profile/progress`
  - `/api/reactions`, `/api/reactions/upload`, `/api/reactions/{id}`, `/api/reactions/{id}/image`, `DELETE /api/reactions/{id}`
  - `/api/studio/validate`, `/api/studio/search`, `/api/studio/molecules`
  - `/api/flashcards`, `/api/flashcards/{id}/review`
  - `/api/quizzes/questions`, `/api/quizzes/submit`, `/api/quizzes/attempts`
  - `/health`
- **Services (`backend/app/services/`)**:
  - `reaction_processor.py`: Image validation (Pillow), OpenCV 7-variant preprocessing, EasyOCR `1.7.2` text extraction, equation normalization/parsing, exact species/stoichiometry matching against `COMMON_REACTIONS`, and visualization payload generation.
  - `common_reactions.py`: 12 hardcoded textbook reactions (`COMMON_REACTIONS`) with SMILES, coefficients, conditions, and summaries.
  - `molecule_service.py`: RDKit `2024.9.4` SMILES parsing, 3D embedding (`AllChem.EmbedMolecule`), UFF/MMFF force-field optimization, and atom/bond JSON serialization.
  - `molecule_lookup.py`: SMILES validation and PubChem PUG REST lookup.
  - `ml_classifier.py`: Lazy wrapper around the EfficientNet-B0 checkpoint (`backend/models/chemvision_classifier/best_model.pth`). Currently excluded from `reaction_processor.py`.
  - `learning_content.py`: Idempotent seed data for flashcards and quiz questions.

## 4. Existing ML Models & Datasets

1. **EfficientNet-B0 Reaction Classifier** (`ml/model.py`, `ml/train.py`, `ml/evaluate.py`, `ml/predict.py`):
   - Checkpoint: `backend/models/chemvision_classifier/best_model.pth` (32 output classes).
   - Dataset: `CHEMVISION.v7i.coco` (153 train / 14 valid / 54 test images across 89 raw labels).
   - Recorded complete test evaluation (`docs/complete_test_evaluation.json`): **1/54 (1.85%) top-1 accuracy**, **4/54 (7.41%) top-3 accuracy**, **0.0085 macro-F1**, **34.04% class-map coverage**.
2. **SA-RxnDiagram-15k Object Detector** (`ml/sa_rxndiagram.py`):
   - Architecture: Faster R-CNN MobileNetV3-Large FPN detecting `structure` and `text` bounding boxes.
   - Checkpoint: `backend/models/sa_rxndiagram_detector/best_model.pth`.
   - Recorded test evaluation (`backend/models/sa_rxndiagram_detector/test_metrics.json`, 400 images): micro-precision `0.757`, micro-recall `0.492`, micro-F1 `0.596` (`structure` F1 `0.724`, `text` F1 `0.418`). Currently not wired into the live backend.

## 5. Testing Baseline

- `backend/tests/test_smoke.py` contains 7 `unittest` checks covering manifest accounting, RDKit validation, equation matching, the 12 `COMMON_REACTIONS`, OCR lookalike recovery, upload persistence, and auth/learning/profile APIs (all 7 pass against a temporary SQLite DB).
