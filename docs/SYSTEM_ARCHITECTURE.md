# ChemVision AI — System Architecture

## 1. Overview

ChemVision AI is a hybrid chemical reaction recognition, validation, and 3D molecular visualization web platform built for a third-year B.Tech Computer Science and Engineering (Artificial Intelligence) academic project.

## 2. Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, Three.js (`r128`) |
| **Backend API** | Python 3.12, FastAPI `0.115.6`, Uvicorn `0.34.0`, Pydantic `2.10.4` |
| **Database & Auth** | SQLAlchemy `2.0.36`, SQLite (`backend/app.db`, PostgreSQL-ready via `psycopg`), Passlib/bcrypt + HS256 JWT |
| **Vision / OCR** | Pillow `12.3.0`, OpenCV `4.10.0.84`, EasyOCR `1.7.2` |
| **ML / DL** | PyTorch `2.14.0`, torchvision `0.29.0` (EfficientNet-B0 classifier, Faster R-CNN MobileNetV3 diagram detector) |
| **Cheminformatics** | RDKit `2024.9.4` (SMILES parsing, ETKDGv3 3D conformers, UFF/MMFF94 optimization, 4-tier validation) |
| **Deployment** | Docker, Docker Compose (PostgreSQL 16 + FastAPI + Nginx reverse proxy), Render blueprint (`render.yaml`) |

## 3. Repository Structure

```
finalchem/
├── backend/
│   ├── app/
│   │   ├── main.py                      # FastAPI app, CORS, security headers, DB init & seeding
│   │   ├── database.py                  # SQLAlchemy engine, SessionLocal, ensure_schema_columns()
│   │   ├── models.py                    # 9 SQLAlchemy tables
│   │   ├── schemas.py                   # Pydantic contracts & validators
│   │   ├── core/                        # config.py (prod env checks), security.py (JWT + bcrypt)
│   │   └── routes/ & services/          # auth, profile, reactions, reaction_hybrid, studio, flashcards, quizzes
│   ├── chemistry/                       # smiles_validator, molecule_parser, molecular_properties, molecular_3d, bond_analyzer, reaction_validator
│   ├── vision/                          # image_validator, image_preprocessing, easyocr_engine, condition_parser, reaction_text_extractor
│   └── tests/                           # test_smoke.py, test_hybrid_system.py, test_workflows_and_security.py, e2e_browser_playwright.py
├── js/                                  # api.js, theme.js (with mobile nav), auth-page.js, dashboard-page.js, visualizer-page.js, studio-page.js, flashcards-page.js, quiz-page.js, profile-page.js
├── *.html                               # home, signup, dashboard, studio, flashcards, quiz, visualizer, profile
├── ml/                                  # dataset.py, model.py, train.py, evaluate.py, audit_dataset.py, sa_rxndiagram.py
├── scripts/backup_db.ps1                # Database and upload backup script
├── Dockerfile, docker-compose.yml, nginx.conf, render.yaml
└── docs/                                # Complete audit, architecture, evaluation, security, testing, and deployment docs
```
