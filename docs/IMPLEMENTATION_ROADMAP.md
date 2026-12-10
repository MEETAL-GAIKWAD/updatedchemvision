# ChemVision AI — Implementation Roadmap

Ordered execution plan aligned with Phases A–O:

1. **Phase A — Repository Audit (Completed)**:
   - Audited frontend HTML/JS, backend FastAPI routes/ORM/services, `chemistry/`, `vision/`, `ml/`, `backend/app.db`, and ran baseline `unittest` suite.
   - Produced `PROJECT_AUDIT.md`, `FEATURE_STATUS.md`, `BUG_TRACKER.md`, `IMPLEMENTATION_ROADMAP.md`.
2. **Phase B & C — Bug Fixing, Auth & DB Verification**:
   - Fix `BUG-001` (`reactions.py` `_reaction_db_fields` filtering), `BUG-011` (`full_name` whitespace validation), and verify DB persistence without altering existing user/reaction data.
3. **Phase D — OCR & Image Upload Verification**:
   - Fix `BUG-002` (configurable EasyOCR model storage directory + real OCR verification in tests + OCR benchmark on sample reaction images).
4. **Phase E & F — ML Evaluation & Hybrid Reaction Resolution**:
   - Wire Faster R-CNN `sa_rxndiagram_detector` region localization into `ml_classifier.py` / image pipeline (reporting structure/text boxes honestly).
   - Standardize provenance labels (`MODEL_PREDICTION`, `OCR_ASSISTED_MATCH`, `CURATED_LIBRARY_MATCH`, `USER_CORRECTED_INPUT`, `UNSUPPORTED_INPUT`) across backend and frontend (`BUG-008`, `BUG-009`).
5. **Phase G & H — Reaction Library, RDKit & Chemistry Validation**:
   - Verify all 17 curated reactions (Easy: 7, Medium: 7, Hard: 3) + add any needed metadata consistency fixes.
   - Upgrade `reaction_validator.py` (`BUG-012`) to distinguish molecular validity, stoichiometric balance, reaction plausibility, and mechanism validation without rejecting ionic/catalytic/redox reactions.
6. **Phase I & J — Three.js 3D Visualization & Educational Features**:
   - Fix WebGL/RAF disposal and `modePill` reset (`BUG-003`), wire or persist `bookmarkBtn`, enhance `studio.html` legend/styles.
   - Fix `flashcards-page.js` (`BUG-010`), expand `QUIZ_QUESTIONS` idempotently for all topics & difficulties (`BUG-005`), fix `profile.html` layout & empty states (`BUG-006`), fix `signup.html` dead links (`BUG-007`), and add responsive mobile navigation across all 6 workspace pages (`BUG-004`).
7. **Phase K & L — Integration, Backend/Frontend & Playwright Browser Tests**:
   - Expand backend `unittest` coverage for all endpoints, ownership, validation, OCR, detector, and RDKit.
   - Install/run browser E2E tests (Playwright) covering Workflows A–F, desktop & mobile viewports, Three.js canvas rendering across Easy/Medium/Hard reactions, error/empty/loading states, and zero console errors.
8. **Phase M, N & O — Security, Production Deployment Readiness & Documentation Sync**:
   - Add security headers, verify `.env.example`, add `Dockerfile`, `docker-compose.yml`, production startup/check scripts, and sync all `docs/*.md`, `README.md`, and `CHANGELOG.md`.
