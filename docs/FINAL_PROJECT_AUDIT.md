# ChemVision AI — Project Audit

Audit updated: 2026-11-10. This audit is based on the existing project/source audit, the backend and frontend paths relevant to reaction recognition and visualization, the saved classifier evaluation, and the smoke suite. The full dataset findings are in `ML_MODEL_AUDIT.md` and `dataset_report.json`.

## Architecture

- Static HTML/CSS and vanilla JavaScript pages call a FastAPI backend.
- FastAPI uses SQLAlchemy, Pydantic, JWT authentication, and SQLite by default, with PostgreSQL configuration support.
- Reaction uploads pass through image validation, OpenCV preprocessing, EasyOCR, equation parsing, and a six-entry known-reaction registry.
- RDKit builds molecular metadata and conformers from registry SMILES; Three.js renders molecule structures and an educational reaction-stage animation.
- EfficientNet-B0 is an optional experimental image classifier. It is not an equation OCR or product prediction model.
- The application also includes a molecular studio, PubChem lookup, flashcards, quizzes, profile progress, and theme persistence.

## Feature status

| Feature | Status | Audit finding |
|---|---|---|
| Authentication and user profiles | Implemented; smoke-tested | JWT auth, password hashing, and user-scoped profile routes exist. Production secrets/origins still require deployment configuration. |
| Dashboard and reaction uploads | Implemented; partially verified | Upload ownership and image-byte validation exist. Browser workflow and mobile behavior need broader verification. |
| OCR and reaction recognition | Partial / experimental | EasyOCR text extraction and parsing exist, but OCR has no representative accuracy benchmark. Only a small known-reaction registry can yield molecular visualization. |
| Image reaction classifier | Experimental; unsuitable for identification | Saved full-manifest evaluation is 1/54 top-1; 34% of canonical test labels occur in the class map. The current split is unsuitable for valid model selection. No retraining claim is made. |
| Molecular structure generation | Implemented for supported registry structures | RDKit conformer generation is used; failed/unsupported structures do not receive fabricated coordinates. |
| Reaction visualization | Implemented; educational | Three.js displays registry reactants/products and stage animation. It is not molecular dynamics. The viewer now surfaces reactant/product names and an arrow, and the information card shows the equation. |
| Molecular Studio and PubChem | Implemented; partial scope | Search, SMILES validation, saving, metadata, and 3D generation exist. Ambiguous-result selection, sketching, and full export are absent. |
| Flashcards and quizzes | Implemented; smoke-tested | Reviews persist; quizzes are server-scored and attempts are stored. Review timing is simple; broad browser coverage is absent. |
| Profile progress and theme | Implemented; partially verified | Aggregates and preference persistence exist. Streak/study-time metrics are not measured. |
| Database evolution | Partial | SQLAlchemy models exist, but `create_all()` does not migrate existing schemas; no Alembic migration history is present. |
| Automated quality checks | Partial | Backend smoke suite covers core persistence, auth, RDKit, and dataset manifests. Browser and OCR evaluation coverage remains limited. |

## Critical limitations and risks

1. The image dataset contains 221 annotated images across 89 raw category labels. Validation/test contain labels absent from training, and source-document overlap across splits makes the split unsuitable for credible generalization claims.
2. The classifier predicts image classes; it does not read equations, validate chemistry, predict products, or identify molecular graphs. Its inference is now excluded from live reaction identification because the saved evaluation is poor.
3. Equation OCR is not calibrated. Exact matches to the six-entry registry can support simple educational examples, but OCR output and alias-only matches still require user review.
4. The 3D view uses generated conformers for registry structures. Its animation communicates stages for learning and does not calculate a reaction mechanism or simulate molecular dynamics.
5. End-to-end browser coverage, mobile responsiveness, deployment, backups, and schema migration workflows remain incomplete.

## Applied recognition and visualization improvements (2026-11-10)

- A parseable equation must exactly match registry species and stoichiometric coefficients. A filename alias cannot override a conflicting or unbalanced equation.
- The low-performing classifier is no longer called by the live upload pipeline.
- The molecular viewport includes reactant/product name labels separated by a visible reaction arrow.
- The information section displays the recognized equation with formatted subscripts and arrow notation.
- Regression coverage was added for a simple balanced combustion equation and for rejecting an unbalanced equation despite a matching filename.

## Recommended next phases

1. Build a reviewed, licensed equation-image set with source-document IDs and verified transcriptions; split by source before model training.
2. Measure OCR exact-equation accuracy, formula validity, balance accuracy, confidence calibration, and runtime on a held-out source-grouped test set.
3. Expand supported equations through chemistry-aware formula parsing and atom/charge conservation checks; retain explicit uncertainty for unsupported cases.
4. Complete browser workflows for upload → review → visualization, including responsive layouts and accessibility checks.
5. Add migrations and targeted route/OCR tests before changing persisted schemas or claiming broader reliability.

## Verification in this update

- `backend/.venv/Scripts/python.exe -m unittest discover -s tests -v`: 4 tests passed using the suite's temporary SQLite database.
- `node --check js/visualizer-page.js`: passed.
- Python bytecode compilation for `reaction_processor.py`: passed.
- No model training was run; the supplied dataset split remains unsuitable, so no accuracy improvement is claimed for EfficientNet-B0.

## Follow-up verification (2026-11-10)

- Fixed a persistence contract bug: classifier metadata was being passed as extra keyword arguments to the SQLAlchemy `Reaction` constructor. Recognized uploads now save and return the stored 3D visualization payload.
- Added an API regression check that uploads a valid image with recognized methane-combustion output, reads it back by reaction ID, and confirms the RDKit visualization data persisted.
- Added `theme-polish.css` dark-mode overrides for high-contrast filled actions, upload drop zones, form controls, modal surfaces, and focus states; added a saved-theme toggle to the sign-in/sign-up page.
- EasyOCR evaluation is documented in `OCR_EVALUATION.md`. Accuracy, precision, and recall are explicitly reported as unavailable because the existing images have class labels but no equation transcription ground truth.
- Backend smoke suite now passes 5 tests. JavaScript and HTML/CSS were source-checked; no full browser/device matrix was run in this update.
