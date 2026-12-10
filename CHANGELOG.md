# Changelog

## 2026-12-10 — Audit, Bug Fixes, Verification & Production Readiness

### Fixed
- **BUG-001**: Filtered `Reaction(...)` creation in `backend/app/routes/reactions.py` via `_reaction_db_fields(data)` to resolve `TypeError: 'reagents' is an invalid keyword argument for Reaction`.
- **BUG-002**: Added configurable `EASYOCR_MODEL_DIR` / `EASYOCR_MODULE_PATH` in `backend/vision/easyocr_engine.py` and updated `_parse_side()` in `reaction_text_extractor.py` to handle trailing reaction titles after formulas (e.g. `2H2O Methane Combustion`).
- **BUG-003**: Added `_sceneCleanup()` WebGL/RAF/listener disposal and `modePill` reset in `js/visualizer-page.js` when re-analyzing reactions.
- **BUG-004**: Added responsive mobile menu toggle and navigation drawer across all 6 workspace pages via `js/theme.js` and `theme-polish.css`.
- **BUG-005**: Expanded `QUIZ_QUESTIONS` in `learning_content.py` (idempotent seeding) to cover `hard` difficulty, `Inorganic chemistry`, and `Physical chemistry`, and replaced blocking `alert()` calls in `quiz-page.js` with inline error feedback.
- **BUG-006**: Fixed `profile.html` closing `.shell` tag placement so Learning Progress renders inside `.main .content`, fixed 0-attempt `quizStats`, cleared static dummy placeholders, and added clickable recent-activity links (`profile.py`).
- **BUG-007**: Removed non-functional Google OAuth placeholder button and `#` dead links in `signup.html`; added honest forgot-password inline message.
- **BUG-008**: Standardized prediction provenance labels (`MODEL_PREDICTION`, `OCR_ASSISTED_MATCH`, `CURATED_LIBRARY_MATCH`, `USER_CORRECTED_INPUT`, `UNSUPPORTED_INPUT`) and prevented partial arrow equations (`CH4 + O2 -> ?`) from matching via single-species aliases.
- **BUG-009**: Integrated Faster R-CNN `sa_rxndiagram_detector` region localization (`detect_diagram_regions`) into image recognition and visualizer Details.
- **BUG-010**: Fixed `flashcards-page.js` mode button text update, preserved topic filter chips across empty Revision Mode, and added inline save/error feedback.
- **BUG-011 / BUG-012**: Added whitespace validation on `UserCreate.full_name` / `ProfileUpdate.full_name`, fixed `common_reactions.py` docstring count (17), added `localStorage` bookmark persistence in `visualizer-page.js`, and added 4-level chemistry validation (`validation_levels`) in `reaction_validator.py`.
- **BUG-013 / BUG-014**: Fixed Molecular Studio search-result 3D conformer loading (`validateAndLoad` in `js/studio-page.js`) and fixed the uncaught Three.js `PointLight.position` `TypeError` in `signup.html`.

### Added
- **Studio-Lit Glossy PBR 3D Molecular Rendering (`js/three-studio.js`)**: Shared `ChemVisionThreeStudio` module applied across `visualizer.html`, `studio.html`, `home.html`, and `signup.html` with `THREE.MeshPhysicalMaterial` (`clearcoat: 1.0`), procedural dark studio softbox `PMREMGenerator` reflections (zero pastel washout), `ACESFilmicToneMapping`, `sRGBEncoding`, balanced 4-light studio rig, vivid high-contrast CPK colors, `64×48` high-resolution spheres, camera-plane parallel double/triple bonds, stoichiometric molecule multiplicity, dynamic per-stage auto-fit framing, crisp `256×160` element labels + auto-sized molecule formula captions, and pulsing reactive-bond emissive highlights.
- **Topbar Alignment & Cache Busting**: Anchored `.identity` + `#themeToggle` in a shared `.topbar-right` corner container across `visualizer.html` and `profile.html` (matching all other workspace pages) and added versioned asset query strings (`?v=20261210c`) to prevent stale cached JS/CSS mismatches.
- **RDKit 2D Skeletal SVG Structures**: Added `smiles_to_2d_svg()` (`rdMolDraw2D.MolDraw2DSVG`) in `backend/chemistry/molecular_3d.py` and rendered companion 2D skeletal structures in both `visualizer.html` (`#structures2DCard`) and `studio.html` (`#mol2DWrap`).
- **Faster R-CNN Bounding-Box Overlay (`visualizer.html`)**: Interactive `#cvOverlayCanvas` + `#btnToggleCvBoxes` drawing `structure` and `text` localization boxes over uploaded reaction images with honest localization caption.
- **Export & Studio Controls**: High-res 3D PNG snapshot export (`#btnSnapshot`, `#vpSnapshot`), reaction analysis JSON report download (`#btnExportReport`), Molecular Studio style switcher (`Ball & Stick` / `Space-Filling` / `Stick`), and surfaced RDKit descriptors (`Exact Mass`, `Rings`, `HBD / HBA`, `Rotatable Bonds`) via `MoleculeRead.properties`.
- **One-Click Demo Sample Uploads**: Added allowlisted `GET /api/vision/samples` and `GET /api/vision/samples/{sample_id}` in `backend/app/routes/reaction_hybrid.py` and quick-try sample image buttons (`#sampleImagesBar`) on `dashboard.html`.
- **Live Quiz Timer & Real Learning Streak**: Wired elapsed `MM:SS` timer in `js/quiz-page.js` and real UTC consecutive-day `learning_streak_days` calculation in `backend/app/routes/profile.py` + `js/profile-page.js`.
- `backend/tests/test_workflows_and_security.py` and `backend/tests/e2e_browser.mjs` (Playwright + Chrome WebGL).
- Security headers middleware in `backend/app/main.py` and request timeout handling + same-origin production routing in `js/api.js`.
- Deployment configuration: `Dockerfile`, `docker-compose.yml`, `nginx.conf`, `render.yaml`, and `scripts/backup_db.ps1`.
- Complete documentation suite under `docs/`.
