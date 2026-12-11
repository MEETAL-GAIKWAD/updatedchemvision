# ChemVision AI — Complete Technical & Academic Project Documentation

> **Document Scope:** Single-source master documentation for B.Tech Third-Year EDI Project Report, Presentation (PPT), Architecture Walkthrough, AI/ML Model Audit, and Viva Preparation.
> **Verification Policy:** Every file path, class name, function name, parameter value, dataset count, model architecture, and evaluation metric in this document was verified directly against the workspace source code, saved checkpoints, annotation manifests, evaluation JSONs, and automated test runs as of **2026-12-11**. No metrics, models, or features have been fabricated. Secrets and credentials are never included.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Complete Technology Stack](#2-complete-technology-stack)
3. [Complete AI/ML/DL Model Analysis](#3-complete-aimldl-model-analysis)
4. [Dataset Analysis](#4-dataset-analysis)
5. [Complete End-to-End Project Workflow](#5-complete-end-to-end-project-workflow)
6. [Complete System Architecture](#6-complete-system-architecture)
7. [All Important Project Parameters](#7-all-important-project-parameters)
8. [Source Code and Module Explanation](#8-source-code-and-module-explanation)
9. [Implementation Methodology](#9-implementation-methodology)
10. [Results and Performance Analysis](#10-results-and-performance-analysis)
11. [Installation and Execution](#11-installation-and-execution)
12. [Academic Project Report Content](#12-academic-project-report-content)
13. [Project Viva Preparation (35 Questions & Answers)](#13-project-viva-preparation-35-questions--answers)
14. [Project Status and Final Audit](#14-project-status-and-final-audit)

---

## 1. Project Overview

### 1.1 Project Title
**ChemVision AI: Hybrid AI-Powered Chemical Reaction Recognition, Deterministic Chemistry Validation, and Interactive 3D Molecular Transformation Learning Platform**

### 1.2 Abstract
Understanding chemical reactions requires learners to connect two-dimensional symbolic equations with three-dimensional molecular geometries, bond cleavage, spatial atom rearrangement, and bond formation. Traditional chemistry textbooks and static web pages depict reactions as flat formulas, while purely neural vision models trained on small, imbalanced academic datasets suffer from poor generalization and risk fabricating chemically invalid products. **ChemVision AI** addresses this gap through a full-stack hybrid architecture combining computer vision, deterministic cheminformatics, interactive physically based 3D molecular visualization, and synchronized voice narration.

Uploaded reaction images are validated at the byte level via Pillow, enhanced using adaptive OpenCV preprocessing (3–5 dynamic variants), and transcribed via EasyOCR (CRAFT + CRNN) with chemical glyph normalization and condition regex extraction. Two auxiliary PyTorch vision models—an ImageNet-pretrained EfficientNet-B0 reaction classifier (evaluated transparently at `1.85%` top-1 / `0.0085` macro-F1 on a 54-image held-out manifest and strictly reliability-gated off live predictions) and a COCO-pretrained Faster R-CNN MobileNetV3-Large-320 FPN diagram detector (`0.5959` micro-F1 on 400 SA-RxnDiagram-15k test images for `structure`/`text` localization)—provide non-authoritative telemetry and visual bounding-box overlays. Authoritative chemical resolution combines a curated, scientifically validated knowledge base of **17 reactions** (7 Easy, 7 Medium, 3 Hard) with **RDKit** cheminformatics (`ETKDGv3` 3D conformer embedding, `MMFF94`/`UFF` force-field optimization, 4-level stoichiometric/ionic validation, `MolDraw2DSVG` 2D depictions, and bond-change analysis). The frontend renders molecules in a dark studio-lit Three.js PBR 3D viewport with a glowing perspective grid floor, an element-conserving 1-to-1 atom-matching engine (Hungarian algorithm + BFS fragment grouping + 2-opt refinement + rigid-fragment quaternion spherical linear interpolation), continuous bond-breaking/forming animations, and synchronized 5-phase Web Speech API narration. Integrated learning workspaces—Molecular Studio (RDKit + PubChem lookup), spaced-repetition Flashcards, timed server-graded Quizzes, and User Profile analytics—complete the educational platform.

### 1.3 Introduction
Chemistry education relies heavily on spatial reasoning: students must mentally translate compact equations such as `C6H6 + HNO3 -> C6H5NO2 + H2O` or `C2H5Br + OH- -> C2H5OH + Br-` into dynamic three-dimensional bond reorganizations. Existing software tools are fragmented—research cheminformatics toolkits (e.g., RDKit, Avogadro, PyMOL) require specialist knowledge, while general educational apps rarely connect image capture, stoichiometric verification, interactive 3D transformation animation, and voice-guided explanations within a single web application.

ChemVision AI unifies these stages into a web-based learning platform built with **FastAPI**, **SQLAlchemy**, **RDKit**, **OpenCV**, **EasyOCR**, **PyTorch/TorchVision**, **Three.js (r128)**, and the **Web Speech API**. Crucially, the system enforces **scientific honesty**: rather than allowing an underperforming experimental classifier to hallucinate chemical outcomes, ChemVision AI enforces explicit provenance tracking (`CURATED_LIBRARY_MATCH`, `OCR_ASSISTED_MATCH`, `USER_CORRECTED_INPUT`, `UNSUPPORTED_INPUT`) and provides an inline OCR correction bar whenever recognition requires human verification.

### 1.4 Problem Statement
Students and educators studying introductory and intermediate chemistry face four interconnected challenges:
1. **Static 2D representations:** Textbooks and slides display chemical reactions as flat text equations, obscuring 3D stereochemistry, bond cleavage, atomic migration, and new bond formation.
2. **OCR fragility on chemical notation:** General-purpose OCR misreads chemical subscripts, ion charges, arrows, and element symbols (e.g., `HCl` as `HCI`, `H2O` as `HzO`/`H2o`, `C6H5NO2` as `C6HSNO2`, `CH3COOH` as `CHBCOOH`) and misses drawn graphic arrows.
3. **Unreliable end-to-end neural vision on small datasets:** Deep classifiers trained on small, skewed reaction-image datasets (such as the 221-image `CHEMVISION.v7i.coco` dataset with 31 unseen test classes) fail to generalize and cannot guarantee stoichiometric conservation.
4. **Disconnected study workflows:** Learners must jump between separate tools to search molecules, validate SMILES strings, view 3D structures, review flashcards, and take quizzes.

### 1.5 Motivation
- **Pedagogical Clarity:** Showing continuous 3D bond stretching/breaking, rigid fragment rotation/translation, and new bond growth paired with teacher-style voice narration directly mirrors how chemistry instructors explain reaction mechanisms.
- **Responsible AI Engineering:** Demonstrating transparent model auditing—reporting honest held-out metrics (`1/54` top-1 for EfficientNet-B0, `0.5959` micro-F1 for Faster R-CNN) and enforcing confidence/reliability gates (`MIN_PRODUCTION_MACRO_F1 = 0.75`)—establishes sound ML engineering discipline over black-box hype.
- **Accessible Web Deployment:** Running interactive PBR 3D molecular rendering and Web Speech synthesis directly in standard desktop and mobile browsers avoids heavy native software installation.

### 1.6 Objectives
1. Build an image-to-reaction pipeline using Pillow validation, OpenCV preprocessing, EasyOCR text extraction, chemical glyph normalization, condition regex parsing, and arrowless/diagram fallback matching.
2. Train, rigorously audit, and transparently integrate PyTorch vision models (EfficientNet-B0 classifier and Faster R-CNN diagram detector) with explicit reliability gates so no unverified ML output fabricates chemistry.
3. Implement deterministic RDKit cheminformatics for SMILES sanitization, 4-level reaction balance/plausibility validation (including ionic species), `ETKDGv3` + `MMFF94`/`UFF` 3D conformers, 2D skeletal SVGs, and bond-change analysis.
4. Design a studio-lit Three.js PBR 3D visualizer on a dark perspective grid floor featuring element-conserving continuous molecular transformation animations and synchronized 5-phase educational voice narration.
5. Deliver a complete authenticated learning suite with Molecular Studio (RDKit + PubChem), spaced-repetition Flashcards, timed server-graded Quizzes, and real UTC-streak User Progress analytics.

### 1.7 Proposed Solution
ChemVision AI implements a **10-step hybrid resolution architecture** (`backend/app/services/hybrid_resolver.py`):
- **Vision Layer:** Accepts PNG/JPG/WEBP uploads (up to 8 MB), runs adaptive OpenCV preprocessing + EasyOCR + chemical OCR normalization + condition parsing, and captures Faster R-CNN `structure`/`text` bounding boxes and gated EfficientNet-B0 telemetry.
- **Chemistry & Knowledge Layer:** Matches extracted equations, arrowless formula sets, diagram keywords, direct text equations, curated demo IDs, or reaction SMILES (`A.B>>C.D`) against 17 validated curated reactions (`backend/app/services/common_reactions.py`) or validates custom balanced SMILES reactions via RDKit (`backend/chemistry/reaction_validator.py`). Unmatched inputs return `UNSUPPORTED_INPUT` with editable OCR re-analysis (`POST /api/reactions/{id}/reanalyze`).
- **3D Visualization & Narration Layer:** Converts RDKit 3D conformers into a Three.js PBR scene with glossy spheres, in-sphere atom symbols, molecule caption badges, continuous 1-to-1 atom-matched transformations, reactive red/green/amber halos, and synchronized 5-phase Web Speech narration with Play/Pause/Reset/Speed/Mute controls.

### 1.8 Main Features
- **Multi-Modal Reaction Input:** Image upload (file picker, drag-and-drop, 3 one-click sample PNGs), text equations/names, reaction SMILES (`>>` or `->`), and 17 categorized Easy/Medium/Hard interactive demo cards.
- **Chemical-Aware EasyOCR Pipeline:** Adaptive 3–5 variant OpenCV preprocessing, chemical glyph confusion correction, top/bottom title stripping, graphic-arrow formula-set fallback, textbook diagram keyword matching, and catalyst/solvent/temperature/pressure extraction.
- **Transparent Auxiliary Computer Vision:** Live Faster R-CNN `structure`/`text` bounding-box overlay (`#cvOverlayCanvas`) and dashboard transparency panel displaying real EfficientNet-B0 and Faster R-CNN held-out test metrics.
- **Deterministic RDKit 3D & 2D Engine:** `ETKDGv3` + `MMFF94`/`UFF` conformers, ionic fragment spacing (`2.6 Å`), `MolDraw2DSVG` 2D reaction flow, 4-level validation, and bond transformation diffs.
- **Continuous 3D Molecular Transformation & Voice Narration:** Dark `#050811` perspective grid environment, PBR clearcoat spheres, Hungarian + BFS + 2-opt atom matching, rigid-fragment quaternion slerp, non-colliding parabolic arcs, Ball & Stick / Space-Filling / Stick modes, raycasting atom inspector, PNG/JSON export, and 5-phase Web Speech narration.
- **Complete Learning Platform:** JWT authentication, Molecular Studio with PubChem + RDKit validation + saved collection, 12 spaced-repetition Flashcards, 11 server-graded Quiz questions with live timer & explanations, Profile analytics with consecutive-day UTC streak, and Light/Dark responsive UI.

### 1.9 Scope
- **In Scope:** Web-based educational visualization for 17 curated inorganic/organic/physical reactions across Easy, Medium, and Hard tiers; arbitrary balanced custom reaction SMILES (stoichiometry + 3D geometry); printed equation and labeled reaction-diagram OCR; single-molecule studio lookup/validation; user authentication, history, flashcards, and quizzes.
- **Out of Scope (Explicitly Bounded):** Quantum mechanical / ab initio molecular dynamics transition-state trajectory simulation; autonomous Optical Chemical Structure Recognition (OCSR) from unlabeled skeletal line drawings to SMILES; industrial/laboratory hazard certification.

### 1.10 Real-World Applications
1. **High-School & Undergraduate Chemistry Classrooms:** Interactive lecture demonstrations showing 3D bond breaking/formation with synchronized audio narration.
2. **Self-Paced Student Revision:** Photographing or screenshotting printed textbook equations to immediately inspect 3D geometry, Beginner vs. Detailed explanations, flashcards, and self-assessment quizzes.
3. **Academic Software Engineering & Responsible AI Reference:** Demonstrating how deterministic scientific engines (RDKit) and reliability gates prevent low-data deep-learning models from hallucinating domain facts.

---

## 2. Complete Technology Stack

### 2.1 Programming Languages & Web Standards

| Technology | Version | Purpose | Where Used |
|---|---|---|---|
| **Python** | `3.12.14` (local venv) / `3.12-slim` (Docker) | Backend API, cheminformatics, OCR, ML training/evaluation, automated testing | `backend/`, `ml/`, `research/` |
| **JavaScript (ES2020+ Vanilla)** | Browser ES6+ (Node.js runtime for E2E) | Frontend UI controllers, API client, Three.js 3D engine, animation & TTS narrator | `js/*.js`, inline page scripts, `backend/tests/e2e_browser.mjs` |
| **HTML5** | HTML5 | Multi-page semantic UI structure and Canvas/SVG containers | Root `*.html` (8 active pages), `explore/dashboard.html` |
| **CSS3** | CSS3 (Custom Properties, Grid, Flexbox) | Responsive layout, Light/Dark theme tokens, mobile drawer | `theme-polish.css`, inline `<style>` blocks, `app.css` (legacy/unused) |
| **SQL (SQLite / PostgreSQL)** | SQLite 3 (dev) / PostgreSQL 16 (Docker/Render) | Relational persistence for users, reactions, molecules, flashcards, quizzes | `backend/app.db`, `backend/app/database.py`, `docker-compose.yml`, `render.yaml` |
| **PowerShell / Shell / YAML / Dockerfile** | PowerShell 5.1+ / YAML 1.2 | Local backup automation, ML config, container & cloud deployment | `scripts/backup_db.ps1`, `ml/config.yaml`, `Dockerfile`, `docker-compose.yml`, `render.yaml`, `nginx.conf` |

### 2.2 Backend Frameworks, Libraries & Exact Versions

| Package / Tool | Pinned (`requirements.txt`) | Verified Local `.venv` Version | Purpose | Where Used |
|---|---|---|---|---|
| **FastAPI** | `0.115.6` | `0.115.6` | ASGI REST API framework, dependency injection, OpenAPI/Swagger | `backend/app/main.py`, `backend/app/routes/*.py` |
| **Uvicorn** | `uvicorn[standard]==0.34.0` | `0.34.0` | ASGI HTTP server | Local CLI, `Dockerfile` |
| **Starlette** | *(FastAPI dep)* | `0.41.3` | Underlying ASGI routing, middleware, `StaticFiles` | `backend/app/main.py` |
| **SQLAlchemy** | `2.0.36` | `2.0.36` | SQLAlchemy 2.0 ORM, engine, session management | `backend/app/database.py`, `backend/app/models.py`, all routes |
| **Psycopg** | `psycopg[binary]==3.2.3` | Not installed in local SQLite venv (installed in Docker) | PostgreSQL 3 driver (`postgresql+psycopg://`) | `backend/app/core/config.py`, `docker-compose.yml`, `render.yaml` |
| **Pydantic / email-validator** | `pydantic[email]==2.10.4` | `2.10.4` / `2.3.0` | Request/response validation and serialization | `backend/app/schemas.py` |
| **python-multipart** | `0.0.20` | `0.0.20` | Multipart image file uploads (`UploadFile`) | `backend/app/routes/reactions.py`, `reaction_hybrid.py` |
| **passlib & bcrypt** | `passlib[bcrypt]==1.7.4`, `bcrypt==4.0.1` | `1.7.4` / `4.0.1` | Bcrypt password hashing & verification | `backend/app/core/security.py` |
| **python-jose** | `python-jose[cryptography]==3.3.0` | `3.3.0` (`cryptography 50.0.1`) | HS256 JWT token signing and verification | `backend/app/core/security.py` |
| **python-dotenv** | `1.0.1` | `1.0.1` | `.env` file loading into process environment | `backend/app/core/config.py` |
| **httpx** | *(test dep)* | `0.27.2` | Required by FastAPI `TestClient` | `backend/tests/*.py` |

### 2.3 AI/ML, Computer Vision & Cheminformatics Libraries

| Package / Tool | Pinned (`requirements.txt` / `ml/requirements.txt`) | Verified Local `.venv` Version | Purpose | Where Used |
|---|---|---|---|---|
| **RDKit** | `2024.9.4` | `2024.9.4` | SMILES parsing, 4-level validation, `ETKDGv3` 3D conformers, `MMFF94`/`UFF`, `MolDraw2DSVG` 2D SVGs, descriptors | `backend/chemistry/*.py`, `molecule_service.py`, `molecule_lookup.py` |
| **PyTorch** | `torch>=2.0.0` (CPU wheel in `Dockerfile`) | `2.14.0+cpu` | Deep learning runtime for EfficientNet-B0, Faster R-CNN, EasyOCR | `ml/*.py`, `backend/app/services/ml_classifier.py`, `easyocr` |
| **TorchVision** | `torchvision>=0.15.0` | `0.29.0+cpu` | Pretrained `efficientnet_b0`, `fasterrcnn_mobilenet_v3_large_320_fpn`, image transforms | `ml/model.py`, `ml/train.py`, `ml/sa_rxndiagram.py`, `ml_classifier.py` |
| **EasyOCR** | `1.7.2` | `1.7.2` | Pretrained CRAFT text detection + `english_g2` CRNN recognition | `backend/vision/easyocr_engine.py`, `reaction_text_extractor.py` |
| **OpenCV** | `opencv-python==4.10.0.84` | `5.0.0` (`opencv-python 4.10.0.84` + `opencv-python-headless 5.0.0.93`) | Image resizing, grayscale, bilateral denoise, CLAHE, Otsu thresholding | `backend/vision/image_preprocessing.py` |
| **Pillow (PIL)** | `>=10.0.0` | `12.3.0` | Byte-level upload verification, RGB conversion, crisp sample PNG generation | `backend/vision/image_validator.py`, `ml_classifier.py`, `reaction_hybrid.py`, `ml/` |
| **NumPy / SciPy / scikit-image** | `numpy>=1.21.0` | `2.5.3` / `1.18.1` / `0.26.0` | Numerical arrays and image processing dependencies | `image_preprocessing.py`, `easyocr`, `ml/` |
| **HuggingFace `datasets` & `huggingface_hub`** | `datasets>=4.8,<5.0` | `4.8.5` / `1.33.0` | Downloading/caching `opendatalab/SA-RxnDiagram-15k` | `ml/sa_rxndiagram.py` |
| **PyYAML** | `>=6.0` | `6.0.3` | YAML configuration parsing | `ml/config.yaml` (standalone config file) |
| **Matplotlib** | `>=3.8` (`research/requirements.txt`) | Not in `backend/.venv` (separate `research/requirements.txt`) | Generating paper-ready evaluation figures (PNG/PDF/SVG) | `research/plot_saved_evaluation.py` |
| **pytesseract / tesseract-ocr** | `>=0.3.10` / APT package | `0.3.13` | Declared dependency only — **NOT imported or executed anywhere in code** | `backend/requirements.txt`, `Dockerfile` |

### 2.4 Frontend Libraries, Browser APIs & External Services

| Technology / Service | Version / Endpoint | Purpose | Where Used |
|---|---|---|---|
| **Three.js** | **r128** (`cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js`) | WebGL PBR 3D rendering, `PMREMGenerator`, raycasting, sprites, quaternions | `visualizer.html`, `studio.html`, `home.html`, `signup.html`, `js/three-studio.js`, `js/visualizer-page.js`, `js/studio-page.js` |
| **Web Speech API (`window.speechSynthesis`)** | Native browser API | Client-side 5-phase synchronized educational voice narration (`SpeechSynthesisUtterance`) | `js/visualizer-page.js` (`createNarrationController`) |
| **HTML5 Canvas 2D API** | Native browser API | Procedural environment maps, aura/halo radial textures, crisp labels, Faster R-CNN overlay, PNG export | `js/three-studio.js`, `js/visualizer-page.js` |
| **Web Storage API (`localStorage`)** | Native browser API | Persists JWT (`chemvision_token`), cached user (`chemvision_user`), API base (`chemvision_api_base`), theme (`chemvision_theme`), bookmarks (`chemvision_bookmarks`) | `js/api.js`, `js/theme.js`, `js/visualizer-page.js` |
| **Google Fonts (Inter)** | Weights `400;500;600;700;800;900` | UI typography across all pages | All 9 `.html` files |
| **PubChem PUG-REST API** | `https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{query}/property/.../JSON` | External compound name-to-SMILES/formula/InChIKey lookup fallback (`timeout=6.0s`) | `backend/app/services/molecule_lookup.py` |
| **Docker / Docker Compose / Nginx / Render** | `python:3.12-slim`, `postgres:16-alpine`, `nginx:1.27-alpine` | Containerized multi-service & cloud blueprint deployment | `Dockerfile`, `docker-compose.yml`, `nginx.conf`, `render.yaml` |
| **Playwright (`playwright-core`) + Chrome** | External Node.js dependency (no `package.json`) | Automated 10-workflow WebGL browser E2E verification | `backend/tests/e2e_browser.mjs` |

---

## 3. Complete AI/ML/DL Model Analysis

ChemVision AI contains **3 active neural/ML models** (2 trained in this repository + 1 pretrained OCR pipeline) and **1 unused OCR dependency**, alongside a deterministic **RDKit cheminformatics engine** (not an ML model).

### 3.1 Model 1 — EfficientNet-B0 Reaction-Type Classifier (`chemvision_classifier`)

| Attribute | Verified Value / Implementation Detail |
|---|---|
| **Model Name & Architecture** | `torchvision.models.efficientnet_b0` with custom classification head (`nn.Sequential(nn.Dropout(p=0.3, inplace=True), nn.Linear(1280, 32, bias=True))`) |
| **Model Type** | Convolutional Neural Network (CNN — Inverted Residual MBConv + Squeeze-and-Excitation) |
| **Framework & Library** | PyTorch `2.14.0+cpu` + TorchVision `0.29.0+cpu` |
| **Pretrained or From Scratch** | Pretrained transfer learning (`EfficientNet_B0_Weights.IMAGENET1K_V1`), two-phase fine-tuning (Phase 1 frozen backbone -> Phase 2 all layers unfrozen) |
| **Checkpoint Filename & Location** | `backend/models/chemvision_classifier/best_model.pth` (`49,051,256` bytes / ~46.78 MiB); companion files: `class_map.json`, `training_log.json`, `eval_report.json`, `eval_test.json` |
| **Parameter Count** | Total: **`4,048,540`** trainable parameters (`40,992` trainable in Phase 1 head-only; `4,048,540` in Phase 2; `4,090,605` total state_dict elements including BatchNorm buffers across 360 tensors) |
| **Dataset Used** | `CHEMVISION.v7i.coco` (`153` train / `14` valid / `54` test; 32 canonical training classes) |
| **Input & Output Dimensions** | Input: RGB tensor `(N, 3, 224, 224)` normalized with ImageNet mean `[0.485, 0.456, 0.406]` and std `[0.229, 0.224, 0.225]`. Output: logits `(N, 32)` -> `torch.softmax(logits, dim=1)` |
| **Number of Classes** | **32** canonical reaction classes (checkpoint `classifier.1.weight` shape `(32, 1280)`) |
| **Important Layers & Components** | `features[0]` 3×3 `Conv2dNormActivation` stem -> `features[1..7]` 16 MBConv blocks across 7 stages (counts `1, 2, 2, 3, 3, 4, 1`) with depthwise separable convs & Squeeze-and-Excitation -> `features[8]` 1×1 conv to 1280 channels -> `AdaptiveAvgPool2d(1)` -> `Dropout(0.3)` -> `Linear(1280, 32)` |
| **Activation Functions** | `SiLU` (Swish) in conv/MBConv blocks; `Sigmoid` in Squeeze-and-Excitation channel gates |
| **Loss Function** | `nn.CrossEntropyLoss(label_smoothing=0.1)` (explicitly configured; library defaults: `weight=None`, `ignore_index=-100`, `reduction='mean'`) |
| **Optimizer** | `torch.optim.Adam` (explicitly configured: `weight_decay=1e-4`; library defaults verified in checkpoint: `betas=(0.9, 0.999)`, `eps=1e-8`, `amsgrad=False`) |
| **Learning Rate & Scheduler** | **Saved checkpoint run (`training_log.json` & checkpoint):** Phase 1 `lr=0.001`, Phase 2 `lr=0.0001` (`lr * 0.1`), `CosineAnnealingLR` (default `eta_min=0.0`; final epoch 40 `lr=0.0`). *(Note: current `ml/train.py` CLI default is `--lr 5e-4`; unused `ml/config.yaml` lists `0.0005`.)* |
| **Batch Size** | `8` (explicitly configured; `DataLoader` defaults `drop_last=False`, `pin_memory=False`) |
| **Number of Epochs** | `40` total in saved run (Phase 1: epochs 1–10 frozen; Phase 2: epochs 11–40 unfrozen; `patience=12`; saved checkpoint `epoch=40`). *(Unused `ml/config.yaml` lists `epochs=50`, `patience=10`.)* |
| **Train / Val / Test Split** | `153` train / `14` valid / `54` test (total `221` images from Roboflow export) |
| **Data Augmentation** | **Explicitly configured in `ml/train.py:get_transforms`:** `Resize((256, 256))`, `RandomCrop(224)`, `RandomHorizontalFlip(0.5)`, `RandomVerticalFlip(0.3)`, `RandomRotation(15)` (defaults: `NEAREST`, `expand=False`, `fill=0`), `ColorJitter(brightness=0.25, contrast=0.25)` (defaults: `saturation=0`, `hue=0`), `ToTensor()`, `Normalize(MEAN, STD)`. Val/Test/Inference: `Resize((224, 224))` -> `ToTensor()` -> `Normalize`. |
| **Inference Parameters** | `device="cpu"`, `top_k=3`, `torch.no_grad()`, `model.eval()` |
| **Confidence & Reliability Thresholds** | `CONFIDENCE_ACCEPT_THRESHOLD = 0.70`, `MIN_PRODUCTION_MACRO_F1 = 0.75`, `CLASSIFIER_HELD_OUT_MACRO_F1 = 0.0085` (explicitly configured in `backend/app/services/ml_classifier.py`). Because `0.0085 < 0.75`, `validate_model_prediction()` **always rejects** autonomous predictions (`validation_status="EXPERIMENTAL_MODEL_BELOW_GATE"`). |
| **Actual Evaluation Metrics (Complete Held-Out Test: 54/54 images, 47 canonical classes)** | **Top-1 Accuracy:** `1.85%` (`1/54`) · **Top-3 Accuracy:** `7.41%` (`4/54`) · **Macro-F1:** `0.0085` · **Balanced Accuracy / Macro Recall:** `0.0213` (`2.13%`) · **Macro Precision:** `0.0053` · **Train Class-Map Coverage of Test:** `34.04%` (`16/47` classes; 31 classes / 33 images unseen) · **Coverage at conf ≥ 0.50 / 0.70 / 0.90:** `0/54` (`0.0%`). Only `Cannizzaro Reaction` scored non-zero (`P=0.25, R=1.0, F1=0.40`). *(Legacy 21-image overlap-only subset `eval_report.json`: Top-1 `4.76%` [1/21], Top-3 `19.05%` [4/21].)* |
| **Training Log Summary** | `best_val_acc = 0.0` across all 40 epochs; `best_train_loss = 1.7686` (epoch 36); peak `train_acc = 72.55%` (epoch 36), final `train_acc = 62.09%` (epoch 40). |
| **Limitations** | Extreme data scarcity (3–12 images/class), severe label mismatch across splits (31/47 test classes and 4/7 valid classes unseen in train), `pdf1` source-document leakage across all 3 splits, collapse to only 8 distinct predicted labels on the test set, cannot extract SMILES or chemical equations. |
| **Exact Source Code Locations** | **Defined:** `ml/model.py` (`build_model`, `freeze_backbone`, `unfreeze_all`, `load_model_for_inference`) · **Trained:** `ml/train.py` (`train`, `run_epoch`, `get_transforms`) · **Evaluated:** `ml/evaluate.py` (`evaluate_complete_manifest`, `evaluate_model`) · **Standalone Inference:** `ml/predict.py` (`predict_reaction_type`) · **Backend Loaded & Executed:** `backend/app/services/ml_classifier.py` (`_load`, `classify_image`, `validate_model_prediction`, `get_models_status`) -> `backend/app/services/hybrid_resolver.py:resolve_reaction_from_image`. |

---

### 3.2 Model 2 — Faster R-CNN MobileNetV3-Large-320 FPN Diagram Detector (`sa_rxndiagram_detector`)

| Attribute | Verified Value / Implementation Detail |
|---|---|
| **Model Name & Architecture** | `torchvision.models.detection.fasterrcnn_mobilenet_v3_large_320_fpn` with replaced `FastRCNNPredictor(in_features=1024, num_classes=3)` |
| **Model Type** | Two-Stage Region-Based Object Detector (RPN + Multi-Scale RoIAlign + Fast R-CNN Head) |
| **Framework & Library** | PyTorch `2.14.0+cpu` + TorchVision `0.29.0+cpu` |
| **Pretrained or From Scratch** | Pretrained transfer learning (`FasterRCNN_MobileNet_V3_Large_320_FPN_Weights.DEFAULT` = `COCO_V1`; ImageNet-1K MobileNetV3-Large backbone). Library default `trainable_backbone_layers=None` resolves to **3** trainable final backbone stages (out of 6). |
| **Checkpoint Filename & Location** | `backend/models/sa_rxndiagram_detector/best_model.pth` (`76,036,717` bytes / ~72.51 MiB; `epoch=5`, `val_micro_f1=0.7072`); `last_checkpoint.pth` (`227,116,105` bytes / ~216.60 MiB); metrics in `test_metrics.json`, `training_history.json`, `test_classification_report.json`, `test_detection_error_matrix.json` |
| **Parameter Count** | Total: **`18,959,754`** parameters (`18,984,154` state_dict elements across 284 tensors; `cls_score` `(3, 1024)`, `bbox_pred` `(12, 1024)`) |
| **Dataset Used** | `opendatalab/SA-RxnDiagram-15k` (`15,000` upstream train / `400` upstream test PNGs). **Actual run trained on a subsampled subset:** `128` train images (`0.853%`) + `32` val images; evaluated on **all `400`** upstream test images. |
| **Input & Output Dimensions** | Input: variable-size RGB image `[0, 1]` `(3, H, W)` resized internally by `GeneralizedRCNNTransform` to **`min_size=(640,)`, `max_size=1024`** (explicitly overridden from library defaults `320`/`640`; ImageNet mean/std normalization). Output: per-image `boxes (M, 4)` in `[x1, y1, x2, y2]` pixel coords, `labels (M,)` in `{1, 2}`, `scores (M,)`. |
| **Number of Classes** | **3** (`0`: background, `1`: `structure`, `2`: `text`) |
| **Important Layers & Components** | MobileNetV3-Large + FPN (`out_channels=256`) -> 3-level AnchorGenerator (`sizes=((32,64,128,256,512),)*3`, `aspect_ratios=((0.5,1.0,2.0),)*3`) -> RPN -> `MultiScaleRoIAlign` (`7×7`, `sampling_ratio=2`) -> `TwoMLPHead` (`Linear(12544, 1024)` -> `ReLU` -> `Linear(1024, 1024)` -> `ReLU`) -> `FastRCNNPredictor` (`cls_score: 1024->3`, `bbox_pred: 1024->12`) |
| **Activation Functions** | `ReLU`, `Hardswish`, `Hardsigmoid` (MobileNetV3 blocks + RoI MLP head) |
| **Loss Function** | TorchVision Faster R-CNN summed 4-component multi-task loss (`loss = sum(losses.values())`): `loss_objectness` (RPN BCEWithLogits), `loss_rpn_box_reg` (RPN Smooth L1/L1), `loss_classifier` (RoI CrossEntropy), `loss_box_reg` (RoI Smooth L1) |
| **Optimizer** | `torch.optim.AdamW` (explicitly configured: `lr=2e-4`, `weight_decay=1e-4`; library defaults: `betas=(0.9, 0.999)`, `eps=1e-8`, `amsgrad=False`) |
| **Learning Rate & Scheduler** | `initial_lr=2e-4` with `CosineAnnealingLR` (saved `last_checkpoint.pth` shows resumed/extended schedule `T_max=3`, `eta_min=2e-6`, final `lr=2e-6`) + gradient clipping `clip_grad_norm_(..., 5.0)` + non-finite loss guard |
| **Batch Size** | `1` (explicitly enforced in `ml/sa_rxndiagram.py`) |
| **Number of Epochs** | **5** executed in saved run (`best_epoch=5`, `patience_left=4`; CLI default is `--epochs 15`, `--patience 4`) |
| **Train / Val / Test Split** | `128` train / `32` validation (deterministic multilabel-stratified split `seed=42`) / `400` complete upstream test set |
| **Data Augmentation** | **None** (only RGB `to_tensor` and `[x, y, w, h] -> [x1, y1, x2, y2]` box clipping) |
| **Inference Parameters & Confidence Thresholds** | `device="cpu"`, `torch.inference_mode()`, **`score_threshold=0.5`** (selected via val sweep: `0.20 -> 0.6865`, `0.35 -> 0.6898`, `0.50 -> 0.7072`), backend returns up to `25` detections (`detections[:25]`). Library RoI/RPN defaults: RPN `nms_thresh=0.7`, `post_nms_top_n_test=150`; RoI `score_thresh=0.05`, `nms_thresh=0.5`, `detections_per_img=100`. |
| **Actual Evaluation Metrics (400 Upstream Test Images, IoU ≥ 0.5, Score ≥ 0.5)** | **Micro Precision:** `75.66%` (`0.7566`) · **Micro Recall:** `49.15%` (`0.4915`) · **Micro F1:** `59.59%` (`0.5959`) · **`structure` class:** TP=`2835`, FP=`734`, FN=`1431`, **P=`79.43%`, R=`66.46%`, F1=`72.37%`** · **`text` class:** TP=`1174`, FP=`556`, FN=`2716`, **P=`67.86%`, R=`30.18%`, F1=`41.78%`** · **COCO mAP:** Not computed / Not found. |
| **Limitations** | Localizes `structure`/`text` boxes only (does **not** transcribe SMILES or identify species); trained on only `0.853%` (128/15,000) of training images for 5 CPU epochs; low `text` recall (`30.18%`); checkpoint excluded from Docker/Render images via `.dockerignore`; upstream dataset has a license metadata conflict (`CC BY-NC 4.0` HF card vs `CC BY 4.0` JSON); minor bug at `ml/sa_rxndiagram.py:474` omits `.to(device)` on input image tensors (CPU-safe, would fail on CUDA). |
| **Exact Source Code Locations** | **Defined / Trained / Evaluated:** `ml/sa_rxndiagram.py` (`_make_model`, `train`, `load_detector`, `predict_diagram`, `_detection_metrics`) · **Backend Loaded & Executed:** `backend/app/services/ml_classifier.py` (`_load_detector`, `detect_diagram_regions`, `get_models_status`) -> `backend/app/services/hybrid_resolver.py:resolve_reaction_from_image` -> rendered in `js/visualizer-page.js:renderCvOverlay`. |

---

### 3.3 Model 3 — EasyOCR (`1.7.2`): CRAFT Detector + `english_g2` CRNN Recognizer

| Attribute | Verified Value / Implementation Detail |
|---|---|
| **Model Name & Architecture** | Two-stage pretrained OCR pipeline: **(1) CRAFT** (Character Region Awareness for Text Detection: VGG-16-BN backbone + U-Net upsampling producing region & affinity score maps) + **(2) `english_g2` CRNN** (ResNet feature extractor + BiLSTM sequence modeler + CTC decoder; `input_channel=1`, `output_channel=256`, `hidden_size=256`) |
| **Model Type** | Scene/Document Text Detection CNN (CRAFT) + Sequence Recognition CRNN (CNN + BiLSTM + CTC) |
| **Framework & Library** | `easyocr==1.7.2` on PyTorch `2.14.0+cpu` + OpenCV |
| **Pretrained or From Scratch** | 100% Pretrained (inference-only; not fine-tuned in this repository) |
| **Checkpoint Filename & Location** | Stored externally outside repo (`C:\Users\Meetal Gaikwad\.EasyOCR\model\` locally; `/app/backend/.cache/easyocr` in Docker Compose; `/tmp/chemvision_easyocr` on Render): `craft_mlt_25k.pth` (`83,152,330` bytes / ~79.30 MiB) and `english_g2.pth` (`15,143,997` bytes / ~14.44 MiB) |
| **Dataset Used (Pretraining)** | Pretrained upstream by JaidedAI (CRAFT on SynthText / ICDAR MLT-25k; `english_g2` on synthetic/scene English text). Evaluated locally on ChemVision test reaction PNGs. |
| **Input & Output Dimensions** | Input: BGR or grayscale OpenCV image array (resized to `<= 1400 px` max dimension by `image_preprocessing.py`, `canvas_size=2560` library default). Output: list of `(bbox_4pts, text_str, confidence_float)` segments over EasyOCR's 97-character English alphanumeric+symbol charset. |
| **Explicitly Configured Parameters (`backend/vision/easyocr_engine.py`)** | `Reader(["en"], gpu=False, verbose=False, download_enabled=(env != "false"), model_storage_directory=<resolved_dir>)`; `reader.readtext(image_input)` called with zero overrides. |
| **EasyOCR Library Defaults Used** | `detect_network='craft'`, `recog_network='standard'`, `quantize=True`, `decoder='greedy'`, `beamWidth=5`, `batch_size=1`, `min_size=20`, `contrast_ths=0.1`, `adjust_contrast=0.5`, `text_threshold=0.7`, `low_text=0.4`, `link_threshold=0.4`, `canvas_size=2560`, `mag_ratio=1.0`, `slope_ths=0.1`, `ycenter_ths=0.5`, `height_ths=0.5`, `width_ths=0.5`, `bbox_min_score=0.2`, `bbox_min_size=3`. |
| **Pipeline Confidence & Early-Stop Thresholds** | Variant early-stop (`reaction_text_extractor.py:243`): `exact_match and ((parsed is not None and conf >= 0.35) or conf >= 0.50)`. Review flag (`needs_user_review` / `requires_verification`): `not (formula_match and ocr_confidence >= 0.55)`. |
| **Actual Evaluation Metrics** | **On `CHEMVISION.v7i.coco`:** Not measurable (no transcription ground truth). **Baseline 7-image test (`docs/OCR_EVALUATION.md`, 2026-12-10):** `6/7` (`85.7%`) resolved. **Post-fix 45-case real EasyOCR benchmark (2026-12-11):** **`45/45` (`100%`) passed** — `17/17` curated reactions with subtitles, `17/17` bare equation-only PNGs, `3/3` built-in samples, `2/2` top-title slides, `3/3` graphic-arrow images, `2/2` textbook word/diagram images, and `1/1` negative unsupported rejection (`Xe + Au -> Pt + U`). |
| **Limitations** | Cannot transcribe unlabeled 2D skeletal line drawings into SMILES; sensitive to small/blurry subscripts without normalization; slow cold startup (~28–65 s first CPU load) though warm runs take ~2–5 s; character confidence does not guarantee chemical balance. |
| **Exact Source Code Locations** | `backend/vision/easyocr_engine.py` (`get_ocr_reader`, `run_easyocr`, `is_ocr_available`), `backend/vision/reaction_text_extractor.py` (`extract_reaction_from_image`, `normalize_ocr_text`, `parse_equation`), invoked by `hybrid_resolver.py:resolve_reaction_from_image` and `routes/reaction_hybrid.py:vision_upload_and_ocr`. |

---

### 3.4 Unused Dependency & Non-Integrated Research Candidates
- **`pytesseract` (`0.3.13`) / `tesseract-ocr`:** Listed in `backend/requirements.txt` and `Dockerfile`, but **never imported or called** in any Python file.
- **MolScribe & DECIMER:** Documented as OCSR (Image-to-SMILES) research candidates in `docs/ML_MODEL_AUDIT.md`, **not downloaded, installed, or integrated** (excluded due to 1.13–6.49 GB weights and lack of an in-repo OCSR evaluation benchmark).
- **RDKit (`2024.9.4`):** Deterministic rule/physics-based cheminformatics toolkit (`backend/chemistry/`), **not** an ML model—serves as the authoritative chemistry validation and 3D geometry engine.

### 3.5 Comprehensive Model Comparison Table

| Dimension | EfficientNet-B0 Classifier | Faster R-CNN Diagram Detector | EasyOCR (CRAFT + CRNN) | RDKit Engine *(Non-ML)* |
|---|---|---|---|---|
| **Task** | Whole-image reaction-name classification | `structure` / `text` region localization | Text detection & equation OCR | SMILES validation, balance, 3D/2D geometry |
| **Type** | CNN (MBConv + SE) | Two-stage Object Detector (RPN + FPN) | CNN (CRAFT) + BiLSTM-CTC (CRNN) | Deterministic Cheminformatics |
| **Pretrained Base** | ImageNet-1K (`IMAGENET1K_V1`) | COCO (`COCO_V1`) + MobileNetV3 | JaidedAI MLT-25k + `english_g2` | N/A (algorithmic) |
| **Fine-Tuned Here?** | Yes (40 epochs, CPU) | Yes (5 epochs, CPU) | No (inference-only) | N/A |
| **Parameters** | `4,048,540` | `18,959,754` | External (~94 MiB total weights) | N/A |
| **Classes / Output** | 32 reaction classes | 3 classes (`bg`, `structure`, `text`) | 97-char English string + boxes | Canonical SMILES, 3D coords, 2D SVG |
| **Dataset** | `CHEMVISION.v7i.coco` (153/14/54) | `SA-RxnDiagram-15k` (128/32/400) | Pretrained; tested on 45 reaction PNGs | 17 curated KB + arbitrary SMILES |
| **Primary Metric** | Top-1 `1.85%`, Macro-F1 `0.0085` (54 test) | Micro-F1 `59.59%` (`structure` `72.37%`, `text` `41.78%`) | `45/45` (`100%`) on post-fix equation/diagram suite | `17/17` curated + 4-level validation `100%` |
| **Live Pipeline Role** | **Gated auxiliary metadata only** (never authoritative) | **Live visual bounding-box overlay** (`#cvOverlayCanvas`) | **Primary image-to-text extractor** | **Authoritative validation & 3D/2D engine** |
| **In Docker Image?** | No (`.dockerignore` excludes `.pth`) | No (`.dockerignore` excludes `.pth`) | Yes (auto-downloaded/cached) | Yes (`rdkit==2024.9.4`) |

---

## 4. Dataset Analysis

No `.csv` datasets exist anywhere in the workspace. All structured data consists of **2 computer-vision datasets**, **2 in-repository curated Python knowledge/learning datasets**, **1 built-in vision sample set**, and **1 live external API lookup**.

### 4.1 Dataset 1 — `CHEMVISION.v7i.coco` (Roboflow COCO Reaction Image Dataset)
- **Location:** `CHEMVISION.v7i.coco/{train,valid,test}/`
- **Source & License:** Roboflow Universe (`universe.roboflow.com/resqpetai/chemvision`, v7, exported 2026-09-26), **CC BY 4.0**.
- **Size & Format:** **221** JPEG images + **3** COCO JSON manifests (`_annotations.coco.json`), **221** bounding-box annotations (exactly 1 full-frame box per image; average bbox area coverage `99.54%` train / `100.0%` valid / `99.55%` test).
- **JSON Fields:**
  - `categories[]`: `id` (`0..88`; `0` is `reaction-elements`, `1..88` are raw reaction names), `name`, `supercategory`.
  - `images[]`: `id`, `file_name`, `width`, `height`, `license`, `date_captured`, `extra`.
  - `annotations[]`: `id`, `image_id`, `category_id`, `bbox`, `area`, `segmentation`, `iscrowd`.
- **Splits & Class Coverage (verified via `ml/audit_dataset.py` & `docs/dataset_report.json`):**
  - **`train`:** `153` images, `39` raw labels → **`32` canonical classes** (`3`–`12` images/class; max `12` for `Clemmensen Reduction` and `Gattermann Reaction`).
  - **`valid`:** `14` images, `7` raw labels → **`7` canonical classes** (`4` classes / `8` images unseen in train; only `3` classes / `6` images overlap train).
  - **`test`:** `54` images, `52` raw labels → **`47` canonical classes** (`31` classes / `33` images unseen in train; only `16` classes / `21` images overlap train).
- **Preprocessing & Cleaning:**
  - *Roboflow export:* Auto-orient (EXIF stripped), resize fit-within `880×880`, grayscale (CRT phosphor), 3× augmentation per source (H/V flip 50%, 90° rotations, ±15° rotation, ±5% brightness, ±4% exposure).
  - *In-code cleaning (`ml/dataset.py`):* `CANONICAL_MAP` maps 88 raw noisy/typo labels to 67 canonical names (e.g., `Clamensen Reduction` → `Clemmensen Reduction`). `ReactionDataset` enforces strict 1-annotation/image and `Image.verify()` validation.
- **Data Quality Audit Findings:** `0` exact SHA-256 duplicate images, **but** source-document group `pdf1` overlaps across **all three splits** (`train`, `valid`, `test`), creating source leakage alongside severe train/test class mismatch.
- **Model Connection:** Used exclusively by `ml/train.py`, `ml/evaluate.py`, `ml/audit_dataset.py`, and `research/plot_saved_evaluation.py` for EfficientNet-B0.

### 4.2 Dataset 2 — `opendatalab/SA-RxnDiagram-15k` (Cached Reaction Diagram Detection Dataset)
- **Location:** Cached in `ml/.cache/sa_rxndiagram/hfhub/datasets--opendatalab--SA-RxnDiagram-15k/snapshots/928d97b965535058e8df608271c76d1495125308/` (`train_set.zip`: `5.07 GB`; `test_set.zip`: `267.2 MB`).
- **Source & License:** Hugging Face Hub `opendatalab/SA-RxnDiagram-15k` (Sci-Align / RxnCaption, arXiv:2511.02384). **License Conflict Identified:** HF card lists **CC BY-NC 4.0**, while embedded `ground_truth.json` lists **CC BY 4.0**.
- **Size & Format:** **15,400** PNG literature reaction diagrams (`15,000` train / `400` test; 0 corrupt), **165,468** annotated bounding boxes (`157,312` train / `8,156` test), and **48,255** reaction records (`45,426` train / `2,829` test). Annotations live inside `images[].bboxes[]` (`bbox: [x, y, w, h]`, `category_id`, `category`, `attribute`, `text`, `region_id`) and `images[].reactions[]` (`reactants`, `conditions`, `products`).
- **Categories Used:** `1: structure` (`88,151` train / `4,266` test = `92,417`) and `2: text` (`69,161` train / `3,890` test = `73,051`). Categories `3: identifier` and `4: supplement` have `0` instances. Fine attributes (`T-condition`, `P-reactant`, `P-product`, `T-reactant`, `P-condition`, `T-product`, `unknown`) were audited (`docs/sa_rxndiagram_*_audit.json`) but not used as detector classes.
- **Cleaning & Splitting (`ml/sa_rxndiagram.py`):** Converts `[x, y, w, h]` → `[x1, y1, x2, y2]` and clips out-of-bounds boxes (`28` train + `112` test boxes clipped; `0` discarded). Deterministic multilabel stratified split (`_split_train_records`, `seed=42`, `val_fraction=0.1`) subsampled to **`128` train / `32` val** for the CPU training run, evaluated on all **`400`** untouched test images. No augmentation applied.
- **Model Connection:** Trains `sa_rxndiagram_detector/best_model.pth`, loaded by `ml_classifier.py:detect_diagram_regions()` for visualizer bounding-box overlays.

### 4.3 Dataset 3 — Curated Reaction Knowledge Base (`backend/app/services/common_reactions.py`)
- **Format & Size:** In-repo Python list `COMMON_REACTIONS` + lookup dict `CURATED_REACTIONS_BY_ID` containing **17 scientifically validated reactions** (**7 Easy, 7 Medium, 3 Hard**) spanning 13 reaction categories, **30** reactant SMILES, and **28** product SMILES (**31** unique SMILES).
- **Schema (26 keys per reaction):** `reaction_id`, `key`, `aliases`, `reaction_name`, `difficulty`, `equation`, `reaction_type`, `reaction_category`, `summary`, `mechanism`, `reactants`, `products`, `reagents`, `catalysts`, `catalyst`, `solvents`, `conditions`, `temperature`, `pressure`, `coefficients`, `smiles`, `safety_notes`, `bond_changes`, `mechanism_steps`, `scientific_references`, `validation_status`.
- **Complete 17-Reaction Inventory:**

| # | Reaction ID | Reaction Name | Tier | Balanced Equation | Reaction Type | Catalyst |
|---:|---|---|---|---|---|---|
| 1 | `rxn_easy_methane_combustion` | Methane Combustion | Easy | `CH4 + 2O2 -> CO2 + 2H2O` | Combustion | None |
| 2 | `rxn_easy_hydrogen_combustion` | Hydrogen Combustion | Easy | `2H2 + O2 -> 2H2O` | Synthesis / Combustion | None |
| 3 | `rxn_easy_acid_base_neutralization` | Acid–Base Neutralization | Easy | `HCl + NaOH -> NaCl + H2O` | Neutralization | None |
| 4 | `rxn_easy_ethene_hydrogenation` | Ethene Hydrogenation | Easy | `C2H4 + H2 -> C2H6` | Addition / Hydrogenation | Ni / Pd / Pt |
| 5 | `rxn_easy_water_electrolysis` | Water Electrolysis | Easy | `2H2O -> 2H2 + O2` | Decomposition | Pt / Ni electrodes |
| 6 | `rxn_easy_h2o2_decomposition` | Hydrogen Peroxide Decomposition | Easy | `2H2O2 -> 2H2O + O2` | Decomposition | MnO₂ (optional) |
| 7 | `rxn_easy_co_oxidation` | Carbon Monoxide Oxidation | Easy | `2CO + O2 -> 2CO2` | Combustion / Oxidation | Pt / Pd metals |
| 8 | `rxn_med_fischer_esterification` | Fischer Esterification | Medium | `CH3COOH + C2H5OH -> CH3COOC2H5 + H2O` | Esterification | Conc. H₂SO₄ |
| 9 | `rxn_med_sn2_substitution` | SN2 Nucleophilic Substitution | Medium | `C2H5Br + OH- -> C2H5OH + Br-` | Nucleophilic Substitution (SN2) | None |
| 10 | `rxn_med_ethanol_oxidation_ethanal` | Ethanol Oxidation to Ethanal | Medium | `2C2H5OH + O2 -> 2CH3CHO + 2H2O` | Controlled Oxidation | Cu/Ag or PCC |
| 11 | `rxn_med_ethanol_full_oxidation` | Ethanol Oxidation to Acetic Acid | Medium | `C2H5OH + O2 -> CH3COOH + H2O` | Oxidation | None |
| 12 | `rxn_med_haber_bosch` | Haber–Bosch Ammonia Synthesis | Medium | `N2 + 3H2 -> 2NH3` | Synthesis | Iron-based catalyst |
| 13 | `rxn_med_ethanol_dehydration` | Ethanol Dehydration | Medium | `C2H5OH -> C2H4 + H2O` | Elimination | Conc. H₂SO₄ or Al₂O₃ |
| 14 | `rxn_med_propene_hbr` | Hydrobromination of Propene | Medium | `C3H6 + HBr -> C3H7Br` | Electrophilic Addition | None |
| 15 | `rxn_hard_diels_alder` | Diels–Alder Cycloaddition | Hard | `C5H6 + C4H2O3 -> C9H8O3` | [4+2] Cycloaddition | None |
| 16 | `rxn_hard_aldol_condensation` | Aldol Condensation (Acetaldehyde) | Hard | `2CH3CHO -> CH3CH=CHCHO + H2O` | Condensation | Aqueous NaOH |
| 17 | `rxn_hard_benzene_nitration` | Electrophilic Aromatic Substitution (Benzene Nitration) | Hard | `C6H6 + HNO3 -> C6H5NO2 + H2O` | Electrophilic Aromatic Substitution | Conc. H₂SO₄ |

- **App Connection:** Core authoritative source for `hybrid_resolver.py`, `reaction_hybrid.py`, `explanation_service.py`, and RDKit 3D scene generation. Every single entry is verified atom- and charge-balanced in `test_hybrid_system.py`.

### 4.4 Dataset 4 — Learning Content Seed Datasets (`backend/app/services/learning_content.py`)
Idempotently seeded into SQLite/PostgreSQL at startup by `seed_learning_content(db)` (`backend/app/main.py`):
- **Flashcards (`FLASHCARDS`):** **12** records (`5` easy, `5` medium, `2` hard) across 8 chemistry topics (`topic`, `difficulty`, `front`, `back`, `example`).
- **Quiz Questions (`QUIZ_QUESTIONS`):** **11** multiple-choice questions (`4` easy, `3` medium, `4` hard) with **44** choices (`topic`, `difficulty`, `prompt`, `choices`, `correct`, `explanation`) covering all 8 UI topics.

### 4.5 Demo Vision Samples & External Runtime Lookup
- **One-Click Vision Samples (`GET /api/vision/samples/{sample_id}`):** 3 allowlisted samples (`methane_combustion` from `backend/uploads/test_methane_combustion.png`, `ethene_hydrogenation` & `benzene_nitration` dynamically rendered as `920×220` crisp RGB PNGs via Pillow).
- **PubChem PUG-REST (`molecule_lookup.py`):** On-demand external HTTP lookup (`timeout=6.0s`, top 10 compounds) used in Molecular Studio when local RDKit SMILES parsing does not match directly.

---

## 5. Complete End-to-End Project Workflow

### 5.1 Primary Workflow A — Reaction Image Upload to 3D Transformation & Voice Narration

| Stage | What Happens | Technology | File & Function | Input | Output | Next Stage |
|---|---|---|---|---|---|---|
| **1. Auth & API Discovery** | User logs in or signs up; frontend checks `chemvision_token` and auto-discovers ChemVision backend on local ports (`8000`/`8001`) via `/health`. | Vanilla JS, Fetch API, JWT HS256, Bcrypt | `js/api.js` (`ensureApiBase`, `probeChemVisionHealth`), `js/auth-page.js`, `backend/app/routes/auth.py` (`login`, `signup`) | Email + password (or signup form) | Bearer JWT + `UserProfile` stored in `localStorage` | Redirects to `dashboard.html` |
| **2. Image Selection & Upload** | User picks a file, drags-and-drops onto `#dz`, or clicks one of 3 sample buttons (`[data-sample-id]`); client sends `FormData` with `150000 ms` timeout and duplicate-upload guard. | HTML5 File/Drag API, Fetch `FormData` | `js/dashboard-page.js` (`upload`), `js/api.js` (`uploadReaction`, `visionSampleBlob`) | PNG / JPG / WEBP file (≤ 8 MB) | `POST /api/reactions/upload` multipart HTTP request | FastAPI upload route |
| **3. Upload Validation & Persistence** | Backend checks MIME/extension allowlist, streams in 1 MB chunks enforcing `<= 8 MB` & non-empty size, saves with UUID filename, and verifies image bytes & `>= 8×8` dims via Pillow. | FastAPI `UploadFile`, Pillow | `backend/app/routes/reactions.py` (`upload_reaction`), `backend/vision/image_validator.py` (`validate_and_save_upload`, `validate_image_file`) | Multipart `UploadFile` | Verified file path in `UPLOAD_DIR` + image metadata | `process_reaction_image` -> `resolve_reaction_from_image` |
| **4. OpenCV Preprocessing & EasyOCR** | Downscales images `> 1400 px`, builds 3–5 adaptive OpenCV variants (`original`, optional `upscaled_2x` if `< 700 px`, `clahe`, optional `inverted_otsu` if mean `< 140`, `otsu`), runs EasyOCR (`en`, CPU), normalizes Unicode/arrows/chemical lookalikes, parses reactants/products & conditions, and breaks early on match. | OpenCV, EasyOCR (CRAFT + `english_g2`), Regex | `backend/vision/image_preprocessing.py` (`preprocess_image_variants`), `easyocr_engine.py` (`run_easyocr`), `reaction_text_extractor.py` (`extract_reaction_from_image`, `normalize_ocr_text`, `parse_equation`), `condition_parser.py` (`parse_reaction_conditions`) | Validated image path | `raw_text`, `normalized_text`, `ocr_confidence`, `parsed_equation`, `parsed_conditions` | Auxiliary ML + Hybrid KB resolution |
| **5. Auxiliary ML & Region Detection** | Runs EfficientNet-B0 (`classify_image`, top-3) + reliability gate (`validate_model_prediction` -> always `EXPERIMENTAL_MODEL_BELOW_GATE`) and Faster R-CNN (`detect_diagram_regions`, `score_threshold=0.5`, capped to 25 boxes). | PyTorch, TorchVision | `backend/app/services/ml_classifier.py` (`classify_image`, `validate_model_prediction`, `detect_diagram_regions`) | Image path | `ml_auxiliary` JSON (gated predictions + `diagram_regions` bboxes) | Hybrid KB matching |
| **6. Hybrid Knowledge Base Resolution** | Resolves via ordered cascade: (a) arrowless formula-set match (if no `->`), (b) `match_common_reaction` exact stoichiometry/alias scoring, (c) `_recover_curated_equation` fuzzy `SequenceMatcher` (`>= 0.80`, margin `>= 0.06`), (d) `_match_diagram_keywords` (37 multi-term signatures / word equations). Unmatched inputs yield `UNSUPPORTED_INPUT` without fabricating products. | Python `difflib`, `collections.Counter` | `backend/app/services/hybrid_resolver.py` (`resolve_reaction_from_image`, `_match_arrowless_formula_set`, `match_common_reaction`, `_recover_curated_equation`, `_match_diagram_keywords`) | Normalized OCR text + parsed equation | Matched curated reaction dict (`OCR_ASSISTED_MATCH`) or `UNSUPPORTED_INPUT` payload | RDKit 3D/2D generation |
| **7. RDKit 3D/2D & Bond Analysis** | Generates explicit-H `ETKDGv3` 3D conformers (`seed=0xC0FFEE`) + `MMFF94`/`UFF` (`maxIters=250`), separates ionic fragments (`2.6 Å`), draws `240×160` 2D SVGs, computes bond-change diffs + 4-stage mechanism steps, and generates Beginner/Detailed 8-part explanations. | RDKit `2024.9.4` | `backend/chemistry/molecular_3d.py` (`generate_3d_conformer`, `smiles_to_2d_svg`, `molecule_to_3d_record`), `bond_analyzer.py` (`analyze_reaction_bonds`), `molecule_service.py` (`build_visualization_data`), `explanation_service.py` (`build_educational_explanations`) | Curated reaction SMILES + coefficients + metadata | Complete `visualization_data` JSON (`engine: "rdkit"`, 3D atoms/bonds, `svg_2d`, `bond_changes`, `explanations`, `ml_auxiliary`) | SQLAlchemy DB save |
| **8. Database Persistence & Redirect** | Persists `Reaction` row scoped to `current_user.id` and returns HTTP `201 ReactionRead` (exposing `/api/reactions/{id}/image`); dashboard redirects browser to `visualizer.html?id={id}`. | SQLAlchemy 2.0, SQLite/PostgreSQL | `backend/app/routes/reactions.py` (`upload_reaction`), `js/dashboard-page.js` (`window.location.assign`) | Complete resolved reaction dict | Saved DB `Reaction.id` + redirect URL | Visualizer loading |
| **9. 3D Scene, Atom Matching & Animation** | `visualizer-page.js` fetches `GET /api/reactions/{id}`, builds dark `#050811` PBR Three.js scene + glowing perspective grid floor, runs Hungarian + BFS + 2-opt element-conserving atom matching, computes rigid-fragment quaternion slerp & parabolic flight arcs, renders 2D SVGs + Faster R-CNN CV overlay canvas. | Three.js r128, WebGL, Canvas 2D | `js/visualizer-page.js` (`loadReaction`, `renderMoleculeScene`, `matchReactionAtoms`, `buildPerspectiveGridFloor`, `applyReactionProgress`, `render2DStructures`, `renderCvOverlay`), `js/three-studio.js` | `ReactionRead` JSON + authenticated source image blob | Live interactive 3D molecular transformation viewport + insight panels | Playback & voice narration |
| **10. Synchronized 5-Phase Narration & OCR Edit** | Pressing Play advances `reactionT` (`0..1`, `15.0s` at `1×`), triggering 5 reaction-specific Web Speech phases (holding phase ends up to `6500 ms` until speech finishes) with Pause/Reset/Speed/Mute sync. If OCR needs editing, user edits `#ocrEditInput` → `POST /api/reactions/{id}/reanalyze` (`USER_CORRECTED_INPUT`) and scene re-renders cleanly. | Web Speech API (`speechSynthesis`), Fetch API | `js/visualizer-page.js` (`buildReactionNarrationScripts`, `createNarrationController`, `#ocrReanalyzeBtn`), `backend/app/routes/reactions.py` (`reanalyze_reaction`) | User transport controls or edited equation string | Real-time animated 3D bonds/atoms + synchronized audio (or updated DB reaction & 3D scene) | Complete / Export PNG or JSON Report |

### 5.2 Secondary Workflows
- **Workflow B — Direct Text Equation, Reaction SMILES, or Curated Demo Card:** `dashboard.html` `#textAnalyzeForm` or `[data-visualize-id]` → `POST /api/reaction/analyze` → `hybrid_resolver.py:resolve_reaction_from_input` (supports `reaction_id`, reaction SMILES `A.B>>C.D` with 4-level RDKit `validate_reaction_balance`, or text equations) → saves `Reaction` row (`CURATED_LIBRARY_MATCH`) → redirects to `visualizer.html?id={id}`.
- **Workflow C — Molecular Studio (`studio.html`):** `#molSearch` (450 ms debounce) → `GET /api/studio/search` → local RDKit SMILES check first, fallback to PubChem PUG-REST (`timeout=6.0s`) → `POST /api/studio/validate` → renders RDKit 2D SVG, 8 molecular descriptors, and Three.js PBR 3D molecule → `POST /api/studio/molecules` persists `SavedMolecule`.
- **Workflow D — Learning & Progress (`flashcards.html`, `quiz.html`, `profile.html`):**
  - Flashcards fetch `GET /api/flashcards` (with `topic`/`q`/`mode=revision`) and submit `POST /api/flashcards/{id}/review` updating spaced-repetition `next_review_at` (+12 h / +1 d / +2 d / +7 d).
  - Quizzes fetch `GET /api/quizzes/questions` (choices without `is_correct`), run live `MM:SS` timer, and submit `POST /api/quizzes/submit` for server-side grading (`QuizAttempt` + `QuizResponse`).
  - Profile fetches `GET /api/profile` & `GET /api/profile/progress`, computing consecutive UTC-day `learning_streak_days` across reactions, saved molecules, flashcard reviews, and quiz attempts.

---

## 6. Complete System Architecture

### 6.1 Architectural Overview
ChemVision AI follows a **modular multi-tier client–server architecture** separating concerns across five layers:
1. **Presentation & Interactive 3D Layer (Static Vanilla HTML5/CSS3/JS + Three.js r128 + Web Speech API):** 8 active pages sharing `js/api.js`, `js/theme.js`, `js/three-studio.js`, and `theme-polish.css`, communicating exclusively via authenticated JSON/multipart REST calls.
2. **API Gateway & Security Layer (FastAPI `0.115.6` + Uvicorn + Optional Nginx Reverse Proxy):** 36 HTTP routes across 7 routers + static file allowlist, JWT Bearer authentication (`HS256`), `bcrypt` password hashing, HTTP security headers middleware, and strict per-user `user_id` ownership isolation.
3. **Hybrid Vision & AI/ML Layer (`backend/vision/` + `backend/app/services/ml_classifier.py`):** Byte-level Pillow validation → OpenCV adaptive preprocessing → EasyOCR (CRAFT + CRNN) + chemical normalization + condition regexes, paired with reliability-gated EfficientNet-B0 telemetry and Faster R-CNN `structure`/`text` region detection.
4. **Deterministic Cheminformatics & Knowledge Layer (`backend/chemistry/` + `common_reactions.py` + `hybrid_resolver.py`):** 17 curated balanced reactions, 4-level RDKit validation (`molecular_validity`, `stoichiometric_balance`, `reaction_plausibility`, `mechanism_validation`), `ETKDGv3` + `MMFF94`/`UFF` 3D conformers, `MolDraw2DSVG` 2D SVGs, bond diffs, and Beginner/Detailed explanations.
5. **Relational Persistence & External Services Layer (SQLAlchemy 2.0 + SQLite / PostgreSQL 16 + PubChem PUG-REST):** 9 normalized ORM tables with `pool_pre_ping=True`, automatic schema column guard (`ensure_schema_columns`), idempotent startup seeding (`seed_learning_content`), UUID-named private file storage, and PubChem name lookup fallback.

### 6.2 Diagram 1 — Overall System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend Layer (Browser - HTML5 / CSS3 / Vanilla JS)"]
        Pages["8 Active Pages (home, signup, dashboard, visualizer, studio, flashcards, quiz, profile)"]
        ApiJS["API Client (js/api.js - Auto-Discovery + Bearer JWT)"]
        ThreeJS["3D PBR Visualizer & Studio (Three.js r128 + js/three-studio.js + js/visualizer-page.js)"]
        TTS["Voice Narrator (Web Speech API - 5 Phases)"]
        Pages --> ApiJS
        Pages --> ThreeJS
        ThreeJS --> TTS
    end

    subgraph Edge["HTTP Edge / Serving Layer"]
        Nginx["Optional Nginx 1.27 Reverse Proxy (docker-compose) or FastAPI Same-Origin Allowlist"]
    end

    subgraph Backend["FastAPI Application Layer (backend/app/)"]
        Main["main.py (CORS, Security Headers, 7 Routers, Startup Seeding)"]
        Routes["Routers: auth, profile, reactions, reaction_hybrid, studio, flashcards, quizzes"]
        Security["security.py (Bcrypt + HS256 JWT + Owner Isolation)"]
        Main --> Routes
        Routes --> Security
    end

    subgraph VisionML["Vision & AI/ML Services"]
        ImgVal["image_validator.py (MIME + 8 MB + Pillow)"]
        PreOCR["image_preprocessing.py + easyocr_engine.py + reaction_text_extractor.py + condition_parser.py"]
        EffNet["EfficientNet-B0 Classifier (Gated Auxiliary Only)"]
        FRCNN["Faster R-CNN MobileNetV3-Large FPN (structure/text Boxes)"]
        ImgVal --> PreOCR
        ImgVal --> EffNet
        ImgVal --> FRCNN
    end

    subgraph ChemCore["Hybrid Resolver & Deterministic Chemistry Core"]
        Resolver["hybrid_resolver.py (10-Step Cascade + Provenance)"]
        KB["common_reactions.py (17 Curated Balanced Reactions)"]
        RDKit["backend/chemistry/ (RDKit SMILES, 4-Level Validator, ETKDGv3 3D, 2D SVG, Bond Diff)"]
        Expl["explanation_service.py (Beginner & Detailed 8-Part Guides)"]
        Resolver --> KB
        Resolver --> RDKit
        Resolver --> Expl
    end

    subgraph DataExt["Persistence & External Services"]
        DB[("SQLite (dev) / PostgreSQL 16 (prod) - 9 ORM Tables")]
        Uploads[("Private Local / Volume Upload Storage (UUID Files)")]
        PubChem["PubChem PUG-REST API (6s Timeout Fallback)"]
    end

    ApiJS -->|"HTTPS / HTTP REST + Multipart"| Nginx
    Nginx --> Main
    Routes --> ImgVal
    PreOCR --> Resolver
    EffNet --> Resolver
    FRCNN --> Resolver
    Routes --> Resolver
    Routes --> DB
    Routes --> Uploads
    Routes --> PubChem
```

### 6.3 Diagram 2 — Complete Project Workflow

```mermaid
flowchart TD
    Start(["User Opens ChemVision AI"]) --> Auth{"Authenticated JWT?"}
    Auth -->|"No"| Login["signup.html -> POST /api/auth/login or /signup"]
    Login --> Dash["dashboard.html"]
    Auth -->|"Yes"| Dash

    Dash --> Choice{"User Action"}
    Choice -->|"Upload Image / Sample PNG"| Upload["POST /api/reactions/upload"]
    Choice -->|"Text Equation / SMILES / Demo Card"| Analyze["POST /api/reaction/analyze"]
    Choice -->|"Open Molecular Studio"| Studio["studio.html -> /api/studio/search & /validate"]
    Choice -->|"Study Flashcards / Take Quiz"| Learn["flashcards.html or quiz.html -> DB Spaced Repetition / Grading"]

    Upload --> ValImg["Pillow Byte & Size Check (<= 8 MB)"]
    ValImg --> OCR["OpenCV 3-5 Variants + EasyOCR + Glyph Fix + Conditions"]
    OCR --> AuxML["Auxiliary EfficientNet-B0 (Gated) + Faster R-CNN Boxes"]
    AuxML --> ResolveImg["Hybrid KB Cascade (Arrowless / Formula / Fuzzy / Diagram)"]

    Analyze --> ResolveTxt["Curated ID / SMILES Balance / Text Equation Resolution"]

    ResolveImg --> Found{"Matched or Balanced?"}
    ResolveTxt --> Found

    Found -->|"Yes"| Gen3D["RDKit ETKDGv3 + MMFF94/UFF 3D + 2D SVG + Bond Diff + Explanations"]
    Found -->|"No"| Unsup["Return UNSUPPORTED_INPUT (No Fabricated Products)"]

    Gen3D --> SaveDB["Persist Reaction Row in DB"]
    Unsup --> SaveDB
    SaveDB --> Viz["Redirect -> visualizer.html?id={id}"]

    Viz --> Render["Three.js Dark Grid PBR Scene + Atom Matching + Slerp Animation + 5-Phase TTS"]
    Viz --> EditOCR{"User Edits OCR Text?"}
    EditOCR -->|"Yes"| Reanalyze["POST /api/reactions/{id}/reanalyze (USER_CORRECTED_INPUT)"]
    Reanalyze --> Render
```

### 6.4 Diagram 3 — AI/ML & Vision Pipeline

```mermaid
flowchart LR
    InImg["Uploaded Image (PNG / JPG / WEBP)"] --> Pillow["image_validator.py (PIL verify, >= 8x8, <= 8 MB)"]
    Pillow --> Split1["OpenCV image_preprocessing.py (Cap <= 1400 px)"]
    Pillow --> Split2["EfficientNet-B0 (224x224 RGB, 32 Classes)"]
    Pillow --> Split3["Faster R-CNN MobileNetV3-Large FPN (640-1024 px, 3 Classes)"]

    Split1 --> V1["Variants: original, upscaled_2x (<700px), clahe, inverted_otsu (dark), otsu"]
    V1 --> EasyOCR["EasyOCR 1.7.2 (CRAFT Detector + english_g2 CRNN)"]
    EasyOCR --> Norm["normalize_ocr_text + _fix_formula_token + parse_equation + parse_reaction_conditions"]
    Norm --> Early{"Early Match? (conf >= 0.35 parsed / 0.50)"}
    Early -->|"Yes"| Resolver["hybrid_resolver.py"]
    Early -->|"No -> Next Variant"| V1

    Split2 --> Gate{"Reliability Gate (macro_f1 >= 0.75 & conf >= 0.70)"}
    Gate -->|"0.0085 < 0.75 -> Always Rejected"| AuxMeta["ml_auxiliary Telemetry (EXPERIMENTAL_MODEL_BELOW_GATE)"]
    AuxMeta --> Resolver

    Split3 --> Boxes["Filter score >= 0.5, Cap 25 Boxes (structure / text)"]
    Boxes --> AuxMeta

    Resolver --> RDKit["RDKit Validation + ETKDGv3 3D + 2D SVG"]
    RDKit --> Out["HybridReactionResponse / ReactionRead JSON"]
```

### 6.5 Diagram 4 — Frontend–Backend Communication

```mermaid
sequenceDiagram
    actor User
    participant Browser as "Browser (dashboard.html / visualizer.html)"
    participant ApiJS as "js/api.js (ChemVisionAPI)"
    participant FastAPI as "FastAPI Backend (port 8000 / 8001)"
    participant Vision as "Vision + ML + RDKit Services"
    participant DB as "SQLite / PostgreSQL DB"

    User->>Browser: Select or drop reaction image
    Browser->>ApiJS: uploadReaction(file) [timeoutMs = 150000]
    ApiJS->>FastAPI: GET /health (local port auto-discovery probe, 2000ms)
    FastAPI-->>ApiJS: 200 {"status":"ok","database":"available"}
    ApiJS->>FastAPI: POST /api/reactions/upload [Bearer JWT, FormData]
    FastAPI->>Vision: validate -> EasyOCR -> ML Aux -> Hybrid KB -> RDKit 3D
    Vision-->>FastAPI: Resolved reaction + visualization_data + ml_auxiliary
    FastAPI->>DB: INSERT INTO reactions (user_id, ...)
    DB-->>FastAPI: Reaction(id=N)
    FastAPI-->>ApiJS: 201 ReactionRead (image_path="/api/reactions/N/image")
    ApiJS-->>Browser: Reaction JSON
    Browser->>Browser: window.location.assign("visualizer.html?id=N")
    Browser->>FastAPI: GET /api/reactions/N [Bearer JWT]
    FastAPI-->>Browser: 200 ReactionRead (3D atoms/bonds, 2D SVG, explanations)
    Browser->>FastAPI: GET /api/reactions/N/image [Bearer JWT]
    FastAPI-->>Browser: 200 Image Blob (Cache-Control: private, no-store)
    Browser->>User: Render Three.js PBR 3D Transformation + 5-Phase Voice Narration + CV Overlay
```

### 6.6 Diagram 5 — Dataset Integration Architecture

```mermaid
flowchart LR
    D1[("CHEMVISION.v7i.coco | 221 JPEGs (153/14/54) | 32 Train Classes")] -->|"ml/dataset.py + ml/train.py"| M1["EfficientNet-B0 | best_model.pth (46.8 MiB)"]
    M1 -->|"ml/evaluate.py"| E1["docs/complete_test_evaluation.json | Top-1: 1.85%, Macro-F1: 0.0085"]
    M1 -->|"ml_classifier.py (Gated)"| App["ChemVision Hybrid Backend"]
    E1 -->|"Reads Gate Metric"| App

    D2[("SA-RxnDiagram-15k | 15,400 PNGs (128/32/400 used) | structure & text")] -->|"ml/sa_rxndiagram.py"| M2["Faster R-CNN Detector | best_model.pth (72.5 MiB)"]
    M2 -->|"ml_classifier.py (Live Overlay)"| App

    D3[("common_reactions.py | 17 Curated Balanced Reactions | 7E / 7M / 3H")] -->|"hybrid_resolver.py & reaction_hybrid.py"| App

    D4[("learning_content.py | 12 Flashcards + 11 Quiz Qs")] -->|"seed_learning_content()"| DB[("SQLite / PostgreSQL Learning Tables")]
    DB --> App

    D5["PubChem PUG-REST API (External Live Lookup)"] -->|"molecule_lookup.py (6s Timeout Fallback)"| App
```

### 6.7 Diagram 6 — Deployment Architecture

```mermaid
flowchart TB
    subgraph LocalDev["Mode 1: Local Development (Verified Active Setup)"]
        DevWeb["python -m http.server 8080 (Static Frontend)"]
        DevAPI["uvicorn app.main:app --port 8000 or 8001 --reload (FastAPI + Local Models + EasyOCR)"]
        DevSQLite[("backend/app.db (SQLite)")]
        DevWeb -.->|"CORS + /health Auto-Discovery"| DevAPI
        DevAPI --> DevSQLite
    end

    subgraph DockerCompose["Mode 2: Docker Compose Stack (docker-compose.yml)"]
        Ngx["web: nginx:1.27-alpine | Port 8080:80 (Static + /api/ Proxy)"]
        ApiC["api: python:3.12-slim | Port 8000:8000 (Uvicorn, CPU Torch, RDKit, EasyOCR)"]
        PgC[("db: postgres:16-alpine | Volume: pg_data")]
        VolU[("Volumes: upload_data + easyocr_cache")]
        Ngx -->|"proxy_pass http://api:8000"| ApiC
        ApiC --> PgC
        ApiC --> VolU
    end

    subgraph RenderCloud["Mode 3: Render Cloud Blueprint (render.yaml - Configured, Not Yet Deployed)"]
        RenderWeb["chemvision-ai Web Service | Single Docker Container (WEB_CONCURRENCY=1, /tmp Storage)"]
        RenderDB[("chemvision-db | Managed PostgreSQL Free Tier")]
        RenderWeb -->|"postgresql+psycopg://"| RenderDB
    end
```

### 6.8 Database Architecture (9 SQLAlchemy 2.0 ORM Tables)
Defined in `backend/app/models.py` using SQLAlchemy 2.0 `Mapped` / `mapped_column`. Default engine is SQLite (`backend/app.db`, `check_same_thread=False`), automatically supporting PostgreSQL via `postgresql+psycopg://` normalization in `config.py`. All connections use `pool_pre_ping=True`.

| Table Name | ORM Class | Primary Key | Foreign Keys & Unique Constraints | Key Columns & Purpose |
|---|---|---|---|---|
| `users` | `User` | `id` | `email` (`UNIQUE`, indexed) | `full_name`, `email`, `password_hash`, `field_of_study`, `institution`, `learning_focus`, `is_active` (`True`), `created_at`, `updated_at` |
| `reactions` | `Reaction` | `id` | `user_id` → `users.id` (indexed) | `reaction_id`, `reaction_name`, `difficulty`, `prediction_source`, `original_filename`, `image_path`, `equation`, `reaction_type`, `summary`, `mechanism`, `reactants` (JSON), `products` (JSON), `conditions` (JSON), `catalyst`, `temperature`, `safety_notes`, `extracted_text`, `ocr_confidence`, `requires_verification`, `visualization_data` (JSON), timestamps |
| `saved_molecules` | `SavedMolecule` | `id` | `user_id` → `users.id` (indexed) | `name`, `smiles` (`String(600)`), `formula`, `molecular_weight`, `source`, `identifiers` (JSON), `visualization_data` (JSON), `created_at` |
| `flashcards` | `Flashcard` | `id` | None (`topic`, `difficulty` indexed) | `topic`, `difficulty`, `front`, `back`, `example`, `is_active` (`True`) |
| `flashcard_reviews` | `FlashcardReview` | `id` | `user_id` → `users.id`, `flashcard_id` → `flashcards.id`, `UNIQUE(user_id, flashcard_id)` | `state` (`learning`/`known`/`needs_revision`), `attempts`, `correct_recalls`, `review_count`, `last_reviewed_at`, `next_review_at` (indexed) |
| `quiz_questions` | `QuizQuestion` | `id` | None (`topic`, `difficulty` indexed) | `topic`, `difficulty`, `prompt`, `explanation`, `is_active` (`True`) |
| `quiz_choices` | `QuizChoice` | `id` | `question_id` → `quiz_questions.id` | `text`, `is_correct` (`False` default; stripped from `QuizQuestionRead`) |
| `quiz_attempts` | `QuizAttempt` | `id` | `user_id` → `users.id` | `topic`, `difficulty`, `total_questions`, `answered_questions`, `score`, `percentage`, `created_at` |
| `quiz_responses` | `QuizResponse` | `id` | `attempt_id` → `quiz_attempts.id`, `question_id` → `quiz_questions.id`, `choice_id` → `quiz_choices.id` (nullable), `UNIQUE(attempt_id, question_id)` | `is_correct` (stores graded per-question response history) |

---

## 7. All Important Project Parameters

### 7.1 AI/ML Model Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| EfficientNet backbone | `efficientnet_b0` (`IMAGENET1K_V1`) | Reaction classifier feature extractor | `ml/model.py`, `ml_classifier.py` | Explicitly configured |
| Classifier head dropout | `0.3` (`inplace=True`) | Regularization before linear head | `ml/model.py:42` | Explicitly configured |
| Classifier linear head | `Linear(1280, 32)` | Maps pooled features to 32 canonical classes | `ml/model.py:43`, `class_map.json` | Explicitly configured |
| Faster R-CNN architecture | `fasterrcnn_mobilenet_v3_large_320_fpn` (`COCO_V1`) | Diagram `structure`/`text` region detector | `ml/sa_rxndiagram.py`, `ml_classifier.py` | Explicitly configured |
| Faster R-CNN `num_classes` | `3` (`0: bg, 1: structure, 2: text`) | Replaces `FastRCNNPredictor(1024, 3)` | `ml/sa_rxndiagram.py:372` | Explicitly configured |
| Faster R-CNN `min_size` / `max_size` | `(640,)` / `1024` | Internal image resize (overridden from `320`/`640`) | `ml/sa_rxndiagram.py:374`, `ml_classifier.py` | Explicitly configured |
| Faster R-CNN `trainable_backbone_layers` | `None` (resolves to `3` of 6) | Number of unfrozen MobileNetV3 FPN stages | TorchVision `fasterrcnn_*` | Library default |
| EasyOCR `detect_network` / `recog_network` | `'craft'` / `'standard'` (`english_g2`) | Text box detection + CRNN recognition | `easyocr 1.7.2` | Library default |
| EasyOCR `quantize` | `True` | Dynamic INT8 quantization for CPU RNN speed | `easyocr 1.7.2` | Library default |

### 7.2 Training Hyperparameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| Classifier epochs (saved run) | `40` (Phase 1: 10 frozen, Phase 2: 30 unfrozen) | Two-phase fine-tuning schedule (`config.yaml` lists `50`, unused) | `ml/train.py`, `training_log.json` | Explicitly configured |
| Classifier batch size | `8` | Mini-batch size on CPU | `ml/train.py`, `training_log.json` | Explicitly configured |
| Classifier LR (saved run vs CLI) | Saved run: `0.001` (P2: `0.0001`); CLI default: `5e-4` | Adam learning rate | `ml/train.py`, `training_log.json` | Explicitly configured |
| Classifier optimizer & `weight_decay` | `Adam`, `weight_decay=1e-4` (`betas=(0.9, 0.999)`, `eps=1e-8`) | Parameter updates + L2 decay | `ml/train.py` | `Adam`/`wd` explicit; `betas`/`eps` default |
| Classifier `label_smoothing` | `0.1` (`CrossEntropyLoss`) | Mitigates overconfident logits on small data | `ml/train.py` | Explicitly configured |
| Classifier scheduler & patience | `CosineAnnealingLR` (`eta_min=0.0`), `patience=12` | LR annealing + early stopping (`seed=42`) | `ml/train.py` | Scheduler explicit; `eta_min` default |
| Classifier augmentation | `Resize(256)`, `RandomCrop(224)`, `HFlip(0.5)`, `VFlip(0.3)`, `Rot(15)`, `ColorJitter(0.25, 0.25)` | Training regularization | `ml/train.py:get_transforms` | Explicitly configured |
| Detector epochs (saved run vs CLI) | Saved run: `5` (resumed E3–E5); CLI default: `15` | CPU training iterations (`patience=4`, `seed=42`) | `ml/sa_rxndiagram.py`, `training_history.json` | Explicitly configured |
| Detector batch size | `1` (strictly enforced) | Variable-size detection images on CPU | `ml/sa_rxndiagram.py` | Explicitly configured |
| Detector optimizer, LR & clipping | `AdamW`, `lr=2e-4`, `weight_decay=1e-4`, `clip_grad_norm_=5.0` | Stable object-detection fine-tuning | `ml/sa_rxndiagram.py` | Explicitly configured (`betas`/`eps` default) |
| Detector scheduler | `CosineAnnealingLR` (resume `eta_min=2e-6`, `T_max=3`) | LR decay across epochs | `ml/sa_rxndiagram.py`, `last_checkpoint.pth` | Explicitly configured |
| Detector train/val subset | `128` train / `32` val (`val_fraction=0.1` stratified) | Subsampled CPU training from 15k archive | `ml/sa_rxndiagram.py`, `training_history.json` | Explicitly configured |

### 7.3 Inference & Reliability-Gate Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| Classifier `top_k` / device | `3` / `"cpu"` | Top-K candidate classes on CPU | `backend/app/services/ml_classifier.py` | Explicitly configured |
| `CONFIDENCE_ACCEPT_THRESHOLD` | `0.70` | Minimum softmax confidence for classifier gate | `backend/app/services/ml_classifier.py` | Explicitly configured |
| `MIN_PRODUCTION_MACRO_F1` | `0.75` | Minimum held-out macro-F1 to allow live ML decisions | `backend/app/services/ml_classifier.py` | Explicitly configured |
| `CLASSIFIER_HELD_OUT_MACRO_F1` | `0.0085` (loaded from `complete_test_evaluation.json`) | Verified held-out classifier performance | `backend/app/services/ml_classifier.py` | Explicitly configured |
| Detector `score_threshold` | `0.5` | Confidence threshold for `structure`/`text` boxes | `ml_classifier.py`, `hybrid_resolver.py:524` | Explicitly configured |
| Detector max returned detections | `25` (`detections[:25]`) | Caps JSON overlay payload size | `backend/app/services/ml_classifier.py` | Explicitly configured |
| Detector RPN / RoI NMS thresholds | RPN `0.7`, RoI `0.5`, `detections_per_img=100` | Duplicate box suppression inside TorchVision | TorchVision Faster R-CNN | Library default |
| Fuzzy equation recovery thresholds | `SequenceMatcher ratio >= 0.80`, runner-up margin `>= 0.06` | Prevents ambiguous OCR fuzzy matches | `backend/app/services/hybrid_resolver.py:131-134` | Explicitly configured |
| KB match score thresholds | Exact formula `+1000`, name `+500/+200`, alias `+100/+80`; min `>= 80` (`>= 200` if unparsed `->`) | Ranks curated candidates safely | `backend/app/services/hybrid_resolver.py:165-210` | Explicitly configured |

### 7.4 Image-Processing & Validation Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| `MAX_UPLOAD_MB` | `8` MB (`1 MB` streaming chunks) | Prevents oversized upload DoS (`413`) | `config.py`, `image_validator.py:58-82` | Explicitly configured |
| Minimum image dimensions | `width >= 8` and `height >= 8` px | Rejects degenerate micro-images | `backend/vision/image_validator.py:49` | Explicitly configured |
| Allowed image formats | `PNG`, `JPEG`, `WEBP` (MIME + `.png/.jpg/.jpeg/.webp` fallback) | Byte-verified via `PIL.Image.verify()` | `backend/vision/image_validator.py:11-44` | Explicitly configured |
| Max dimension downscale cap | `1400` px (`cv2.INTER_AREA`) | Prevents slow CPU OCR on huge photos | `backend/vision/image_preprocessing.py:25-33` | Explicitly configured |
| Small-image upscale trigger | `max(h, w) < 700` → `2×` (`cv2.INTER_CUBIC`) | Sharpens tiny chemical subscripts | `backend/vision/image_preprocessing.py:40-43` | Explicitly configured |
| Bilateral filter (`denoised`) | `d=5`, `sigmaColor=50`, `sigmaSpace=50` | Edge-preserving noise suppression | `backend/vision/image_preprocessing.py:47` | Explicitly configured |
| CLAHE parameters | `clipLimit=2.0`, `tileGridSize=(8, 8)` | Local contrast enhancement | `backend/vision/image_preprocessing.py:48-49` | Explicitly configured |
| Dark-background inverted Otsu trigger | `float(gray.mean()) < 140.0` | Runs `bitwise_not(otsu)` only on dark images | `backend/vision/image_preprocessing.py:53-55` | Explicitly configured |

### 7.5 OCR, Condition-Parsing & Cheminformatics Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| EasyOCR languages & GPU | `["en"]`, `gpu=False`, `verbose=False` | CPU-safe English OCR reader | `backend/vision/easyocr_engine.py` | Explicitly configured |
| `EASYOCR_DOWNLOAD_ENABLED` | `"true"` (env override `"false"` for offline/tests) | Controls automatic model weight download | `backend/vision/easyocr_engine.py:42` | Explicitly configured |
| EasyOCR `readtext` thresholds | `text_threshold=0.7`, `low_text=0.4`, `link_threshold=0.4`, `canvas_size=2560`, `decoder='greedy'` | CRAFT/CTC inference behavior | `easyocr 1.7.2` | Library default |
| Multi-variant early-stop threshold | `exact_match and ((parsed and conf >= 0.35) or conf >= 0.50)` | Halts extra OpenCV passes once matched | `backend/vision/reaction_text_extractor.py:243` | Explicitly configured |
| OCR verification threshold | `0.55` (`requires_verification` / `needs_user_review`) | Flags low-confidence OCR for user edit | `reaction_text_extractor.py:239`, `hybrid_resolver.py:570` | Explicitly configured |
| Condition regex groups | `10` catalyst, `6` solvent, `8` reagent, temp, pressure, `3` note regexes | Extracts reaction metadata from OCR text | `backend/vision/condition_parser.py` | Explicitly configured |
| RDKit `ETKDGv3` seed & fallback | `randomSeed = 0xC0FFEE` (`12648430`); fallback `useRandomCoords = True` | Deterministic 3D conformer embedding | `backend/chemistry/molecular_3d.py` | Explicitly configured |
| RDKit force-field optimization | `MMFF94` → `UFF` fallback, `maxIters = 250` | Energy-minimized 3D bond geometry | `backend/chemistry/molecular_3d.py` | Explicitly configured |
| Ionic fragment separation spacing | `2.6` Å along X-axis | Separates disconnected ionic species (`NaCl`, `NaOH`) | `backend/chemistry/molecular_3d.py` | Explicitly configured |
| RDKit 2D SVG rendering | `240×160` px, `bondLineWidth=2.0`, `padding=0.14`, `addStereoAnnotation=True` | Crisp 2D skeletal reaction flow diagrams | `backend/chemistry/molecular_3d.py` | Explicitly configured |
| PubChem PUG-REST timeout & cap | `timeout = 6.0` s, max `10` hits (`rows[:10]`) | Prevents Studio search stalls | `backend/app/services/molecule_lookup.py` | Explicitly configured |

### 7.6 API, Authentication & Security Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| JWT algorithm & lifetime | `HS256`, `ACCESS_TOKEN_EXPIRE_MINUTES = 1440` (24 h) | Stateless Bearer auth tokens | `backend/app/core/config.py`, `security.py` | Explicitly configured |
| Password hashing | `passlib` `bcrypt` (`12` rounds default, `bcrypt==4.0.1`) | Salted password hashing | `backend/app/core/security.py` | Scheme explicit; `12` rounds default |
| Password & name length constraints | Password `8..128`, `full_name` `2..160` (non-whitespace) | Signup input validation (`422`) | `backend/app/schemas.py` | Explicitly configured |
| Frontend `/health` probe timeout | `2000` ms across candidate ports (`8000`, `8001`) | Local API auto-discovery | `js/api.js:25, 43-58` | Explicitly configured |
| Frontend default vs upload timeout | `45000` ms (general) / `150000` ms (OCR uploads) | Prevents cold-start OCR browser aborts | `js/api.js:125, 306, 314, 360` | Explicitly configured |
| Security HTTP headers | `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin` | Clickjacking & MIME-sniffing mitigation | `backend/app/main.py`, `nginx.conf` | Explicitly configured |
| Flashcard spaced-repetition intervals | `known`: +7d (correct) / +2d; `learning`: +2d / +1d; `needs_revision`: +12h | Schedules `next_review_at` | `backend/app/routes/flashcards.py` | Explicitly configured |
| Quiz fetch limit | Default `10` (min `1`, max `30`) | Limits questions per quiz attempt | `backend/app/routes/quizzes.py` | Explicitly configured |

### 7.7 3D Visualization & Rendering Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| Renderer tone mapping & exposure | `ACESFilmicToneMapping`, exposure `0.98`, `sRGBEncoding`, pixelRatio `<= 2`, `antialias: true` | Filmic PBR shading & crisp edges | `js/three-studio.js:10-19`, `visualizer-page.js:560-566` | Explicitly configured |
| Visualizer background & fog | `#050811`, `FogExp2(0x050811, 0.024)` | Deep dark scientific stage + horizon depth | `js/visualizer-page.js:569-571` | Explicitly configured |
| Visualizer 5-light studio rig | Hemisphere `0.50` + Key `1.22` + Fill `0.44` + Cool Rim `0.54` + Back Rim `0.38` + 512×256 PMREM (4 softboxes) | Glossy highlights & specular depth | `js/visualizer-page.js:574-644` | Explicitly configured |
| Perspective glowing grid floor | `60×60` grid (`halfSpan=30`, `step=1.25`, `48` divisions, `20` segs/line), opacity `0.44`, radial fade power `1.6`, base `140×140`, glow pool `24×24`, parallax `cy * 0.42` | Scientific 3D dark floor reference plane | `js/visualizer-page.js:753-834, 2865` | Explicitly configured |
| Atom & bond geometry | `SphereGeometry(1, 64, 48)`, `CylinderGeometry(1, 1, 1, 28, 1, true)` | Smooth glossy spheres & cylinders | `js/visualizer-page.js:1356, 1513` | Explicitly configured |
| Atom PBR material (`visualizer`) | `clearcoat: 1.0`, `clearcoatRoughness: 0.045`, `roughness: 0.17–0.20`, `metalness: 0.04–0.18`, `reflectivity: 0.96`, `envMapIntensity: 0.64–1.32` | Glossy 3D sphere appearance | `js/visualizer-page.js:727-751` | Explicitly configured |
| Bond radii & multi-bond spacing | Single `r=0.072`; Double `r=0.048` (`±0.0875`); Triple `r=0.038` (`-0.145, 0, +0.145`); ionic dash `0.18/0.14` | Clear single/double/triple/ionic bonds | `js/visualizer-page.js:876-886, 1630` | Explicitly configured |
| Soft aura & reactive halos | `256×256` sprites: aura opacity `0.23–0.28` (`scale 2.85–3.4×`); broken `#ff3b30` (`0.48`), formed `#10e89e` (`0.46`), changed `#f5a623` (`0.30`) | Glow depth + reactive bond highlighting | `js/visualizer-page.js:665-677, 2417-2445` | Explicitly configured |
| In-sphere atom labels & captions | Atom pill `256×176` (`curR + 0.085` toward camera, `renderOrder 12`); Molecule pill `512×128` (`minY - 0.52`, `renderOrder 11`) | Readable symbols + preserved captions | `js/visualizer-page.js:684-725, 1911`, `three-studio.js:168-243` | Explicitly configured |
| Camera & orbit damping | `FOV=35°`, `fitDistance >= 7.6`, `minZoom >= 4.0`, `maxZoom >= 46`, damping `0.08` rot / `0.10` pan / `0.12` zoom | Smooth auto-framed orbital navigation | `js/visualizer-page.js:556, 1815-1842, 2857-2864` | Explicitly configured |

### 7.8 Molecular Transformation Animation Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| `FULL_DURATION_SEC` | `15.0` s at `1×` speed | Full transformation cycle duration | `js/visualizer-page.js:2808` | Explicitly configured |
| Frame `dt` clamp | `min(0.12, max(0.001, dt))` s | Smooth stepping under software WebGL | `js/visualizer-page.js:2816` | Explicitly configured |
| Speed presets (`speedOpts`) | `[1, 1.5, 2, 0.5]` | Cycles playback & speech rate | `visualizer.html:715` | Explicitly configured |
| 5 Phase intervals (`PHASE_BOUNDS`) | `[0.00, 0.18)`, `[0.18, 0.42)`, `[0.42, 0.68)`, `[0.68, 0.88)`, `[0.88, 1.00]` | Reactants → Breaking → Rearrangement → Formation → Products | `js/visualizer-page.js:1935-1941` | Explicitly configured |
| Motion easing intervals | `uBreak`: `smoothstep(0.18, 0.42)`, `uMove`: quintic `smootherstep(0.40, 0.70)`, `uSettle`: `smoothstep(0.68, 0.88)` | Continuous physical-feeling motion | `js/visualizer-page.js:2362-2394` | Explicitly configured |
| Hungarian + BFS + 2-opt weights | Preserved bond `+1.15` (heavy) / `+1.0` (H) / `+0.25` (order); BFS seeds top `3` heavy atoms (when `2..24` heavy); 2-opt max `40` passes | 1-to-1 element-conserving atom matching | `js/visualizer-page.js:1082-1295` | Explicitly configured |
| Parabolic arc & recoil offsets | Single-atom recoil `0.42`/`0.36`, fragment `0.28`/`0.24`; arc `ampY: 0.38..1.18`, `ampZ: 0.24..0.85` | Non-colliding 3D atom/fragment paths | `js/visualizer-page.js:1663-1801` | Explicitly configured |
| Broken / formed bond scaling | Broken radius `1.0 → 0.22`; Formed length `0.10 → 1.0`, radius `0.25 → 1.0` | Visual cleavage & bond growth | `js/visualizer-page.js:2446-2527` | Explicitly configured |

### 7.9 Audio / Web Speech API (TTS) Narration Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| `utterance.lang` | `"en-US"` | English chemistry narration | `js/visualizer-page.js:2172` | Explicitly configured |
| `utterance.rate` | `clamp(0.75, 1.85, speed * 1.04)` (`0.75` / `1.04` / `1.56` / `1.85`) | Syncs speech speed with playback speed | `js/visualizer-page.js:2175` | Explicitly configured |
| `utterance.pitch` / `volume` | `1.0` / `1.0` | Natural clear teaching voice | `js/visualizer-page.js:2176-2177` | Explicitly configured |
| Post-cancel speak delay | `25` ms (`setTimeout` guarded by monotonic `genId`) | Prevents browser overlap/race after `cancel()` | `js/visualizer-page.js:2154-2166` | Explicitly configured |
| Narration phase-hold ceiling | `6500` ms max hold at `PHASE_BOUNDS[p][1] - 0.003` | Keeps animation locked to spoken phase without stalling | `js/visualizer-page.js:2223-2228, 2826-2829` | Explicitly configured |
| Voice selection priority | Local `Aria/Jenny/Guy/Natural/Samantha/Zira/David` → local `en-US` → Google US English → any `en-US/en-GB` | Selects most natural available OS voice | `js/visualizer-page.js:2115-2133` | Explicitly configured |

### 7.10 Server, Database & Deployment Parameters

| Parameter | Actual Value | Purpose | File Location | Explicit vs Default |
|---|---|---|---|---|
| Uvicorn bind & workers | Dev: `127.0.0.1:8000` (or `8001`); Docker: `0.0.0.0:${PORT:-8000} --workers ${WEB_CONCURRENCY:-1}` | ASGI runtime (1 worker for 512 MB Render free tier) | `README.md`, `Dockerfile`, `render.yaml` | Explicitly configured |
| SQLAlchemy `pool_pre_ping` | `True` (`check_same_thread=False` for SQLite) | Auto-recovers stale DB connections | `backend/app/database.py` | Explicitly configured |
| Docker healthcheck | Interval `30s`, timeout `5s`, start-period `20s`, retries `3` (`GET /health`) | Container liveness probe | `Dockerfile:38-40` | Explicitly configured |
| Nginx proxy & upload settings | Port `80` (host `8080`), `client_max_body_size 10M`, `proxy_read_timeout 60s` | Static serving + `/api/` reverse proxy | `nginx.conf`, `docker-compose.yml` | Explicitly configured |
| Studio / Flashcard debounce | Studio search: `450` ms; Flashcard search: `350` ms | Reduces redundant API queries while typing | `js/studio-page.js`, `js/flashcards-page.js` | Explicitly configured |

---

## 8. Source Code and Module Explanation

### 8.1 Main Entry Points
1. **Backend Entry Point — `backend/app/main.py`:** Instantiates `app = FastAPI(title="ChemVision AI API", version="0.1.0")`, runs `Base.metadata.create_all()`, `ensure_schema_columns()`, and `seed_learning_content()`, registers CORS & security-headers middleware, mounts `/js` static files, includes all 7 API routers, and serves allowlisted root frontend files (`/` → `/home.html`). Started via `uvicorn app.main:app`.
2. **Frontend Entry Points — `home.html` (public landing) → `signup.html` (auth) → `dashboard.html` (workspace hub) → `visualizer.html` (3D reaction player).**
3. **ML Training Entry Points — `ml/train.py` (EfficientNet-B0 classifier) and `ml/sa_rxndiagram.py` (Faster R-CNN diagram detector).**

### 8.2 Backend Modules (`backend/`)

| File Path | Purpose | Key Classes / Functions | Inputs → Outputs | Connections |
|---|---|---|---|---|
| `backend/app/core/config.py` | Typed env config + production security guards | `Settings`, `get_settings` | `.env` / OS env → `Settings` (`postgres://` normalized) | Used by `main.py`, `database.py`, `security.py`, routes |
| `backend/app/core/security.py` | Password hashing & JWT authentication | `hash_password`, `verify_password`, `create_access_token`, `get_current_user` | Plain password / Bearer JWT → bcrypt hash / `User` ORM | Injected via `Depends(get_current_user)` in protected routes |
| `backend/app/database.py` | SQLAlchemy engine, sessions & column guard | `Base`, `engine`, `SessionLocal`, `get_db`, `ensure_schema_columns` | `DATABASE_URL` → DB sessions | Imported by `main.py`, `models.py`, all routes |
| `backend/app/models.py` | 9 SQLAlchemy 2.0 ORM tables | `User`, `Reaction`, `SavedMolecule`, `Flashcard`, `FlashcardReview`, `QuizQuestion`, `QuizChoice`, `QuizAttempt`, `QuizResponse` | Python attrs ↔ SQL rows | Used by all routes & `learning_content.py` |
| `backend/app/schemas.py` | 26 Pydantic v2 request/response DTOs | `UserCreate`, `TokenResponse`, `ReactionRead`, `HybridReactionResponse`, `MoleculeRead`, `QuizSubmitRequest`, `ProfileProgress`, etc. | HTTP JSON ↔ validated typed models | Used by all 7 routers |
| `backend/app/routes/auth.py` | User registration & login | `signup`, `login` | `UserCreate` / `UserLogin` → `TokenResponse` | `security.py`, `models.User` |
| `backend/app/routes/profile.py` | Profile CRUD + analytics & UTC streak | `get_profile`, `update_profile`, `get_progress`, `_compute_streak_days` | Auth `User` → `UserProfile` / `ProfileProgress` | Queries 4 user tables |
| `backend/app/routes/reactions.py` | Image upload, OCR re-analysis, owned history & image streaming | `list_reactions`, `upload_reaction`, `reanalyze_reaction`, `get_reaction`, `get_reaction_image`, `delete_reaction` | `UploadFile` / `equation` → `ReactionRead` / `FileResponse` | `reaction_processor.py`, `hybrid_resolver.py` |
| `backend/app/routes/reaction_hybrid.py` | Hybrid examples, text/SMILES analyze, validate, visualize, vision OCR, samples, model status | `list_reaction_examples`, `analyze_reaction`, `validate_reaction_endpoint`, `vision_upload_and_ocr`, `vision_recognize_reaction`, `get_vision_sample_image`, `models_status` | JSON / `UploadFile` → `HybridReactionResponse` / PNG | `hybrid_resolver.py`, `common_reactions.py`, `ml_classifier.py`, `reaction_validator.py` |
| `backend/app/routes/studio.py` | Molecular Studio SMILES validation, search & saving | `validate_molecule`, `search_molecules`, `save_molecule`, `list_saved_molecules` | SMILES / name → `MoleculeRead` / `ChemicalSearchResult` | `molecule_lookup.py`, `models.SavedMolecule` |
| `backend/app/routes/flashcards.py` | Spaced-repetition flashcard listing & review | `list_flashcards`, `review_flashcard` | Filters / review state → `FlashcardRead` / `FlashcardProgress` | `models.Flashcard`, `FlashcardReview` |
| `backend/app/routes/quizzes.py` | Quiz question delivery, server grading & history | `list_questions`, `submit_quiz`, `list_attempts` | Answers → graded `QuizAttemptRead` | `models.QuizQuestion`, `QuizChoice`, `QuizAttempt`, `QuizResponse` |
| `backend/app/services/hybrid_resolver.py` | Core 10-step hybrid reaction resolver | `resolve_reaction_from_image`, `resolve_reaction_from_input`, `match_common_reaction`, `_recover_curated_equation`, `_match_arrowless_formula_set`, `_match_diagram_keywords` | Image / equation / SMILES / ID → complete payload dict | Orchestrates `vision/`, `ml_classifier.py`, `common_reactions.py`, `chemistry/`, `explanation_service.py` |
| `backend/app/services/common_reactions.py` | Curated 17-reaction knowledge base | `COMMON_REACTIONS`, `CURATED_REACTIONS_BY_ID` | Static validated chemistry data | Read by `hybrid_resolver.py`, `reaction_hybrid.py` |
| `backend/app/services/ml_classifier.py` | PyTorch model loader, reliability gate & Faster R-CNN detector | `classify_image`, `validate_model_prediction`, `detect_diagram_regions`, `get_models_status` | Image path → gated predictions + `structure`/`text` boxes | Loads `backend/models/*`, called by `hybrid_resolver.py` |
| `backend/app/services/molecule_service.py` | Bridges RDKit 3D/2D/bond data to API payloads | `molecule_from_smiles`, `build_visualization_data`, `molecule_payload_from_smiles` | Reaction/SMILES → `visualization_data` dict | Wraps `backend/chemistry/*` |
| `backend/app/services/molecule_lookup.py` | Local RDKit + PubChem compound search | `validate_smiles`, `search_pubchem`, `search_compounds` | Query string → validated molecule hits | Called by `routes/studio.py` |
| `backend/app/services/explanation_service.py` | Generates 8-part Beginner & Detailed explanations | `build_educational_explanations` | Reaction dict → `{beginner, detailed}` | Called by `hybrid_resolver.py` |
| `backend/app/services/reaction_processor.py` | Compatibility wrapper & DB field projection | `save_upload`, `process_reaction_image`, `_reaction_db_fields` | Image path → 17 ORM column values | Called by `routes/reactions.py` |
| `backend/app/services/learning_content.py` | Idempotent flashcard (12) & quiz (11) seeder | `FLASHCARDS`, `QUIZ_QUESTIONS`, `seed_learning_content` | SQLAlchemy session → populated tables | Called at startup by `main.py` |
| `backend/chemistry/smiles_validator.py` | SMILES sanitization & ionic/mixture detection | `validate_smiles_string` | SMILES → canonical/isomeric SMILES + fragment flags | Used by `reaction_validator.py`, `molecule_service.py` |
| `backend/chemistry/molecule_parser.py` | RDKit `MolFromSmiles` wrapper | `parse_smiles`, `parse_species_list` | SMILES list → RDKit `Mol` objects | Used by `chemistry/*` |
| `backend/chemistry/molecular_properties.py` | Molecular descriptors & 2D coordinates | `calculate_molecular_properties` | SMILES → formula, MW, exact mass, rings, HBD/HBA, rot bonds | Used by `molecule_service.py`, `reaction_validator.py` |
| `backend/chemistry/molecular_3d.py` | `ETKDGv3` 3D conformers, ionic spacing & 2D SVG | `generate_3d_conformer`, `_separate_ionic_fragments`, `smiles_to_2d_svg`, `molecule_to_3d_record` | SMILES → 3D atoms/bonds/ionic lines + `svg_2d` | Used by `molecule_service.py` |
| `backend/chemistry/reaction_validator.py` | 4-level reaction validation engine | `validate_reaction_balance`, `_side_totals` | Reactant/product SMILES + coeffs → 4-tier validation report | Used by `hybrid_resolver.py`, `reaction_hybrid.py` |
| `backend/chemistry/bond_analyzer.py` | Bond-signature multiset diff & mechanism templates | `analyze_reaction_bonds`, `_bond_signature`, `_match_template` | Reaction SMILES + curated overrides → broken/formed/changed bonds + 4 steps | Used by `molecule_service.py` |
| `backend/vision/image_validator.py` | Upload MIME/size/Pillow byte validation | `validate_image_file`, `validate_and_save_upload` | `UploadFile` → verified UUID file path + meta | Used by `reactions.py`, `reaction_hybrid.py` |
| `backend/vision/image_preprocessing.py` | Adaptive 3–5 variant OpenCV pipeline | `preprocess_image_variants` | Image path → labeled OpenCV arrays | Used by `reaction_text_extractor.py` |
| `backend/vision/easyocr_engine.py` | Singleton EasyOCR reader & inference | `get_ocr_reader`, `run_easyocr`, `is_ocr_available` | Image array/path → `{text, confidence, segments}` | Used by `reaction_text_extractor.py` |
| `backend/vision/reaction_text_extractor.py` | Chemical OCR normalization, parsing & early-stop loop | `_fix_formula_token`, `normalize_ocr_text`, `parse_equation`, `extract_reaction_from_image` | Image path + matcher → parsed equation + conditions | Used by `hybrid_resolver.py`, `reaction_hybrid.py` |
| `backend/vision/condition_parser.py` | Regex extraction of catalysts/solvents/reagents/T/P | `parse_reaction_conditions` | Text string → structured conditions dict | Used by `reaction_text_extractor.py`, `hybrid_resolver.py` |

### 8.3 Frontend, ML, Research, Scripts & Tests Modules

| File Path | Purpose | Key Exports / Functions |
|---|---|---|
| `js/api.js` | Central REST client with `/health` port auto-discovery (`8000`/`8001`), Bearer JWT, `150s` upload timeout, 28 endpoint wrappers | `window.ChemVisionAPI` (`ensureApiBase`, `request`, `uploadReaction`, `analyzeReaction`, `visionSampleBlob`, etc.) |
| `js/theme.js` | Persistent Light/Dark theme switcher + responsive mobile sidebar drawer injection | `window.ChemVisionTheme` (`apply`, `get`) |
| `js/three-studio.js` | Shared Three.js r128 PBR renderer, procedural PMREM environment, 4-light rig, materials, crisp label sprites, PNG export | `window.ChemVisionThreeStudio` |
| `js/visualizer-page.js` | Complete 3D reaction visualizer: dark grid floor, PBR atoms/halos, in-sphere labels, Hungarian+BFS+2-opt atom matching, rigid quaternion slerp transformation, 5-phase Web Speech narrator, raycast inspector, 2D SVG flow, Faster R-CNN CV overlay, OCR re-analysis | `loadReaction`, `renderMoleculeScene`, `matchReactionAtoms`, `buildPerspectiveGridFloor`, `applyReactionProgress`, `buildReactionNarrationScripts`, `createNarrationController`, `renderCvOverlay` |
| `js/dashboard-page.js` | Authenticated hub: image upload (`isUploading` guard), 3 sample buttons, text/SMILES analyze, ML metrics display, Easy/Medium/Hard demo grid, recent history | `loadDashboard`, `upload`, `renderDemoExamples`, `renderModelMetrics` |
| `js/studio-page.js` | Molecular Studio controller: 450 ms search, RDKit validation, 2D SVG + 8 descriptors, Three.js PBR viewer, save/load collection | `search`, `selectCompound`, `renderMolecule`, `saveCurrent` |
| `js/auth-page.js` | Sign-in and Sign-up form validation & session creation | Capture-phase submit handlers on `#formIn`, `#formUp` |
| `js/flashcards-page.js` | Topic filter chips, 350 ms search, Revision Mode, 3D flip card, keyboard shortcuts (`1`/`2`/`3`/`Space`/arrows) | `loadFlashcards`, `reviewCurrent`, `renderCard` |
| `js/quiz-page.js` | Timed (`MM:SS`) multiple-choice quiz flow, server submission, score review & history | `startQuiz`, `submitQuiz`, `renderResults` |
| `js/profile-page.js` | Profile view/edit modal, learning stats, UTC streak, clickable recent activity | `loadProfile`, `saveProfile` |
| `js/molecule-viewer.js` | Legacy Phong-material Three.js multi-molecule viewer (**unused** by active HTML pages) | `window.ChemVisionMoleculeViewer` |
| `ml/model.py`, `dataset.py`, `train.py`, `evaluate.py`, `predict.py`, `audit_dataset.py` | EfficientNet-B0 definition, strict COCO loader (`CANONICAL_MAP`), 2-phase training, complete 54-image evaluation, standalone CLI inference, dataset leakage/integrity auditor | `build_model`, `ReactionDataset`, `train`, `evaluate_complete_manifest`, `audit_split` |
| `ml/sa_rxndiagram.py` | Faster R-CNN MobileNetV3-Large-320 FPN training, stratified split, evaluation, and inference on `SA-RxnDiagram-15k` | `_make_model`, `train`, `load_detector`, `predict_diagram`, `_detection_metrics`, `audit_split` |
| `research/plot_saved_evaluation.py` | Offline Matplotlib script generating confusion matrix, per-class recall, and test metric figures (`research/figures/*`) | Reads `docs/complete_test_evaluation.json` |
| `scripts/backup_db.ps1` | Standalone Windows PowerShell local SQLite + uploads backup script | Copies `backend/app.db` & `backend/uploads/` to `.\backups\chemvision-*` |
| `backend/tests/*` | 3 Python `unittest` suites (19 tests) + 1 Node.js Playwright WebGL E2E suite (10 workflows) | `test_smoke.py`, `test_hybrid_system.py`, `test_workflows_and_security.py`, `e2e_browser.mjs` |
| `explore/dashboard.html` & `app.css` | Early static UI mockup and legacy CSS (**unused** in active app) | Standalone prototype assets |

### 8.4 Complete Backend REST API Summary (36 HTTP Routes + `/js` Static Mount)
- **Root, Health & Allowlisted Frontend (3):** `GET /health`, `GET /`, `GET /{filename}` *(10 allowlisted static files + `/js` mount)*.
- **Auth (2):** `POST /api/auth/signup`, `POST /api/auth/login`.
- **Profile (3, JWT):** `GET /api/profile`, `PUT /api/profile`, `GET /api/profile/progress`.
- **Reactions History & Upload (6, JWT + Owner Scoped):** `GET /api/reactions`, `POST /api/reactions/upload`, `GET /api/reactions/{id}`, `GET /api/reactions/{id}/image`, `POST /api/reactions/{id}/reanalyze`, `DELETE /api/reactions/{id}`.
- **Hybrid Reaction & Vision (13):** `GET /api/reaction/examples`, `POST /api/reaction/examples`, `GET /api/reaction/examples/{reaction_id}`, `POST /api/reaction/analyze` (JWT), `POST /api/reaction/predict` (JWT), `POST /api/reaction/validate`, `POST /api/reaction/visualize`, `POST /api/vision/upload` (JWT), `POST /api/vision/recognize` (JWT), `GET /api/vision/samples`, `GET /api/vision/samples/{sample_id}`, `GET /api/models/status`, `GET /api/health`.
- **Molecular Studio (4, JWT):** `POST /api/studio/validate`, `GET /api/studio/search`, `POST /api/studio/molecules`, `GET /api/studio/molecules`.
- **Flashcards (2, JWT):** `GET /api/flashcards`, `POST /api/flashcards/{id}/review`.
- **Quizzes (3, JWT):** `GET /api/quizzes/questions`, `POST /api/quizzes/submit`, `GET /api/quizzes/attempts`.

---

## 9. Implementation Methodology

### 9.1 Hybrid Vision + Deterministic Chemistry Design Pattern
Rather than trusting an under-trained end-to-end neural classifier, ChemVision AI uses a **defense-in-depth hybrid pipeline**:
1. **Input Hardening:** Every uploaded image is size-capped (`8 MB`), MIME/extension-checked, stored under a randomized UUID filename outside any public static mount, and byte-verified with `PIL.Image.verify()`.
2. **Adaptive OCR + Domain Normalization:** OpenCV generates 3–5 targeted image variants (`original`, `upscaled_2x` for small inputs, `clahe`, `inverted_otsu` for dark backgrounds, `otsu`). EasyOCR extracts text segments, `_fix_formula_token` corrects systematic chemistry lookalikes (`HCI` → `HCl`, `HzO`/`H2o` → `H2O`, `C6HS` → `C6H5`, `CZH` → `C2H`, `CHB` → `CH3`, `2C0` → `2CO`), `_parse_side` strips top/bottom titles while retaining digitless ions (`Br-`, `OH-`, `HCl`, `NaCl`), and `parse_reaction_conditions` extracts catalysts/solvents/T/P. Early stopping terminates remaining OpenCV variants immediately once a match is confirmed.
3. **Reliability-Gated Auxiliary ML:** EfficientNet-B0 (`classify_image`) and Faster R-CNN (`detect_diagram_regions`) run strictly as auxiliary signals. `validate_model_prediction()` enforces `macro_f1 >= 0.75` and `confidence >= 0.70` using the saved held-out evaluation (`0.0085`), guaranteeing the experimental classifier can never fabricate chemical products while preserving Faster R-CNN `structure`/`text` bounding boxes for visual inspection.
4. **Authoritative Knowledge + RDKit Validation:** Curated matching proceeds through ordered arrowless formula sets → exact stoichiometric formula/alias scoring → fuzzy `SequenceMatcher` (`>= 0.80` with `>= 0.06` margin) → multi-keyword textbook diagram signatures. Custom reaction SMILES undergo 4-level RDKit validation (`molecular_validity`, `stoichiometric_balance`, `reaction_plausibility`, `mechanism_validation`), explicitly handling ionic species.
5. **Deterministic 3D/2D Generation:** RDKit builds explicit-H `ETKDGv3` conformers (`seed=0xC0FFEE`), relaxes energies with `MMFF94`/`UFF` (`maxIters=250`), separates disconnected ions by `2.6 Å`, centers at the origin, renders `240×160` 2D SVGs, and computes bond-change multisets.

### 9.2 Continuous 3D Molecular Transformation & Synchronized Audio Methodology
1. **1-to-1 Element-Conserving Atom Mapping (`matchReactionAtoms`):** Stoichiometrically expands reactant and product molecules, solves exact $O(n^3)$ Hungarian assignments seeded from multi-seed BFS graph growth on the top 3 highest-degree heavy atoms, refines via up to 40 passes of 2-opt pairwise same-element swaps, and assigns hydrogens to matched heavy parent atoms.
2. **Rigid-Fragment Quaternion Slerp & Non-Colliding Arcs:** Extracts connected components of preserved bonds (`preservedAdj`), computes optimal 3D orthonormal frames (`fitComponentRotation`) to extract relative quaternions (`qRel`), and smoothly interpolates intact functional groups via `Quaternion.slerp` along separated parabolic flight arcs (`assignGroupArcs`) during `[0.40, 0.70]`, while breaking bonds stretch/thin/fade with red halos (`[0.18, 0.42]`) and new bonds grow with green halos (`[0.68, 0.88]`).
3. **Synchronized 5-Phase Narration:** Dynamically builds reaction-specific teacher-style sentences for all 5 phases (`Reactants`, `Bond Breaking`, `Atom Rearrangement`, `Bond Formation`, `Final Products`), synchronizes `SpeechSynthesisUtterance` rate with playback speed, holds phase boundaries up to `6500 ms` until narration finishes, and binds Play, Pause, Replay, Scrub, Step, and Mute (`#btnVoice`) with monotonic generation guards (`genId`) to prevent overlapping audio.

---

## 10. Results and Performance Analysis

All figures below come directly from saved JSON evaluation logs and verified live test executions—no results are estimated or fabricated.

### 10.1 EfficientNet-B0 Classifier Evaluation (`docs/complete_test_evaluation.json` & `training_log.json`)
- **Training Trajectory (40 Epochs, CPU):** `train_loss` decreased from `3.4673` (E1) to `1.7686` (E36; `1.8832` at E40); `train_acc` peaked at **`72.55%`** (E36) and finished at **`62.09%`** (E40); `val_acc` remained **`0.0%`** across all 40 epochs due to label mismatch (4/7 valid classes unseen in train) and low sample count (14 valid images).
- **Complete Held-Out Test Manifest (54 / 54 images, 0 excluded, 47 canonical classes):**

| Metric | Complete Test (54 Images) | Legacy Overlap Subset (21 Images, `eval_report.json`) |
|---|---:|---:|
| **Top-1 Accuracy** | **`1.85%`** (`1 / 54`) | `4.76%` (`1 / 21`) |
| **Top-3 Accuracy** | **`7.41%`** (`4 / 54`) | `19.05%` (`4 / 21`) |
| **Macro-F1** | **`0.0085`** | Not reported |
| **Balanced Accuracy (Macro Recall)** | **`2.13%`** (`0.0213`) | Not reported |
| **Macro Precision** | **`0.53%`** (`0.0053`) | Not reported |
| **Train Class-Map Coverage of Test** | **`34.04%`** (`16 / 47` classes; 31 unseen) | `100%` (filtered subset) |
| **Predictions ≥ 0.50 / 0.70 / 0.90 Confidence** | **`0 / 54` (`0.0%`)** | Not reported |

- **Error Analysis:** Only 1 test image (`Cannizzaro Reaction`, `P=0.25, R=1.0, F1=0.40`) was classified correctly; all other 46 classes scored `0.0`. Predictions collapsed onto only 8 of the 32 classes (max confidence observed among top-20 errors: `0.3111`). This empirical finding directly justified gating EfficientNet-B0 strictly off live chemical predictions.

### 10.2 Faster R-CNN Diagram Detector Evaluation (`backend/models/sa_rxndiagram_detector/test_metrics.json`)
- **Training Trajectory (5 CPU Epochs, 128 Train / 32 Val):**
  - Epoch 1: `loss=0.8836`, `val_micro_F1=0.6031` (`218.5 s`)
  - Epoch 2: `loss=0.6671`, `val_micro_F1=0.6350` (`185.7 s`)
  - Epoch 3: `loss=0.5968`, `val_micro_F1=0.6730` (`401.6 s`)
  - Epoch 4: `loss=0.5728`, `val_micro_F1=0.6786` (`209.9 s`)
  - Epoch 5: `loss=0.5197`, **`val_micro_F1=0.7072`** (`P=0.6821, R=0.7342`, `173.2 s`)
- **Validation Score-Threshold Sweep:** `0.20 → 0.6865`, `0.35 → 0.6898`, **`0.50 → 0.7072`** (selected).
- **Complete Held-Out Test Set (400 Upstream PNGs, 8,156 GT Boxes, IoU ≥ 0.5, Score ≥ 0.5):**

| Category | True Positives | False Positives | False Negatives | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|---:|---:|
| **`structure`** | 2,835 | 734 | 1,431 | **`79.43%`** | **`66.46%`** | **`72.37%`** |
| **`text`** | 1,174 | 556 | 2,716 | **`67.86%`** | **`30.18%`** | **`41.78%`** |
| **Overall (Micro)** | **4,009** | **1,290** | **4,147** | **`75.66%`** | **`49.15%`** | **`59.59%`** |

- **Observation:** Structural diagram boxes achieve solid precision (`79.43%`) and F1 (`72.37%`) despite training on only `0.853%` (128 images) of the training archive, whereas small/dense `text` labels suffer from high false negatives (`30.18%` recall).

### 10.3 EasyOCR & Hybrid Image Recognition Benchmarks

| Benchmark Run | Scope | Result | Typical Warm CPU Latency | Notes / Failed Cases |
|---|---|---|---|---|
| **Baseline Controlled Test** (`docs/OCR_EVALUATION.md`, 2026-12-10) | 7 printed/synthetic equation PNGs | **6 / 7 (`85.7%`)** resolved | ~12.2 s single cold test | 1 failure: tiny PIL default-bitmap Fischer Esterification (`CH3COOH + C2H5OH -> CH3COOC2H5 + H2O`) dropped `->`/`+`; safely routed to `UNSUPPORTED_INPUT` |
| **Post-Fix Comprehensive Real EasyOCR Benchmark** (2026-12-11, generic filenames) | **45 cases:** 17 curated w/ subtitle + 17 bare equations + 3 built-in samples + 2 top-title slides + 3 graphic-arrow PNGs + 2 textbook/word diagrams + 1 negative (`Xe + Au -> Pt + U`) | **45 / 45 (`100.0%`) PASSED (0 failures)** | **~2.1 s – 5.6 s** per image warm (cold startup ~28–37 s on first image) | Correctly disambiguated forward/reverse graphic arrows (`2H2O -> 2H2 + O2` vs `2H2 + O2 -> 2H2O`), fixed `HCI`/`HzO`/`C6HSNO2`/`CZHSBr`/`CHBCOOH`/`2C0`, and rejected `Xe + Au -> Pt + U` as `UNSUPPORTED_INPUT` |

### 10.4 Automated Software Verification Suite Results

| Test Suite | Command | Tests / Workflows | Status | Key Coverage |
|---|---|---:|---|---|
| `backend/tests/test_smoke.py` | `backend\.venv\Scripts\python.exe backend\tests\test_smoke.py` | **7 / 7** | **PASS** | Dataset accounting, RDKit geometry, 17 curated matches, OCR fuzzy recovery, upload persistence, auth/isolation/flashcards/quizzes |
| `backend/tests/test_hybrid_system.py` | `backend\.venv\Scripts\python.exe backend\tests\test_hybrid_system.py` | **8 / 8** | **PASS** | All 17 curated SMILES/balance/3D/API checks, 4-level + ionic validation, invalid input rejection, OCR re-analyze, Faster R-CNN, condition parser, ML gate |
| `backend/tests/test_workflows_and_security.py` | `backend\.venv\Scripts\python.exe backend\tests\test_workflows_and_security.py` | **4 / 4** | **PASS** | Cross-user `404` isolation, Easy/Med/Hard demos, quiz validation, flashcards, studio, samples, UTC streak, security headers, prod config guards, static allowlist |
| `backend/tests/e2e_browser.mjs` | `node backend\tests\e2e_browser.mjs` | **10 / 10** (`1m42s`) | **PASS** (`0` console/page errors) | Full Playwright Chrome WebGL verification of all 17 reactions, 2D SVGs, Faster R-CNN overlay, Studio, Quiz timer, Flashcards, Profile, Mobile drawer, Theme |
| Live Upload-to-Visualizer E2E (2026-12-11) | Headless Chrome CDP E2E on isolated DB | **4 / 4** (`1m49s`) | **PASS** | `#fileInput` upload (`Benzene Nitration`, graphic-arrow `HCl + NaOH`), sample button (`benzene_nitration`), `application/octet-stream` MIME alias → automatic redirect & live WebGL canvas |

---

## 11. Installation and Execution

### 11.1 Prerequisites
- **Operating System:** Windows 10/11 (PowerShell 5.1+ verified), Linux, or macOS.
- **Python:** Python `3.12` (verified local venv: `3.12.14`).
- **Browser:** Modern Chromium/Chrome, Edge, or Firefox with WebGL and Web Speech API support.
- **Optional:** Docker & Docker Compose (for containerized PostgreSQL + Nginx stack); Node.js + `playwright-core` + Chrome (only for running `backend/tests/e2e_browser.mjs`).

### 11.2 Local Backend & Virtual Environment Setup (Windows PowerShell)
```powershell
# 1. Navigate to the project root
cd "c:\Users\Meetal Gaikwad\OneDrive\Desktop\finalchem"

# 2. Create and activate the backend virtual environment (skip if backend\.venv already exists)
python -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1

# 3. Install CPU-only PyTorch & TorchVision first (avoids large CUDA wheels)
pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision

# 4. Install backend API, RDKit, OpenCV, and EasyOCR dependencies
pip install -r backend\requirements.txt

# 5. (Optional) Install ML training / HuggingFace dataset dependencies
pip install -r ml\requirements.txt

# 6. (Optional) Install Matplotlib for offline research figure generation
pip install -r research\requirements.txt
```

### 11.3 Environment Configuration (Optional `.env`)
For local SQLite development, ChemVision AI runs out-of-the-box with zero manual `.env` edits. To customize PostgreSQL, JWT secret, or EasyOCR caching, copy `backend\.env.example` to `backend\.env` and replace placeholder values with your own secrets:
```ini
ENVIRONMENT=development
DATABASE_URL=sqlite:///./app.db
JWT_SECRET_KEY=<REPLACE_WITH_LONG_RANDOM_SECRET>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
FRONTEND_ORIGINS=http://localhost:8080,http://127.0.0.1:8080
UPLOAD_DIR=uploads
MAX_UPLOAD_MB=8
EASYOCR_DOWNLOAD_ENABLED=true
```
> **Production Guard Reminder:** Setting `ENVIRONMENT=production` requires a non-placeholder `JWT_SECRET_KEY` and HTTPS-only `FRONTEND_ORIGINS` (or `RENDER_EXTERNAL_URL`), otherwise `backend/app/core/config.py` intentionally aborts startup with `ValueError`.

### 11.4 Dataset & Model Setup
- **EasyOCR Weights:** Automatically downloaded on first OCR call to `%USERPROFILE%\.EasyOCR\model\` (`craft_mlt_25k.pth`, `english_g2.pth`) when `EASYOCR_DOWNLOAD_ENABLED=true`. Once cached locally, offline runs work with `EASYOCR_DOWNLOAD_ENABLED=false`.
- **Bundled Datasets & Checkpoints:**
  - `CHEMVISION.v7i.coco/` is already present in the repository root.
  - `backend/models/chemvision_classifier/best_model.pth` and `backend/models/sa_rxndiagram_detector/best_model.pth` are already present locally (excluded from Git/Docker via `.gitignore`/`.dockerignore`).
  - To re-run ML scripts manually:
    ```powershell
    backend\.venv\Scripts\python.exe ml\audit_dataset.py
    backend\.venv\Scripts\python.exe ml\evaluate.py
    backend\.venv\Scripts\python.exe ml\sa_rxndiagram.py evaluate
    ```

### 11.5 Running the Application Locally (2 Terminals)

**Terminal 1 — Start FastAPI Backend:**
```powershell
cd "c:\Users\Meetal Gaikwad\OneDrive\Desktop\finalchem\backend"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
*(If port `8000` is occupied by another service, run with `--port 8001` instead—`js/api.js` automatically probes `127.0.0.1:8000` and `127.0.0.1:8001` via `/health` and routes to ChemVision AI automatically.)*

**Terminal 2 — Start Static Frontend Server:**
```powershell
cd "c:\Users\Meetal Gaikwad\OneDrive\Desktop\finalchem"
python -m http.server 8080
```
- **Frontend URL:** `http://127.0.0.1:8080/home.html` (or `http://localhost:8080/signup.html`)
- **Swagger / OpenAPI Docs:** `http://127.0.0.1:8000/docs` (or port `8001`)
- **Single-Origin Mode (No Terminal 2 needed):** FastAPI also serves allowlisted frontend pages directly at `http://127.0.0.1:8000/home.html`.

### 11.6 Running Automated Tests
```powershell
cd "c:\Users\Meetal Gaikwad\OneDrive\Desktop\finalchem"

# Run all 19 backend unit, integration & security tests (uses isolated temp SQLite DBs)
backend\.venv\Scripts\python.exe -m unittest discover -s backend\tests -v

# Run 10-workflow Playwright WebGL browser E2E suite (requires Node.js, playwright-core, Chrome)
node backend\tests\e2e_browser.mjs
```

### 11.7 Containerized Deployment (Docker Compose / Render)
```powershell
# Docker Compose (Postgres 16 + FastAPI + Nginx on port 8080)
# Set JWT_SECRET_KEY (and for local HTTP testing set ENVIRONMENT=development)
$env:JWT_SECRET_KEY = "<YOUR_STRONG_RANDOM_SECRET>"
$env:ENVIRONMENT = "development"
docker compose up --build
```
- **Render Blueprint:** Connect repository and deploy via `render.yaml` (provisions `chemvision-ai` Docker web service + `chemvision-db` PostgreSQL). *Note: Remote deployment is configured via `render.yaml` and unit-tested, but not yet deployed live.*

---

## 12. Academic Project Report Content

> The subsections below are structured in clean engineering-college report prose ready for direct inclusion in a B.Tech Third-Year EDI Project Report and PPT slides.

### 12.1 Abstract
*(See Section 1.2 for the full technical abstract; condensed report version below.)*
Chemistry students frequently struggle to connect flat two-dimensional chemical equations with three-dimensional molecular geometry, bond cleavage, spatial atom migration, and bond formation. **ChemVision AI** is a web-based hybrid artificial intelligence and cheminformatics learning platform designed to transform chemical reaction inputs—uploaded images, text equations, SMILES strings, and curated reaction examples—into interactive, voice-narrated 3D molecular transformations. The backend integrates Pillow upload validation, adaptive OpenCV preprocessing, EasyOCR text extraction with domain-specific chemical glyph normalization, condition regex parsing, reliability-gated PyTorch auxiliary models (EfficientNet-B0 reaction classifier and Faster R-CNN MobileNetV3-Large-320 FPN diagram detector), a curated library of 17 scientifically balanced reactions, and deterministic RDKit cheminformatics (`ETKDGv3` 3D conformers, `MMFF94`/`UFF` energy minimization, 4-level stoichiometric/ionic validation, and `MolDraw2DSVG` 2D depictions). The browser frontend renders glossy physically based Three.js 3D molecules over a dark perspective grid floor, driven by a 1-to-1 element-conserving atom-matching algorithm (Hungarian assignment, BFS fragment grouping, 2-opt swap refinement, and rigid-fragment quaternion slerp) synchronized with 5-phase Web Speech API voice explanations. Complete authentication, Molecular Studio (RDKit + PubChem), spaced-repetition flashcards, timed server-graded quizzes, and progress analytics unify the educational workflow. Empirical evaluation confirms `19/19` backend tests, `10/10` browser WebGL workflows, and `45/45` post-fix EasyOCR recognition cases passing while transparently reporting experimental neural classifier limitations (`1.85%` top-1 on 54 held-out images) and gating them safely off live predictions.

### 12.2 Introduction
Visualization plays a central role in chemical education. Understanding why bromoethane reacts with hydroxide via backside SN2 attack, how benzene undergoes electrophilic aromatic nitration, or how carbon–hydrogen and oxygen–oxygen bonds cleave during methane combustion requires students to reason in three dimensions. While desktop molecular viewers and cheminformatics libraries exist, they rarely connect image-based equation capture, automated stoichiometric checking, dynamic bond-rearrangement animations, educational voice narration, and self-assessment tools inside an accessible web application. ChemVision AI bridges this gap by combining computer vision, deterministic chemistry validation (RDKit), physically based 3D WebGL graphics (Three.js), and client-side speech synthesis (Web Speech API) within a secure FastAPI and SQLAlchemy full-stack platform.

### 12.3 Problem Statement
Students and instructors lack a unified, scientifically reliable web platform that can accept a photograph or screenshot of a chemical reaction, accurately extract and validate its chemical species despite OCR distortions, visually animate how reactant bonds break and product bonds form in 3D space with synchronized spoken explanations, and reinforce learning through quizzes and flashcards—without relying on unverified black-box AI predictions that risk fabricating chemically impossible reactions.

### 12.4 Existing System
Existing tools fall into disconnected silos:
1. **Static Textbooks & Educational Websites:** Display 2D formulas and static diagrams without interactive 3D rotation, atom inspection, or dynamic bond-rearrangement animations.
2. **Specialist Cheminformatics Software (e.g., Avogadro, PyMOL, ChemDraw):** Powerful for researchers but require local desktop installation, lack image-to-reaction OCR workflows, and omit integrated educational quizzes, flashcards, and guided narration.
3. **Purely Neural Image Classifiers on Small Datasets:** End-to-end CNNs trained on small academic reaction image collections overfit heavily, cannot verify atom/charge conservation, and output misleading high-confidence guesses on unseen reactions.

### 12.5 Proposed System
ChemVision AI proposes a **hybrid deterministic-plus-vision architecture** where each subsystem performs the task it is best suited for:
- **Computer Vision (OpenCV + EasyOCR + Faster R-CNN):** Extracts equation text, reaction conditions, and visual `structure`/`text` bounding boxes from uploaded images.
- **Reliability-Gated Auxiliary ML (EfficientNet-B0):** Runs transparently as logged experimental telemetry, blocked from autonomous chemical decisions whenever held-out macro-F1 falls below `0.75`.
- **Deterministic Cheminformatics & Curated KB (RDKit + 17 Balanced Reactions):** Enforces 4-level validation (molecular validity, stoichiometric balance, reaction plausibility including ionic species, and mechanism verification) and computes physically realistic 3D atomic coordinates (`ETKDGv3` + `MMFF94`/`UFF`) and 2D skeletal SVGs.
- **Interactive 3D Transformation & Voice Narration (Three.js r128 + Web Speech API):** Animates element-conserving bond cleavage, rigid-fragment quaternion rotation, and bond formation synchronized with 5-phase teacher-style narration and inline OCR editing.

### 12.6 Objectives
1. To develop a secure, responsive full-stack chemistry learning web application using FastAPI, SQLAlchemy, and Vanilla JavaScript.
2. To implement an adaptive OpenCV + EasyOCR reaction recognition pipeline capable of normalizing chemical OCR confusions, handling drawn graphic arrows, and extracting catalysts, solvents, temperatures, and pressures.
3. To train, benchmark, and audit PyTorch deep-learning models (EfficientNet-B0 and Faster R-CNN) with transparent metrics and strict production reliability gates.
4. To integrate deterministic RDKit cheminformatics for SMILES validation, 4-level reaction balancing, 3D conformer generation, 2D SVG rendering, and bond-change analysis.
5. To engineer a PBR Three.js 3D transformation engine with 1-to-1 atom matching, quaternion slerp fragment motion, and synchronized 5-phase Web Speech API narration.
6. To provide integrated Molecular Studio, spaced-repetition Flashcards, timed Quizzes, and Profile progress tracking backed by automated unit, security, and browser E2E testing.

### 12.7 Literature / Research Background
The design of ChemVision AI draws upon established methods and public resources verified in this repository:
- **EfficientNet (Tan & Le, 2019):** Compound-scaled mobile inverted bottleneck (`MBConv`) CNN architecture with Squeeze-and-Excitation blocks used for our experimental image classifier (`torchvision.models.efficientnet_b0`).
- **Faster R-CNN with MobileNetV3-Large FPN (Ren et al., 2015; Howard et al., 2019):** Two-stage RPN + Multi-Scale RoIAlign detector applied to localize chemical `structure` and `text` regions in scientific diagrams.
- **CRAFT & CRNN Scene Text Recognition (Baek et al., 2019; Shi et al., 2016):** Character-level affinity text detection paired with ResNet-BiLSTM-CTC recognition as implemented in EasyOCR `1.7.2`.
- **SA-RxnDiagram-15k / RxnCaption (OpenDataLab, arXiv:2511.02384):** Large-scale annotated scientific reaction diagram dataset (15,400 PNGs, 165,468 boxes) used to train and evaluate our Faster R-CNN diagram detector.
- **ETKDGv3 Distance-Geometry Conformer Generation & MMFF94/UFF Force Fields (Riniker & Landrum, 2015; Halgren, 1996):** Experimental torsion-knowledge distance geometry and force-field energy minimization in RDKit `2024.9.4`.
- **Reference Chemistry Texts (cited in `common_reactions.py`):** NIST Chemistry WebBook, IUPAC Gold Book, Clayden/Greeves/Warren (*Organic Chemistry*), Atkins & de Paula (*Physical Chemistry*), McMurry (*Organic Chemistry*), and Brown/LeMay/Bursten (*Chemistry: The Central Science*).

### 12.8 Methodology
The project was developed iteratively across five integrated engineering phases: (1) **Data Auditing & ML Prototyping**—auditing `CHEMVISION.v7i.coco` and `SA-RxnDiagram-15k` for class distribution, image integrity, and split leakage before training EfficientNet-B0 and Faster R-CNN; (2) **Hybrid Backend & RDKit Engine**—building the 10-step resolver, 17-reaction validated library, 4-level validator, and 36-route FastAPI/SQLAlchemy API with JWT authentication and ownership isolation; (3) **Chemical-Aware Vision Pipeline**—engineering adaptive 3–5 variant OpenCV preprocessing, EasyOCR glyph normalization, arrowless formula-set matching, and diagram keyword signatures; (4) **PBR 3D Transformation & Synchronized Voice Engine**—implementing studio-lit Three.js rendering, dark perspective grid floor, Hungarian + BFS + 2-opt atom matching, rigid-fragment quaternion slerp, and 5-phase Web Speech narration; and (5) **Verification & Hardening**—validating every feature with 19 automated Python unit/security tests, 10 Playwright WebGL browser workflows, and a 45-case real EasyOCR benchmark.

### 12.9 Hardware Requirements
- **Minimum Development / Demo Hardware (CPU-Only Verified):** 64-bit x86_64/ARM64 processor (4+ cores recommended for PyTorch/EasyOCR CPU inference), **8 GB RAM** (4 GB minimum; Render deployment targets 512 MB with `WEB_CONCURRENCY=1` excluding local `.pth` checkpoints), **2 GB free disk space** (plus ~5.5 GB if caching `SA-RxnDiagram-15k` archives locally), integrated GPU supporting WebGL 1.0/2.0, speakers/headphones for Web Speech narration.
- **Recommended Training Hardware (for Full 15k Detector / Retrained Classifier):** Dedicated NVIDIA CUDA GPU with ≥ 8 GB VRAM and 16 GB system RAM (note: `ml/sa_rxndiagram.py:474` requires adding `.to(device)` to image tensors before CUDA training).

### 12.10 Software Requirements
- **OS:** Windows 10/11, Ubuntu/Debian Linux, or macOS.
- **Runtime:** Python `3.12+`, modern WebGL-capable browser (Chrome/Edge/Firefox).
- **Backend Libraries:** FastAPI `0.115.6`, Uvicorn `0.34.0`, SQLAlchemy `2.0.36`, Pydantic `2.10.4`, RDKit `2024.9.4`, OpenCV `4.10+`, EasyOCR `1.7.2`, PyTorch `2.0+`, TorchVision `0.15+`, Pillow `10+`, Passlib/Bcrypt, Python-JOSE.
- **Frontend Libraries:** Three.js `r128`, Google Fonts Inter, native HTML5 Canvas / WebGL / Web Speech API.
- **Database & Deployment:** SQLite 3 (local) or PostgreSQL 16 (production), Docker / Docker Compose, Nginx `1.27`.

### 12.11 Implementation
Implementation spans **137 core project files** organized cleanly into `backend/` (FastAPI routes, ORM models, Pydantic schemas, hybrid resolver, RDKit chemistry modules, OpenCV/EasyOCR vision modules, tests), `js/` + root `*.html` (8 active web pages, shared API/theme/PBR Three.js modules, 3D animation & narration controller), `ml/` (PyTorch training, evaluation, and dataset auditing scripts), `research/` (evaluation plotting), `scripts/` (SQLite backup), and deployment manifests (`Dockerfile`, `docker-compose.yml`, `nginx.conf`, `render.yaml`). Full module-by-module details are documented in Sections 6, 7, and 8.

### 12.12 Results and Discussion
- **Reliability of Deterministic + Hybrid Chemistry:** All **17 curated reactions** pass RDKit SMILES sanitization, stoichiometric/charge balance, `ETKDGv3` 3D generation, 2D SVG rendering, and live WebGL browser rendering (`100%`).
- **OCR Recognition Accuracy & Speed:** Adding chemical glyph normalization (`HCI` → `HCl`, `H2o`/`HzO` → `H2O`, `C6HSNO2` → `C6H5NO2`, etc.), title stripping, adaptive 3–5 variant OpenCV early stopping, and ordered arrowless/diagram matching improved recognition to **45 / 45 (`100%`)** across all 17 reactions (with and without subtitles, top-title slides, graphic arrows, textbook diagrams, and built-in samples) while reducing warm CPU latency from `18–27 s` down to `2–5 s` and preserving safe rejection of unsupported inputs (`Xe + Au -> Pt + U`).
- **Transparent ML Audit Outcomes:** Auditing EfficientNet-B0 on the complete 54-image held-out test set revealed `1.85%` top-1 accuracy and `0.0085` macro-F1 caused by 31 unseen test classes and `pdf1` split leakage; gating it at `MIN_PRODUCTION_MACRO_F1 = 0.75` prevented false chemical claims. Faster R-CNN achieved `0.5959` micro-F1 (`0.7237` F1 on `structure`, `0.4178` F1 on `text`) on 400 held-out literature diagrams using only 128 training images and now drives live visual region overlays.
- **End-to-End Quality:** `19/19` backend tests, `10/10` Playwright E2E workflows, and `4/4` live browser upload-to-visualizer E2E runs passed with zero uncaught console or page errors.

### 12.13 Advantages
1. **Scientific Integrity:** Never hallucinates chemical products; explicitly tags provenance (`CURATED_LIBRARY_MATCH`, `OCR_ASSISTED_MATCH`, `USER_CORRECTED_INPUT`, `UNSUPPORTED_INPUT`) and allows inline OCR editing.
2. **Intuitive 3D Comprehension:** Continuous 1-to-1 atom-matched bond cleavage/rearrangement/formation + 5-phase synchronized voice narration makes reaction mechanics accessible to beginners and intermediate learners alike.
3. **Resilient Chemical OCR:** Handles OCR glyph lookalikes, top/bottom slide titles, missing drawn arrows, and labeled textbook diagrams in ~2–5 s warm CPU time.
4. **All-in-One Study Platform:** Combines reaction recognition, 3D visualizer, Molecular Studio (RDKit + PubChem), spaced-repetition flashcards, timed quizzes, and real UTC streak analytics under secure per-user accounts.
5. **Portability & Zero-Cost Browser Client:** Runs entirely in a standard web browser using WebGL and native Web Speech synthesis without paid cloud TTS APIs or desktop plugins.

### 12.14 Limitations
1. **Experimental Classifier Performance:** EfficientNet-B0 (`1.85%` top-1 / `0.0085` macro-F1) is unsuitable for autonomous reaction identification due to `CHEMVISION.v7i.coco` size and split defects.
2. **No Unlabeled Skeletal-Structure OCSR:** EasyOCR cannot convert pure line-angle drawings (without text labels or formulas) into SMILES; Faster R-CNN detects `structure` boxes only.
3. **Curated Mechanism Scope:** Detailed mechanism animations and narratives cover 17 curated reactions (custom SMILES reactions provide balanced 3D geometry and bond diffs only, without mechanism validation).
4. **Educational (Non-Quantum) 3D Interpolation:** 3D transformation trajectories use algorithmic atom matching and smoothstep/quaternion interpolation rather than DFT/quantum transition-state calculations.
5. **Operational Gaps:** No API rate limiting yet, no Alembic DB migrations, `SA-RxnDiagram-15k` license ambiguity (`CC BY-NC 4.0` vs `CC BY 4.0`), cold-start EasyOCR CPU latency (~28–65 s on first upload after server boot), and local `.pth` weights excluded from Docker builds.

### 12.15 Future Scope
1. Integrate an open-source Optical Chemical Structure Recognition (OCSR) model (e.g., MolScribe or DECIMER) trained/benchmarked on licensed structure-to-SMILES pairs to recognize pure skeletal drawings.
2. Retrain the reaction classifier on a larger, source-grouped, class-balanced, cleanly licensed dataset until held-out `macro_f1 >= 0.75` is verified, and train Faster R-CNN across the full 15,000-image archive on GPU (after fixing `.to(device)` on input images).
3. Expand the curated knowledge base beyond 17 reactions (e.g., Grignard, Wittig, Friedel–Crafts, Redox, Polymerizations) and add an interactive 2D molecular sketcher to Molecular Studio.
4. Harden production infrastructure with Alembic migrations, API rate limiting (`limit_req_zone`/SlowAPI), `PyJWT` migration (replacing `python-jose`), HSTS/CSP headers, backend-persisted bookmarks, automated PostgreSQL backups, and live HTTPS cloud deployment.

### 12.16 Conclusion
ChemVision AI successfully demonstrates how computer vision, transparent deep-learning auditing, deterministic cheminformatics (RDKit), physically based 3D WebGL graphics (Three.js), and synchronized Web Speech API narration can be integrated into a reliable, engaging chemistry learning platform. By combining chemical-aware EasyOCR, strict ML reliability gating, 4-level RDKit validation, element-conserving 3D molecular transformations, and complete study workflows (Studio, Flashcards, Quizzes, Profile), the project fulfills all academic and engineering objectives while maintaining strict scientific honesty.

### 12.17 References
1. Tan, M., & Le, Q. V. (2019). *EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks*. Proceedings of ICML 2019.
2. Ren, S., He, K., Girshick, R., & Sun, J. (2015). *Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks*. NeurIPS 2015.
3. Howard, A., et al. (2019). *Searching for MobileNetV3*. Proceedings of IEEE/CVF ICCV 2019.
4. Baek, Y., Lee, B., Han, D., Yun, S., & Lee, H. (2019). *Character Region Awareness for Text Detection (CRAFT)*. Proceedings of IEEE/CVF CVPR 2019.
5. Shi, B., Bai, X., & Yao, C. (2016). *An End-to-End Trainable Neural Network for Image-based Sequence Recognition and Its Application to Scene Text Recognition (CRNN)*. IEEE TPAMI.
6. Riniker, S., & Landrum, G. A. (2015). *Better Informed Distance Geometry: Using What We Know To Improve Conformation Generation (ETKDG)*. Journal of Chemical Information and Modeling, 55(12), 2562–2574.
7. OpenDataLab / Sci-Align (2025). *SA-RxnDiagram-15k / RxnCaption Dataset*, arXiv:2511.02384 (`huggingface.co/datasets/opendatalab/SA-RxnDiagram-15k`).
8. RDKit: Open-Source Cheminformatics Software (`rdkit.org`, version `2024.9.4`).
9. FastAPI Framework Documentation (`fastapi.tiangolo.com`, version `0.115.6`).
10. Three.js WebGL Library (`threejs.org`, release `r128`) & W3C Web Speech API Specification.
11. PubChem PUG-REST API, National Center for Biotechnology Information (`pubchem.ncbi.nlm.nih.gov`).
12. Clayden, J., Greeves, N., & Warren, S. *Organic Chemistry*; Atkins, P., & de Paula, J. *Physical Chemistry*; Brown, T., LeMay, H., & Bursten, B. *Chemistry: The Central Science*; NIST Chemistry WebBook.

---

## 13. Project Viva Preparation (35 Questions & Answers)

### Architecture & System Design
**Q1. What is ChemVision AI and what problem does it solve?**
**A:** ChemVision AI is a full-stack hybrid AI and cheminformatics web platform that turns uploaded chemical reaction images, text equations, SMILES strings, or curated demo selections into validated, interactive 3D molecular transformation animations with synchronized voice narration. It solves the gap between flat 2D textbook equations and 3D spatial bond-rearrangement understanding without relying on hallucination-prone neural networks.

**Q2. Why did you choose a "hybrid" architecture instead of pure Deep Learning?**
**A:** Pure deep-learning image classifiers trained on small, imbalanced datasets cannot guarantee atom or charge conservation and often hallucinate wrong reactions. Our hybrid architecture lets vision models do what they do well (EasyOCR extracts text; Faster R-CNN localizes `structure`/`text` boxes), gates the experimental EfficientNet-B0 classifier off live decisions, and delegates chemical validation and 3D geometry strictly to deterministic **RDKit** and a **17-reaction curated knowledge base**.

**Q3. Explain the 10-step flow inside `hybrid_resolver.py`.**
**A:** (1) Receive image/text/SMILES/demo ID, (2) validate upload or syntax, (3) run OpenCV preprocessing + EasyOCR + condition regexes, (4) run auxiliary EfficientNet-B0 + Faster R-CNN, (5) enforce ML reliability gate (`macro_f1 >= 0.75`), (6) resolve against the curated KB (arrowless set → exact formula/alias → fuzzy recovery → diagram keywords) or custom balanced SMILES, (7) fall back to `UNSUPPORTED_INPUT` if unmatched, (8) generate RDKit 3D conformers, 2D SVGs, and bond diffs, (9) attach Beginner/Detailed explanations, and (10) return schema-consistent JSON.

**Q4. Why did you use FastAPI instead of Flask or Django?**
**A:** FastAPI offers native Pydantic v2 request/response validation (`schemas.py`), automatic OpenAPI/Swagger documentation (`/docs`), clean dependency injection (`Depends(get_current_user)`, `Depends(get_db)`), ASGI performance on Uvicorn, and lightweight integration with SQLAlchemy 2.0 and ML/RDKit Python packages.

**Q5. How does the frontend communicate with the backend if port `8000` is occupied by another application?**
**A:** `js/api.js` implements local `/health` auto-discovery (`ensureApiBase` & `probeChemVisionHealth`, 2000 ms timeout). It probes candidate local origins (`8000` and `8001`), verifies the exact ChemVision health signature (`status === "ok" && database === "available"`), automatically switches to port `8001` if port `8000` belongs to another app, and retries once on 404/network error.

**Q6. What are the 5 provenance labels (`prediction_source`) and why are they important?**
**A:** `CURATED_LIBRARY_MATCH`, `OCR_ASSISTED_MATCH`, `USER_CORRECTED_INPUT`, `UNSUPPORTED_INPUT`, and (reserved for future gated models) `MODEL_PREDICTION`. They tell students and evaluators exactly *how* a reaction was obtained so system confidence and scientific authority remain transparent.

---

### AI / ML / DL Models & Parameters
**Q7. Which AI/ML/DL models are used in ChemVision AI?**
**A:** Three active models: (1) **EfficientNet-B0** (`4.05M` params, CNN classifier on `CHEMVISION.v7i.coco`, strictly gated as auxiliary telemetry), (2) **Faster R-CNN MobileNetV3-Large-320 FPN** (`18.96M` params, two-stage object detector on `SA-RxnDiagram-15k`, providing live `structure`/`text` bounding-box overlays), and (3) **EasyOCR `1.7.2`** (pretrained **CRAFT** text detector + **`english_g2` CRNN** recognizer, serving as the primary equation text extractor).

**Q8. Why is EfficientNet-B0's held-out test accuracy only `1.85%` (`1/54`), and how did you handle it responsibly?**
**A:** Auditing `CHEMVISION.v7i.coco` showed severe dataset limitations: only 153 training images across 32 classes (3–12 images/class), **31 of 47** test classes (33 of 54 images) never appeared in training at all, and document `pdf1` leaked across splits. Rather than hiding this or letting it make wrong live predictions, we reported the complete 54-image manifest metrics (`docs/complete_test_evaluation.json` and the Dashboard transparency card) and enforced a hard production gate (`MIN_PRODUCTION_MACRO_F1 = 0.75` in `ml_classifier.py`) so its predictions are never accepted autonomously.

**Q9. Explain EfficientNet-B0's two-phase transfer learning setup.**
**A:** Starting from `IMAGENET1K_V1` pretrained weights, we replace the classifier head with `Dropout(0.3)` + `Linear(1280, 32)`. In Phase 1 (epochs 1–10), the backbone is frozen and only the 40,992 head parameters train; in Phase 2 (epochs 11–40), all 4,048,540 parameters unfreeze at `0.1×` learning rate using `Adam`, `CrossEntropyLoss(label_smoothing=0.1)`, and `CosineAnnealingLR`.

**Q10. What does Faster R-CNN MobileNetV3-Large-320 FPN detect, and what are its actual metrics?**
**A:** It detects two foreground classes—`structure` (chemical diagrams) and `text` (labels/conditions)—plus `background` (3 classes total). Evaluated on all 400 upstream `SA-RxnDiagram-15k` test images at `IoU >= 0.5, score >= 0.5`, it achieved **`59.59%` micro-F1** (`75.66%` precision, `49.15%` recall), with **`72.37%` F1 on `structure`** and **`41.78%` F1 on `text`**.

**Q11. Why did you override `min_size=(640,)` and `max_size=1024` in Faster R-CNN?**
**A:** TorchVision's `fasterrcnn_mobilenet_v3_large_320_fpn` defaults to `320`/`640`, which shrinks wide chemical literature diagrams so tightly that small reaction labels and fine structural bonds blur away. Raising `min_size` to `640` and `max_size` to `1024` preserves small `structure` and `text` details while staying fast enough for CPU inference.

**Q12. What loss function and optimizer were used to train the Faster R-CNN detector?**
**A:** TorchVision's built-in 4-term Faster R-CNN multi-task loss (`loss_objectness` + `loss_rpn_box_reg` + `loss_classifier` + `loss_box_reg`) minimized with **`AdamW`** (`lr=2e-4`, `weight_decay=1e-4`), `CosineAnnealingLR`, gradient norm clipping (`5.0`), and a non-finite loss skip guard.

**Q13. How does EasyOCR work internally?**
**A:** EasyOCR runs a two-stage pipeline: **CRAFT** (VGG-16-BN + U-Net) predicts character region and inter-character affinity heatmaps to locate text bounding boxes, and **`english_g2` CRNN** (ResNet feature extractor + BiLSTM + CTC greedy decoder) transcribes each cropped text box into English/chemical characters.

**Q14. Why does `backend/vision/image_preprocessing.py` run multiple OpenCV variants, and how do you keep it fast on CPU?**
**A:** Real uploads vary in contrast, resolution, and theme (light vs. dark backgrounds). We cap huge photos at `1400 px`, conditionally upscale tiny images (`< 700 px`) by `2×` to sharpen subscripts, apply bilateral denoising + CLAHE (`clipLimit=2.0, tileGridSize=(8,8)`), apply Otsu thresholding (plus inverted Otsu only if mean grayscale `< 140`), and **break early** as soon as an exact/fuzzy reaction match is found (`conf >= 0.35` parsed or `0.50`), reducing warm CPU time from ~22–27 s to ~2–5 s.

**Q15. How do you fix chemical OCR misreads without breaking normal English words?**
**A:** In `reaction_text_extractor.py:_fix_formula_token`, regexes target strictly uppercase/digit chemical token patterns—for example `^(\d*)HCI$` → `\1HCl`, `^(\d*)H[2zZ][oO0]$` → `\1H2O`, `C[zZ]H` → `C2H`, `C([2-9])HS` → `C\1H5`, `^(\d*)CH[B3]` → `\1CH3`, and `^(\d*)C0$` → `\1CO`. Normal capitalized English words like `Benzene`, `Water`, or `Acid` do not match these patterns and remain untouched.

**Q16. What happens if an uploaded textbook image has a drawn graphic arrow that EasyOCR fails to read as `->`?**
**A:** When `parse_equation` returns `None` and no `->` is found, `hybrid_resolver.py` runs `_match_arrowless_formula_set()`, which verifies that all distinct reactant and product formulas of a curated reaction appear in the OCR tokens and checks left-to-right positional ordering (`avg_reactant_idx < avg_product_idx`) so forward and reverse reactions like `2H2 + O2 -> 2H2O` and `2H2O -> 2H2 + O2` are cleanly distinguished. If formulas are absent (e.g., `"Carboxylic acid + Alcohol → Ester + Water"`), `_match_diagram_keywords()` checks 37 multi-term textbook signatures.

---

### Datasets & Auditing
**Q17. What data-quality problems did you uncover when auditing `CHEMVISION.v7i.coco`?**
**A:** Using `ml/audit_dataset.py` (`docs/dataset_report.json`), we found: (1) noisy/typo category strings requiring 88→67 canonical label mapping, (2) severe split label mismatch (4/7 valid classes and 31/47 test classes unseen in train), (3) tiny per-class counts (3–12 images/class), and (4) source-document group `pdf1` overlapping across train, valid, and test (document leakage).

**Q18. Why is the Faster R-CNN detector flagged with a license caveat?**
**A:** Our audit of `opendatalab/SA-RxnDiagram-15k` (`docs/sa_rxndiagram_model_report.json`) found a metadata conflict: the Hugging Face dataset card specifies **CC BY-NC 4.0** (non-commercial), whereas the embedded `ground_truth.json` states **CC BY 4.0**. We document this explicitly so commercial distribution requires upstream license clarification.

**Q19. Why did you only train Faster R-CNN on 128 images instead of all 15,000?**
**A:** Training on CPU (`batch_size=1`, `640–1024 px` resolution) took ~173–402 seconds per epoch on 128 images (~20 minutes for 5 epochs). Using a stratified 128-train / 32-val subset allowed verifiable CPU convergence (`val_micro_F1` rose from `0.6031` to `0.7072`) while still evaluating rigorously on all **400** untouched upstream test images.

---

### Chemistry Engine (RDKit)
**Q20. How does RDKit generate 3D atomic coordinates from a SMILES string?**
**A:** In `backend/chemistry/molecular_3d.py`, `Chem.MolFromSmiles` parses and sanitizes the SMILES, `Chem.AddHs` adds explicit hydrogens, `AllChem.ETKDGv3` (`randomSeed=0xC0FFEE`, fallback `useRandomCoords=True`) embeds 3D distance-geometry coordinates, and `MMFFOptimizeMolecule` (falling back to `UFFOptimizeMolecule`, `maxIters=250`) energy-minimizes the conformer before centering at the origin.

**Q21. How does ChemVision handle ionic reactions like `HCl + NaOH -> NaCl + H2O` or `SN2` (`OH-`, `Br-`)?**
**A:** Disconnected ionic fragments (`[Na+].[Cl-]`, `[Na+].[OH-]`) have no covalent bonds between ions. `_separate_ionic_fragments()` detects multi-fragment molecules via `Chem.GetMolFrags`, spaces fragment centroids `2.6 Å` apart along X, generates `ionic_interactions` pairs (`type: "IONIC"`), and renders dashed cyan electrostatic lines in Three.js while `reaction_validator.py` checks both atom and net formal charge conservation.

**Q22. Explain the 4-level reaction validation implemented in `reaction_validator.py`.**
**A:** (1) **Molecular Validity** (RDKit SMILES parsing & sanitization of all species), (2) **Stoichiometric Balance** (element-by-element atom count and net charge equality accounting for stoichiometric coefficients), (3) **Reaction Plausibility** (`PLAUSIBLE_BALANCED`, `IMBALANCED`, `INVALID_SPECIES`, with `ionic_or_charged` awareness), and (4) **Mechanism Validation** (`CURATED_MECHANISM_VERIFIED` for the 17 KB reactions vs. `STOICHIOMETRY_ONLY` for custom SMILES).

**Q23. How does `bond_analyzer.py` identify broken, formed, and order-changed bonds?**
**A:** It constructs a multiset `Counter` of `(min_element, max_element, rounded_bond_order)` across all explicit-H reactant and product bonds multiplied by stoichiometric coefficients, computes multiset differences, pairs removed vs. added bonds sharing the same element pair with different orders as `changed_bond_orders`, and classifies remaining unmatched entries as `broken_bonds` and `formed_bonds` (using curated annotations when available for pedagogical precision).

---

### 3D Visualization, Animation & Voice Narration
**Q24. How do you make the 3D molecules look glossy and realistic instead of flat?**
**A:** We use Three.js `MeshPhysicalMaterial` (`clearcoat: 1.0`, `clearcoatRoughness: 0.045`, `roughness: 0.17–0.20`) lit by a procedural `512×256` equirectangular 4-softbox environment map filtered via `PMREMGenerator`, a 5-light studio rig (hemisphere + key + fill + cool rim + back rim), `ACESFilmicToneMapping` (`exposure: 0.98`), `SphereGeometry(1, 64, 48)`, additive radial glow auras, and a dark `#050811` perspective glowing grid floor with `FogExp2(0.024)`.

**Q25. How does the 3D molecular transformation animate reactants into products without simply swapping models?**
**A:** `matchReactionAtoms()` in `js/visualizer-page.js` finds a **1-to-1 element-conserving atom bijection** between stoichiometrically expanded reactant and product atoms using an exact $O(n^3)$ **Hungarian algorithm**, multi-seed **BFS graph-growing** (top 3 highest-degree heavy atoms), and up to 40 passes of **2-opt** pairwise refinement to maximize preserved bonds and minimize travel distance. Intact multi-atom fragments rotate smoothly via **quaternion slerp** (`fitComponentRotation`) along non-colliding parabolic arcs while broken bonds stretch/thin/fade with red halos and new bonds grow with green halos.

**Q26. Why is quaternion spherical linear interpolation (`slerp`) used for intact fragments?**
**A:** Linearly interpolating individual atom positions of a rotating ring (like benzene or cyclopentadiene) shrinks and distorts bond lengths mid-flight. Extracting connected preserved fragments and rotating them with `Quaternion.slerp` preserves true rigid-body bond lengths and angles throughout rearrangement.

**Q27. How are the atom symbols kept readable inside glossy 3D spheres?**
**A:** `syncInSphereAtomLabels()` projects each `256×176` high-contrast canvas sprite slightly forward along the vector from the atom center toward the camera (`curR + 0.085`) every animation frame (`renderOrder: 12`), automatically updating ion charge symbols (`+`/`−`) at midpoint `t >= 0.5`, while keeping the reaction's molecule name/formula captions positioned underneath (`minY - 0.52`).

**Q28. How is the 5-phase educational voice narration synchronized with the animation?**
**A:** `buildReactionNarrationScripts()` generates 5 reaction-specific scripts matching `PHASE_BOUNDS` (`Reactants`, `Bond Breaking`, `Atom Rearrangement`, `Bond Formation`, `Final Products`). During playback, `createNarrationController()` speaks via `window.speechSynthesis` (scaling `utterance.rate` with playback speed), holds phase transitions up to `6500 ms` until the current sentence finishes, cancels overlapping audio via monotonic `genId` + 25 ms delay, and syncs cleanly with Play, Pause, Replay, Scrub, Step, and Mute (`#btnVoice`).

---

### Backend Security, Database & Testing
**Q29. How are user passwords and sessions secured?**
**A:** Passwords are validated (`8–128` chars) and salted-hashed with `bcrypt` (`passlib` default 12 rounds, `bcrypt==4.0.1`). Login returns an `HS256` JWT expiring in `1440` minutes (`ACCESS_TOKEN_EXPIRE_MINUTES`). Protected routes inject `get_current_user`, verify `is_active`, and filter all DB queries by `user_id == current_user.id` (returning `404` on cross-user access).

**Q30. How do you prevent malicious file uploads and path traversal attacks?**
**A:** `validate_and_save_upload()` enforces a MIME/extension allowlist, streams in 1 MB chunks rejecting files `> 8 MB` or empty (`0 B`), saves with a random `uuid4().hex` filename (discarding user filenames on disk), runs `PIL.Image.verify()` and dimension checks (`>= 8×8`), serves images ONLY via authenticated `GET /api/reactions/{id}/image` (`Cache-Control: private, no-store`) with resolved parent-directory verification (`image_path.parent == upload_root`), and never publicly mounts `/uploads`.

**Q31. How is the user's daily learning streak calculated?**
**A:** `_compute_streak_days()` in `backend/app/routes/profile.py` gathers all UTC activity dates across `Reaction`, `SavedMolecule`, `FlashcardReview`, and `QuizAttempt` for the current user and counts consecutive calendar days walking backward from today (or yesterday if no activity yet today).

**Q32. How do quizzes prevent cheating on the frontend?**
**A:** `GET /api/quizzes/questions` uses `QuizQuestionRead`, which explicitly strips `is_correct` from choices. Grading happens server-side in `POST /api/quizzes/submit`, which rejects duplicate question IDs or mismatched choice IDs with HTTP `422` before recording `QuizAttempt` and `QuizResponse`.

**Q33. How does Molecular Studio search work if PubChem is unreachable?**
**A:** `search_compounds()` in `molecule_lookup.py` tries local RDKit SMILES parsing first (instant, offline). Only if the query is not a valid SMILES does it query PubChem PUG-REST (`timeout=6.0s`, top 10 hits), validating every returned SMILES through RDKit and returning a clean `503` message if PubChem is offline.

**Q34. How did you test the project without polluting the real database?**
**A:** All 3 Python `unittest` suites (`19` tests), the Playwright E2E script (`10` workflows), and our live Chrome upload E2E harness spin up isolated temporary SQLite databases (`tempfile.TemporaryDirectory`) and temporary `UPLOAD_DIR` folders cleaned up automatically on exit, leaving `backend/app.db` untouched.

**Q35. What are the top three improvements you would prioritize next?**
**A:** (1) Integrating a licensed OCSR model (e.g., MolScribe/DECIMER) so unlabeled skeletal line-drawings convert directly to SMILES; (2) adding production hardening—API rate limiting, Alembic migrations, `PyJWT` replacement for `python-jose`, and resolving the `nginx.conf` 60 s vs. 150 s upload timeout mismatch; and (3) training a properly balanced, source-grouped reaction classifier and full-dataset GPU Faster R-CNN detector.

---

## 14. Project Status and Final Audit

### 14.1 Inspection Coverage Summary
- **Total Workspace Files (excluding `.git`, `.venv`, `__pycache__`):** **444 files**
- **Core Project Files (excluding dataset JPEGs, HF `.cache`, runtime `uploads`):** **137 files**
- **Exact Unique Code / Config / Checkpoint / Manifest / Doc Files Directly Inspected:** **128 unique files**
  - `backend/` code, schemas, chemistry, vision, models (`3` `.pth` inspected via read-only `torch.load` + `8` `.json`), tests, requirements, `.env.example`: **50 files**
  - Frontend (8 root `.html`, `explore/dashboard.html`, 2 `.css`, 11 `js/*.js`): **22 files**
  - `ml/` (10 files + 1 cached HF README): **11 files**
  - `docs/` (22 `.md` + 5 `.json`): **27 files**
  - `CHEMVISION.v7i.coco/` manifests & READMEs: **5 files** (+ **221** JPEG images counted)
  - Root configs/docs + `.vscode/settings.json` + `scripts/` + `research/` text files: **13 files** (+ **8** `research/figures/*`, **2** SA-RxnDiagram `.zip` archives, **67** `backend/uploads/*`, and **2** external EasyOCR `.pth` weight files sized/verified)

### 14.2 Inventory Summary
- **All Models Identified (3 active + 1 unused dep):** EfficientNet-B0 (`chemvision_classifier`), Faster R-CNN MobileNetV3-Large-320 FPN (`sa_rxndiagram_detector`), EasyOCR `1.7.2` (CRAFT + `english_g2` CRNN), plus unused `pytesseract`/`tesseract-ocr`. Deterministic non-ML chemistry engine: RDKit `2024.9.4`.
- **All Datasets Identified:** `CHEMVISION.v7i.coco` (221 JPEGs), `opendatalab/SA-RxnDiagram-15k` (15,400 PNGs cached locally; 128/32/400 used), `COMMON_REACTIONS` (17 curated reactions), `learning_content.py` (12 flashcards, 11 quiz questions), 3 vision demo samples, external PubChem PUG-REST lookup.
- **All Major Technologies Identified:** Python 3.12, FastAPI, Uvicorn, SQLAlchemy 2.0, SQLite/PostgreSQL 16, Pydantic v2, Bcrypt/Passlib, Python-JOSE, RDKit, PyTorch/TorchVision, OpenCV, EasyOCR, Pillow, Vanilla HTML5/CSS3/JS, Three.js r128, Web Speech API, Docker/Docker Compose, Nginx 1.27, Render, Playwright.

### 14.3 Feature Implementation Matrix

#### Fully Implemented & Verified
- User authentication (`signup`, `login`, HS256 JWT, bcrypt, active check, non-whitespace validation) & per-user resource isolation (`404` cross-account).
- Profile management, activity feed, and real consecutive UTC-day `learning_streak_days`.
- 17-reaction curated knowledge base (7 Easy, 7 Medium, 3 Hard) with balanced SMILES, bond changes, mechanism steps, Beginner/Detailed explanations, and scientific references.
- RDKit cheminformatics: SMILES validation, 4-level reaction validation (including ionic species), `ETKDGv3` + `MMFF94`/`UFF` 3D conformers, ionic spacing (`2.6 Å`), `MolDraw2DSVG` 2D SVGs, molecular descriptors, and bond-change analysis.
- Chemical-aware EasyOCR + OpenCV (3–5 adaptive variants) + condition regex parser + arrowless formula-set & textbook diagram matching + inline OCR re-analysis (`USER_CORRECTED_INPUT`).
- Studio-lit Three.js PBR 3D visualizer on dark `#050811` glowing perspective grid floor, glossy atoms + soft auras + reactive halos, in-sphere atom symbols, preserved molecule captions, 1-to-1 Hungarian+BFS+2-opt atom matching, rigid-fragment quaternion slerp animation, raycast atom inspector, Ball & Stick / Space-Filling / Stick modes, 2D SVG flow, PNG & JSON report export.
- Synchronized 5-phase Web Speech API narration with Play/Pause/Replay/Speed/Scrub/Step/Mute (`#btnVoice`) controls.
- Molecular Studio (RDKit + PubChem search + 2D SVG + 3D PBR viewer + saved molecules), 12 spaced-repetition Flashcards, 11 timed server-graded Quiz questions, 3 one-click dashboard vision samples, local `/health` API auto-discovery (`8000`/`8001`), Light/Dark theme, responsive mobile drawer, HTTP security headers, and 19 backend + 10 Playwright E2E tests.

#### Partially Implemented / Constrained / Experimental
- **EfficientNet-B0 Reaction Classifier:** Trained & integrated as reliability-gated auxiliary metadata (`0.0085` macro-F1 < `0.75` gate; never authoritative).
- **Faster R-CNN Diagram Detector:** Live `structure`/`text` bounding-box overlay works locally (`0.5959` micro-F1), but trained on only 0.853% of archive (low `text` recall `30.18%`), excluded from Docker builds via `.dockerignore`, carries an unresolved dataset license conflict (`CC BY-NC 4.0` vs `CC BY 4.0`), and `/api/models/status` still labels it `"evaluated_standalone"`.
- **Custom SMILES Reaction Analysis:** Supports stoichiometry/charge balance and RDKit 3D rendering, but lacks mechanism prediction and currently stamps `prediction_source="CURATED_LIBRARY_MATCH"` alongside `validation_status="RDKIT_BALANCED_CUSTOM"`.
- **Database Schema Evolution:** Uses `create_all()` + a 3-column `ensure_schema_columns()` helper instead of Alembic migrations.
- **Visualizer Bookmarks:** Persisted client-side in `localStorage` only (not synced to backend DB).
- **Container & Cloud Deployment:** Config files (`Dockerfile`, `docker-compose.yml`, `nginx.conf`, `render.yaml`) are authored and config-guarded in tests, but remote cloud deployment has not been executed live.

#### Planned / Unimplemented Features
- Optical Chemical Structure Recognition (OCSR: unlabeled skeletal drawing → SMILES, e.g., MolScribe / DECIMER).
- Retrained production reaction classifier on a large, balanced, source-grouped, cleanly licensed dataset.
- API rate limiting (SlowAPI / Nginx `limit_req_zone`), HSTS & CSP headers, and `PyJWT` migration (replacing `python-jose` to eliminate Python 3.12 `utcnow()` deprecation warnings).
- Alembic database migrations and automated PostgreSQL backup script (`scripts/backup_db.ps1` is SQLite-only).
- Password reset email flow, OAuth/SSO login, backend-synced bookmarks, 2D interactive structure sketcher, and quantum/MD reaction dynamics.

### 14.4 Missing Configurations, Parameter Mismatches & Important Observations
1. **Nginx vs. Frontend Upload Timeout Mismatch:** `nginx.conf` sets `proxy_read_timeout 60s;`, whereas `js/api.js` sets `timeoutMs: 150000` for EasyOCR uploads; a cold first-run EasyOCR call behind Nginx could hit `504 Gateway Timeout` at 60 s.
2. **Docker Compose Protocol/CORS Mismatch:** `docker-compose.yml` defaults `ENVIRONMENT=production` and `FRONTEND_ORIGINS=https://localhost`, while `nginx.conf` serves plain HTTP on port `80` (mapped `8080:80`) with no TLS block; local Compose usage requires `ENVIRONMENT=development` or an upstream TLS terminator.
3. **Upload Ceiling Discrepancy:** `nginx.conf` sets `client_max_body_size 10M;` while FastAPI enforces `MAX_UPLOAD_MB=8`.
4. **Incomplete `backend/.env.example`:** Omits `EASYOCR_MODEL_DIR`, `EASYOCR_DOWNLOAD_ENABLED`, `WEB_CONCURRENCY`, and `RENDER_EXTERNAL_URL`, and lists port `5173` instead of `8080`.
5. **Unused Config / Legacy Files:** `ml/config.yaml` is not read by `ml/train.py` (values drifted: `epochs=50`, `num_classes=39`); `pytesseract` is listed in `requirements.txt`/`Dockerfile` but never imported; `app.css`, `js/molecule-viewer.js`, and `explore/dashboard.html` are unused legacy assets; `backend/tests/e2e_browser.mjs` has no `package.json` lockfile.
6. **Code/Doc Discrepancies Identified:** Pre-fix baseline docs in `docs/` still report outdated counts (6/12 reactions, 8 OpenCV variants); `ml/sa_rxndiagram.py:474` omits `.to(device)` on training image tensors (CPU-safe, CUDA-breaking); `ml/README.md` mislists 2 class names compared to `class_map.json`; `profile.html` line 6 has minor UTF-8 mojibake (`â€”`) in the `<title>` tag.
7. **Docker Image Model Exclusion:** `.dockerignore` excludes `backend/models/` and `*.pth`, so Docker/Render deployments gracefully run EasyOCR + RDKit + Curated KB without local EfficientNet-B0 or Faster R-CNN checkpoints.
