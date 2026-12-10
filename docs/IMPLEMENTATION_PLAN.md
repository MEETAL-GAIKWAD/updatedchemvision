# ChemVision AI — Hybrid Architecture Implementation Plan

Updated for the hybrid EasyOCR + ML + Curated Reaction Knowledge Base + RDKit + Three.js completion work.

## Guiding Principles

1. **Preserve all existing working systems**: Keep vanilla HTML/CSS/JS pages (`home.html`, `signup.html`, `dashboard.html`, `visualizer.html`, `studio.html`, `flashcards.html`, `quiz.html`, `profile.html`), FastAPI + SQLAlchemy + JWT authentication, and existing `backend/app.db` user/learning data intact.
2. **Scientific & ML honesty**: Never fabricate ML accuracy, never present a curated match as an ML prediction, and never display unverified guessed products. Label every result with its true `prediction_source` (`MODEL_PREDICTION`, `CURATED_REACTION_MATCH`, `USER_SELECTED_DEMO_REACTION`, `UNSUPPORTED_REACTION`).
3. **Reliability first for live academic demo**: Every Easy, Medium, and Hard reaction must validate with RDKit, produce deterministic 3D ETKDG coordinates, compute bond transformations, and render interactively in Three.js.

## Implementation Phases

### Phase 1 — Repository Audit & Reports (Done / In Progress)
- Produce `docs/EXISTING_ARCHITECTURE.md`, `docs/CURRENT_ISSUES.md`, and update `docs/IMPLEMENTATION_PLAN.md`.

### Phase 2 — RDKit Molecular Processing & Reaction Transformation Engine (`backend/chemistry/`)
- Create clean modular chemistry package:
  - `backend/chemistry/smiles_validator.py`: Canonical SMILES validation and multi-fragment / ionic handling.
  - `backend/chemistry/molecule_parser.py`: Parse SMILES and structured species into RDKit `Mol` objects.
  - `backend/chemistry/molecular_properties.py`: Formula, exact/average molar mass, formal charge, heavy-atom count, H-bond donors/acceptors, ring count.
  - `backend/chemistry/molecular_3d.py`: `AllChem.ETKDGv3()` 3D conformer generation + UFF/MMFF94 geometry optimization, ionic fragment separation (so disconnected ions like `[Na+].[Cl-]` do not overlap), atom coordinates, and bond extraction.
  - `backend/chemistry/bond_analyzer.py`: Generic reaction transformation engine comparing reactants and products (using atom-mapped SMILES / curated bond change descriptors / structural graph diffing) to identify broken bonds, formed bonds, changed bond orders, and participating atoms, plus educational mechanism steps.
  - `backend/chemistry/reaction_validator.py`: Atom-conservation and charge-balance verification across reactants and products.
- Keep `backend/app/services/molecule_service.py` delegating to `backend/chemistry/` so all existing callers (`studio.py`, `molecule_lookup.py`, `test_smoke.py`) remain 100% compatible.

### Phase 3 — Curated Reaction Knowledge Base (`backend/app/services/common_reactions.py`)
- Upgrade `COMMON_REACTIONS` into a complete, scientifically validated library covering **Easy**, **Medium**, and **Hard** tiers plus the existing supported reactions:
  - **Easy**:
    1. `rxn_easy_h2_combustion` — Hydrogen Combustion (`2H2 + O2 -> 2H2O`)
    2. `rxn_easy_acid_base` — Acid–Base Neutralization (`HCl + NaOH -> NaCl + H2O`)
    3. `rxn_easy_ethene_hydrogenation` — Ethene Hydrogenation (`C2H4 + H2 -> C2H6`)
    4. Plus existing easy reactions (`Methane Combustion`, `Water Electrolysis`, `Hydrogen Peroxide Decomposition`, `Carbon Monoxide Oxidation`)
  - **Medium**:
    1. `rxn_med_fischer_esterification` — Fischer Esterification (`CH3COOH + C2H5OH -> CH3COOC2H5 + H2O`)
    2. `rxn_med_sn2_substitution` — SN2 Nucleophilic Substitution (`C2H5Br + OH- -> C2H5OH + Br-`, represented chemically with `CCBr + [Na+].[OH-] -> CCO + [Na+].[Br-]` or explicit ionic species)
    3. `rxn_med_ethanol_oxidation` — Ethanol Oxidation to Ethanal (`C2H5OH + [O] -> CH3CHO + H2O` / PCC / `K2Cr2O7`, plus existing full oxidation `C2H5OH + O2 -> CH3COOH + H2O`)
    4. Plus existing medium reactions (`Haber–Bosch Ammonia Synthesis`, `Ethanol Dehydration`, `Hydrobromination of Propene`)
  - **Hard**:
    1. `rxn_hard_diels_alder` — Diels–Alder Cycloaddition (`C5H6 + C4H2O3 -> C9H8O3`, Cyclopentadiene + Maleic anhydride → endo-Norbornene-5,6-dicarboxylic anhydride)
    2. `rxn_hard_aldol_condensation` — Aldol Condensation (`2CH3CHO -> CH3CH=CHCHO + H2O`, Acetaldehyde → Crotonaldehyde + Water, noting the aldol intermediate)
    3. `rxn_hard_benzene_nitration` — Electrophilic Aromatic Substitution: Benzene Nitration (`C6H6 + HNO3 -> C6H5NO2 + H2O`, `H2SO4` catalyst)
- Include structured fields: `reaction_id`, `difficulty`, `reagents`, `catalyst`, `solvents`, `conditions`, `bond_changes`, `mechanism_steps`, `explanations` (`beginner` and `detailed`), `scientific_references`, and `validation_status`.

### Phase 4 — EasyOCR Vision Pipeline & Existing ML Model Integration (`backend/vision/`, `ml/`)
- Create `backend/vision/`:
  - `image_validator.py`: Byte-level image verification (PNG/JPG/WEBP, size limits).
  - `image_preprocessing.py`: OpenCV grayscale, denoising, Otsu/adaptive thresholding, CLAHE contrast enhancement, upscaling, morphological ops.
  - `easyocr_engine.py`: Lazy thread-safe EasyOCR singleton returning text segments, bounding boxes, and confidence scores.
  - `condition_parser.py`: Extract reagents, catalysts, solvents, temperatures, and pressures from OCR text.
  - `reaction_text_extractor.py`: Normalize Unicode subscripts/superscripts/arrows, fix common OCR misreads, parse chemical equations, and return structured JSON with low-confidence review flags.
- Integrate `ml_classifier.py` safely into `hybrid_resolver.py`:
  - Expose actual checkpoint evaluation stats (`1/54` top-1, `0.0085` macro-F1) and SA-RxnDiagram detector stats (`0.596` micro-F1).
  - Run classifier as a non-authoritative auxiliary signal when PyTorch is available; validate output before use and fall back to the curated reaction knowledge base when uncertain/invalid.

### Phase 5 — Hybrid Resolver, Explanations, DB Migration & Backend APIs
- Implement `backend/app/services/hybrid_resolver.py` following the exact 10-step decision flow.
- Implement `backend/app/services/explanation_service.py` generating validated Beginner and Detailed 8-point explanations.
- Add non-destructive SQLite column migration in `backend/app/database.py` (preserving existing `app.db` tables & rows) and add `ReactionLibraryEntry` or expose curated catalog cleanly alongside `Reaction` history.
- Expose all required endpoints under `/api/reaction/*`, `/api/vision/*`, `/api/models/status`, `/api/health` while preserving `/api/reactions/*`, `/health`, `/api/studio/*`, `/api/flashcards/*`, `/api/quizzes/*`, `/api/profile/*`.

### Phase 6 — Three.js 3D Visualizer Upgrade (`js/visualizer-page.js`, `visualizer.html`)
- Fix zero-bond ionic molecule rendering (`NaCl`, `NaBr`, `[Na+].[OH-]`, `[Na+].[Br-]`).
- Add dynamic element legend generated from the atoms actually present in the reaction.
- Add interactive atom selection (raycasting click → displays element, atom ID, molecule, coordinates, participating/reacting role) and bond highlighting (broken bonds in coral-red, newly formed bonds in emerald-green, bond-order changes in amber).
- Fix speed selector sync (`0.5x`, `1x`, `1.5x`, `2x`), add Previous Step / Next Step transport buttons, and render mode toggle (`Ball & Stick` / `Space-Filling` / `Stick`).
- Synchronize 3D reaction stage (Reactants → Bond Highlight/Transition → Product Formation → Product Summary) with the Insight panel steps.
- Add Beginner / Detailed explanation toggle and Prediction Source / Model Confidence / Bond Changes cards in `visualizer.html`.

### Phase 7 — Frontend Integration (`dashboard.html`, `js/dashboard-page.js`, `js/api.js`)
- Preserve existing sidebar, header, dropzone, stats cards, recent reactions, and quick access cards.
- Add inside the existing Dashboard workspace:
  - Difficulty selector tabs (`Easy`, `Medium`, `Hard`) displaying curated reaction cards with name, equation, reactants/products, reagents/conditions, and **Analyze & Visualize** button.
  - Text / SMILES reaction input form (analyze equation or SMILES directly) alongside the existing image dropzone.
  - Editable OCR review / correction panel when an uploaded image has uncertain OCR or needs manual adjustment before opening/re-analyzing in the visualizer.

### Phase 8 — End-to-End Testing & Final Documentation
- Expand `backend/tests/` to test all Easy/Medium/Hard + legacy reactions individually, plus invalid images, OCR failures, invalid SMILES, unsupported reactions, and hybrid API contracts.
- Run live FastAPI + static HTTP server and verify the UI + 3D canvas in a headless/live browser check if available, or full API + JS syntax/DOM verification.
- Create/update all Part 16 documentation files (`README.md`, `docs/SYSTEM_ARCHITECTURE.md`, `docs/HYBRID_MODEL_ARCHITECTURE.md`, `docs/REACTION_LIBRARY.md`, `docs/MODEL_EVALUATION.md`, `docs/DEMO_TEST_REPORT.md`, `docs/IMPLEMENTATION_STATUS.md`, `docs/CHANGELOG.md`).
