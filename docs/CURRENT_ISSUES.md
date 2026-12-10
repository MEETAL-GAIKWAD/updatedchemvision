# ChemVision AI — Current Issues & Root Cause Analysis

## 1. Why Current Model Predictions Are Failing

1. **Severe Dataset Split Disjointness (`CHEMVISION.v7i.coco`)**:
   - Training has 153 images across 32 canonical classes (3–6 images per class).
   - Validation has 14 images, of which **8 images (4 classes)** do not appear in training at all.
   - Test has 54 images, of which **33 images (31 classes)** do not appear in training (`class_map_coverage = 34.04%`).
   - Result: Even a theoretically perfect classifier on training classes cannot exceed ~39% test accuracy, and `training_log.json` confirms `best_val_acc = 0.0` across all 40 epochs.
2. **Task Mismatch (Image Classification vs. Equation/Structure Recognition)**:
   - EfficientNet-B0 only predicts a single reaction category name from 224×224 pixels; it cannot read equations, parse SMILES, identify reactants/products, or verify stoichiometry.
   - Furthermore, the live upload pipeline (`reaction_processor.py`) currently ignores the ML classifier completely and does not expose model predictions, confidence, or prediction provenance (`MODEL_PREDICTION` vs `CURATED_REACTION_MATCH`).
3. **SA-RxnDiagram Detector Not Connected**:
   - The Faster R-CNN diagram detector (`backend/models/sa_rxndiagram_detector/best_model.pth`) can localize `structure` vs `text` regions in reaction diagrams, but has no backend service integration.
4. **EasyOCR Pipeline Limitations**:
   - EasyOCR logic lives inside a monolithic `reaction_processor.py` with no dedicated condition/reagent/catalyst/solvent/temperature parser (`condition_parser.py`, `reaction_text_extractor.py`).
   - Users cannot review or edit uncertain OCR extractions directly in the UI to re-resolve a reaction.
   - No direct text or SMILES reaction input path exists on the dashboard—only image upload.

## 2. Why 3D Molecular Visualizations Fail or Disappoint

1. **Ionic / Zero-Bond Species Rejected by Frontend Guard (Critical Bug)**:
   - Verified directly via RDKit execution on `COMMON_REACTIONS`:
     `Acid–Base Neutralization` produces `ClNa` (`[Na+].[Cl-]`) with **2 atoms and 0 covalent bonds**.
   - In `js/visualizer-page.js` (line 289):
     `allMolecules.every((mol) => list(mol.atoms).length > 0 && list(mol.bonds).length > 0)`
     requires every molecule to have `bonds.length > 0`. This causes valid ionic reactions like `HCl + NaOH -> NaCl + H2O` to fail silently into the `"No verified 3D structure is available"` fallback!
2. **No ETKDG Explicit Usage / Ionic Separation Handling**:
   - `molecule_service.py` calls `AllChem.EmbedMolecule(mol_h, randomSeed=0xC0FFEE)` without `AllChem.ETKDGv3()` parameters, and multi-fragment ionic SMILES like `[Na+].[OH-]` or `[Na+].[Cl-]` embed two disconnected fragments in one molecule box rather than preserving clean fragment/ion metadata.
3. **Hard-Coded Stage Layout & Non-Interactive 3D Animation**:
   - `visualizer-page.js` only moves reactant groups left-to-center and fades product groups in (`animStage 0..2`).
   - It does **not** highlight reacting atoms, does **not** identify broken vs formed vs order-changed bonds, does **not** support atom click/selection inspection, does **not** sync animation speed (`speedBtn` only updates `speed` in inline script without affecting `ANIM_SPEED` in `visualizer-page.js`!), and has no Previous/Next step synchronization with the 3D viewport!
   - `visualizer-page.js` has no `space-filling` / `stick` / `ball-and-stick` style switcher and uses a static 3-element legend (`C`, `O`, `H`) even when `N`, `Cl`, `Na`, `Br`, `S`, `F` are present.
4. **Missing Reaction Difficulty Tiers & Demonstration Mode**:
   - The prompt requires curated, scientifically validated **Easy** (Hydrogen combustion, Acid-base neutralization, Ethene hydrogenation), **Medium** (Fischer esterification, SN2 nucleophilic substitution, Ethanol oxidation to ethanal), and **Hard** (Diels-Alder cycloaddition, Aldol condensation, Benzene nitration) demonstrations selectable directly in the frontend.
   - Currently:
     - `SN2 nucleophilic substitution`, `Ethanol oxidation to ethanal`, `Diels-Alder reaction`, `Aldol condensation`, and `Benzene nitration` are **missing** from `COMMON_REACTIONS`.
     - There is no difficulty selector (`Easy` / `Medium` / `Hard`) on the dashboard or visualizer.
     - There is no generic reaction transformation engine comparing reactant/product bond orders, broken bonds, formed bonds, and participating atoms.
     - There is no Beginner vs. Detailed educational explanation toggle.

## 3. API & Schema Gaps

- Missing dedicated endpoints requested in the hybrid specification:
  - `POST /api/reaction/analyze` (text / SMILES / reaction ID / OCR correction)
  - `POST /api/reaction/predict`
  - `POST /api/reaction/validate`
  - `POST /api/reaction/visualize`
  - `GET /api/reaction/examples` & `GET /api/reaction/examples/{reaction_id}`
  - `POST /api/vision/upload` & `POST /api/vision/recognize`
  - `GET /api/models/status` & `GET /api/health`
- Existing `Reaction` table lacks `reaction_id` (curated key), `difficulty`, `prediction_source`, `model_prediction`, `model_confidence`, `bond_changes`, `explanation_levels`, and `reagents`/`solvents` metadata. Adding these safely via non-destructive SQLite `ALTER TABLE` migration will preserve all 17 users and 48 reactions in `backend/app.db`.
