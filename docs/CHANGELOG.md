# Changelog — ChemVision AI

See root [CHANGELOG.md](../CHANGELOG.md) for the complete release history.

## 2026-12-10 — Audit, Bug Fixes, Verification & Production Readiness

- Fixed `upload_reaction` ORM keyword mismatch (`_reaction_db_fields`), OCR trailing-title equation parsing (`_parse_side`), configurable `EASYOCR_MODEL_DIR`, WebGL context/RAF disposal on re-analyze (`_sceneCleanup`), mobile responsive navigation across all 6 workspace pages, `profile.html` layout & empty quiz states, `signup.html` dead links, `flashcards-page.js` topic preservation & mode toggle, and `quiz-page.js` inline status errors.
- Standardized prediction source provenance labels (`MODEL_PREDICTION`, `OCR_ASSISTED_MATCH`, `CURATED_LIBRARY_MATCH`, `USER_CORRECTED_INPUT`, `UNSUPPORTED_INPUT`) and tightened loose alias matching on partial equations.
- Integrated Faster R-CNN `sa_rxndiagram_detector` region localization (`detect_diagram_regions`) and 4-level chemistry validation (`validation_levels`).
- Expanded quiz & flashcard seed content idempotently for all topics and difficulties.
- Upgraded all Three.js 3D scenes (`visualizer`, `studio`, `home`, `signup`) to dark-tent studio-lit glossy clearcoat PBR rendering (`js/three-studio.js` with vivid CPK colors, `MeshPhysicalMaterial`, procedural PMREM softbox reflections, `ACESFilmicToneMapping`, `64×48` spheres, camera-plane parallel double/triple bonds, stoichiometric molecule rendering, dynamic per-stage auto-fit framing, crisp element & formula captions, and reactive-bond pulse glow).
- Anchored user identity & avatar cleanly at the top-right corner beside `#themeToggle` in `visualizer.html` and `profile.html` (`.topbar-right`) and added asset cache-busting query strings across all pages.
- Added RDKit `MolDraw2DSVG` 2D skeletal structures, Faster R-CNN bounding-box overlay canvas + toggle on uploaded images, 3D PNG snapshot + JSON report downloads, Molecular Studio descriptors + style switcher, one-click Dashboard sample image upload buttons (`/api/vision/samples`), live Quiz elapsed timer, and real UTC `learning_streak_days` on Profile.
- Added `Dockerfile`, `docker-compose.yml`, `nginx.conf`, `render.yaml`, `scripts/backup_db.ps1`, `backend/tests/test_workflows_and_security.py`, `backend/tests/e2e_browser.mjs`, and full `docs/` documentation suite.
