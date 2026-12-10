# ChemVision AI

Hybrid AI-powered chemical reaction recognition, chemistry validation, and interactive 3D molecular visualization learning platform.

---

## Core Capabilities

- **EasyOCR + OpenCV Preprocessing (`backend/vision/`)**: Extracts equation text, reagents, catalysts, solvents, temperatures, and pressures from uploaded reaction images, with editable OCR correction in the visualizer (`USER_CORRECTED_INPUT`).
- **ML Classifier + Region Detector (`backend/app/services/ml_classifier.py`)**: Integrates the EfficientNet-B0 classifier (`1/54` top-1, `0.0085` macro-F1 on complete test manifest) strictly as a gated auxiliary signal, plus Faster R-CNN (`sa_rxndiagram_detector`, `0.5959` micro-F1) for `structure`/`text` region localization.
- **Curated Validated Reaction Library (`backend/app/services/common_reactions.py`)**: 17 verified reactions across **Easy (7)**, **Medium (7)**, and **Hard (3)** demonstration tiers.
- **RDKit Cheminformatics (`backend/chemistry/`)**: SMILES validation, 4-level reaction validation (molecular validity, stoichiometric balance, plausibility, mechanism status), `ETKDGv3` 3D conformer generation, MMFF94/UFF optimization, `MolDraw2DSVG` 2D skeletal SVG depictions, ionic spacing, molecular descriptors, and bond transformation analysis.
- **Studio-Lit PBR Three.js 3D Visualizer (`js/three-studio.js`, `visualizer.html`, `js/visualizer-page.js`)**: Clearcoat glossy `MeshPhysicalMaterial` atoms & bonds with procedural studio softbox reflections (`PMREMGenerator`) and `ACESFilmicToneMapping`, Ball & Stick / Space-Filling / Stick modes, atom click raycasting, pulsing broken/formed/order-changed bond highlighting, 4-stage synced animation, 2D skeletal SVG reaction flow, Faster R-CNN bounding-box overlay, 3D PNG snapshot & JSON report export, and Beginner/Detailed explanations.
- **Learning Workspace**: JWT auth, user profile & real daily learning streak, one-click Dashboard sample reaction images (`/api/vision/samples`), Molecular Studio (PubChem + SMILES validation + 2D SVG + descriptors + style switcher + PNG export), spaced-repetition Flashcards, timed server-scored Quizzes, and responsive Light/Dark UI.

---

## Quick Start

### 1. Start the FastAPI backend

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

Backend API: `http://127.0.0.1:8000` (Swagger: `http://127.0.0.1:8000/docs`)

### 2. Start the frontend

```powershell
# From the repository root (where home.html is)
python -m http.server 8080
```

Open: `http://127.0.0.1:8080/home.html`

### 3. Run the automated tests

```powershell
# Backend unit, integration & security tests
.\backend\.venv\Scripts\python.exe -m unittest discover -s backend\tests -v

# Browser E2E tests (requires Node.js, playwright-core, & Chrome)
node backend\tests\e2e_browser.mjs
```

---

## Documentation

- [Project Audit](docs/PROJECT_AUDIT.md)
- [Feature Status](docs/FEATURE_STATUS.md)
- [Bug Tracker](docs/BUG_TRACKER.md)
- [Implementation Roadmap](docs/IMPLEMENTATION_ROADMAP.md)
- [System Architecture](docs/SYSTEM_ARCHITECTURE.md)
- [Hybrid Model Architecture](docs/HYBRID_MODEL_ARCHITECTURE.md)
- [Model Evaluation](docs/MODEL_EVALUATION.md)
- [OCR Evaluation](docs/OCR_EVALUATION.md)
- [Reaction Library](docs/REACTION_LIBRARY.md)
- [Chemistry Validation](docs/CHEMISTRY_VALIDATION.md)
- [Visualization Architecture](docs/VISUALIZATION_ARCHITECTURE.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Security Audit](docs/SECURITY_AUDIT.md)
- [Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
- [Testing Report](docs/TESTING_REPORT.md)
- [Implementation Status](docs/IMPLEMENTATION_STATUS.md)
- [Changelog](CHANGELOG.md)
