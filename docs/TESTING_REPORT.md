# ChemVision AI — Testing Report

**Report Date:** 2026-12-10  
**Environment:** Windows 11, Python 3.12.14 (`backend/.venv`), Node v20.19.5, Chrome (Playwright `playwright-core` headless with WebGL SwiftShader).  
All automated tests use isolated temporary SQLite databases and upload directories; `backend/app.db` was never modified.

---

## 1. Backend Automated Suite (`unittest`)

Command: `.\backend\.venv\Scripts\python.exe -m unittest discover -s backend\tests -v`  
Result: **19 / 19 PASSED** (`Ran 19 tests in 26.757s — OK`)

### Suites Covered
- **`backend/tests/test_smoke.py` (7 tests)**:
  - `CHEMVISION.v7i.coco` manifest accounting (`153` train, `14` valid, `54` test, `0` excluded)
  - RDKit SMILES validation & 3D geometry (`CH4` -> 5 atoms, 4 bonds; invalid SMILES rejected)
  - Equation parsing & filename conflict rejection
  - All 17 curated reactions equation matching + RDKit 3D generation
  - OCR lookalike recovery bounds
  - Authenticated `/api/reactions/upload` persistence & visualizer retrieval
  - Auth, ownership isolation (`GET`/`DELETE` 404 for other user), upload file cleanup, flashcard review, quiz submission, profile progress
- **`backend/tests/test_hybrid_system.py` (8 tests)**:
  - Individual Easy (7), Medium (7), Hard (3) curated reaction validation (SMILES, atom/charge balance, finite 3D coords, `/api/reaction/examples/{id}`, `/api/reaction/analyze`)
  - Direct equation & SMILES analysis + 4-level chemistry validation (including ionic neutralization `HCl + NaOH -> NaCl + H2O`)
  - Invalid SMILES & unsupported reaction rejection (`UNSUPPORTED_INPUT`)
  - Corrupt image MIME & unsupported file upload rejection (`400`), OCR failure fallback + `/reanalyze` (`USER_CORRECTED_INPUT`)
  - Real EasyOCR extraction test (note: requires access outside sandbox for `~/.EasyOCR/model`; verified separately with `EASYOCR_DOWNLOAD_ENABLED=false`, passing in `12.180s`)
  - Condition parser & EfficientNet-B0 reliability gate
  - `/api/health` and `/api/models/status`
  - Faster R-CNN `detect_diagram_regions`, quiz coverage (`Inorganic chemistry`, `Physical chemistry`, `Organic chemistry`, `hard`), whitespace `full_name` rejection (`422`)
- **`backend/tests/test_workflows_and_security.py` (4 tests)**:
  - Workflow A (upload -> OCR uncertain -> cross-user isolation `404` -> OCR correction -> `USER_CORRECTED_INPUT` -> user history) + allowlisted `/api/vision/samples` & `/api/vision/samples/{id}` PNG streaming and `404` guard
  - Workflows B/C/D (Easy/Medium/Hard demos -> analyze -> 4-level validation + RDKit `svg_2d` depiction presence)
  - Workflows E/F (Quiz hard difficulty, duplicate/invalid choice `422`, Flashcards revision mode, Studio validate & save with `svg_2d` and `properties`, Profile progress with real `learning_streak_days`)
  - Security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`), empty upload `400`, and `ENVIRONMENT=production` config guards

---

## 2. Controlled EasyOCR Verification

Command: `$env:EASYOCR_DOWNLOAD_ENABLED='false'; .\backend\.venv\Scripts\python.exe ...`  
Result:
- `test_05_real_easyocr_on_generated_equation_image`: **PASS** (`12.180s`)
- 7-image OCR benchmark (`resolve_reaction_from_image`): **6 / 7 resolved** (`test_methane_combustion.png` conf `0.848` -> `OCR_ASSISTED_MATCH`; `hydrogen.png` conf `0.845` -> `OCR_ASSISTED_MATCH`), 1 degraded bitmap font sample safely routed to `UNSUPPORTED_INPUT` for user correction.

---

## 3. End-to-End Browser Suite (Playwright + Chrome WebGL)

Command: `node backend\tests\e2e_browser.mjs`  
Result: **10 / 10 WORKFLOWS PASSED** (`Duration: 1m42s`, exit code `0`, **0 uncaught page errors**, **0 console errors**)

1. **Landing Page & Theme**: `home.html` loads cleanly with `ChemVisionThreeStudio` PBR hero molecule; Dark/Light toggle persists across `reload()`.
2. **Signup Validation & Auth**: Short password shows inline validation error; `signup.html` renders PBR hero molecule cleanly; valid signup redirects to `dashboard.html`.
3. **Dashboard**: Easy / Medium / Hard difficulty tabs filter examples; one-click sample image buttons (`#sampleImagesBar`) render from `/api/vision/samples`; unsupported equation displays inline error; corrupt image file triggers upload error without navigation; valid text equation (`C2H4 + H2 -> C2H6`) analyzes and opens `visualizer.html`.
4. **Studio-Lit PBR 3D Visualizer + 2D SVGs + Exports + Topbar Alignment (All 17 Curated Reactions)**: Every single one of the **17 curated reactions** (7 Easy including ionic `rxn_easy_acid_base_neutralization`, 7 Medium, 3 Hard) loaded in `visualizer.html?example=...`, initialized `window.ChemVisionThreeStudio`, hid `#viewerEmpty`, rendered `#mol` WebGL canvas (`width > 200, height > 200`) with dark-tent PBR clearcoat shading, parallel double/triple bonds, stoichiometric copies, and auto-fit framing, rendered RDKit 2D skeletal SVGs in `#structures2DCard`, confirmed `.identity` right-corner alignment (`12px` beside `#themeToggle`), displayed Beginner/Detailed explanations, switched style (`Ball & Stick` -> `SPACE-FILLING`), stepped & played animation, triggered PNG Snapshot (`#btnSnapshot`) and JSON Report (`#btnExportReport`) downloads cleanly, and persisted bookmark toggle.
5. **One-Click Sample Upload + EasyOCR + Faster R-CNN CV Overlay + Re-analysis**: Clicked the Dashboard sample button (`methane_combustion`), verified `#cvOverlayCard` and `#cvOverlayCanvas` displayed Faster R-CNN bounding boxes with working `#btnToggleCvBoxes` toggle, edited OCR input to `C6H6 + HNO3 -> C6H5NO2 + H2O`, clicked `Re-analyze equation`, verified Benzene Nitration title and RDKit 3D canvas without WebGL leak.
6. **Molecular Studio**: Searched `CCO`, clicked result, verified PBR 3D canvas (`#molCanvas`), RDKit 2D SVG (`#mol2DWrap`), cheminformatics descriptors (`Exact Mass`, `Rings`, `HBD / HBA`, `Rotatable Bonds`), style switcher (`#vpStyle`), PNG snapshot (`#vpSnapshot`), saved molecule, and confirmed `C2H6O` in saved list.
7. **Quizzes**: Selected `Hard` difficulty, verified live elapsed timer (`#timerBox` / `#timerVal`) ticks during quiz and appears in `#resSubtitle`, answered questions, submitted, and verified score screen and `Answer Review` panel.
8. **Flashcards**: Flipped card, marked `Got It`, toggled `Revision Mode`, confirmed topic filter chips remained intact.
9. **Profile & Progress**: Verified `E2E Student` profile, `1 attempt` quiz stats, real daily learning streak (`1 day`), and clickable recent activity links inside `.main`.
10. **Mobile Viewport (`390×844`) & Logout/Login**: Verified `.mobile-menu-btn` opens `.sidebar .nav` and `.exit`, logged out to `home.html`, and logged back in via `signup.html`.
