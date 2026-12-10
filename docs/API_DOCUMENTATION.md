# ChemVision AI — API Documentation

Base URL (local development): `http://127.0.0.1:8000`  
Interactive OpenAPI docs: `/docs`

## Health & Model Status

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/health` | No | Checks database connectivity (`SELECT 1`). |
| `GET` | `/api/health` | No | Checks database connectivity and curated reaction count (`17`). |
| `GET` | `/api/models/status` | No | Returns EasyOCR status, EfficientNet-B0 held-out test metrics, SA-RxnDiagram detector metrics, and RDKit version. |

## Authentication & Profile

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/api/auth/signup` | No | Register user (`full_name`, `email`, `password >= 8`), returns HS256 JWT + `UserProfile`. |
| `POST` | `/api/auth/login` | No | Authenticate with `email` and `password`, returns JWT + `UserProfile`. |
| `GET` | `/api/profile` | Bearer | Current user profile. |
| `PUT` | `/api/profile` | Bearer | Update `full_name`, `field_of_study`, `institution`, `learning_focus`. |
| `GET` | `/api/profile/progress` | Bearer | Aggregated quiz attempts, average score, topic accuracy, flashcard stats, saved counts, `learning_streak_days`, and recent activity with IDs. |

## Hybrid Reaction Analysis & Vision

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/api/reaction/examples` | No | List curated reactions; optional `?difficulty=easy|medium|hard`. |
| `POST` | `/api/reaction/examples` | No | Filter curated reactions by JSON `{ "difficulty": ... }`. |
| `GET` | `/api/reaction/examples/{reaction_id}` | No | Full hybrid payload (3D, bond changes, Beginner/Detailed explanations) for a curated example. |
| `POST` | `/api/reaction/analyze` | Bearer | Resolve by `reaction_id`, `equation`, or `smiles`; optionally persist to history (`save_history: true`). |
| `POST` | `/api/reaction/predict` | Bearer | Resolve without saving to database history. |
| `POST` | `/api/reaction/validate` | No | 4-level chemistry validation (`molecular_validity`, `stoichiometric_balance`, `reaction_plausibility`, `mechanism_validation`) for SMILES lists or equations. |
| `POST` | `/api/reaction/visualize` | No | Generate RDKit 3D visualization payload from `reaction_id`, `equation`, or `smiles`. |
| `POST` | `/api/vision/upload` | Bearer | Validate uploaded PNG/JPG/WEBP (<=8 MB) and return EasyOCR extraction + condition parsing without saving history. |
| `POST` | `/api/vision/recognize` | Bearer | Full image pipeline (EasyOCR + Faster R-CNN localization + gated EfficientNet-B0 + curated KB + RDKit 3D) with optional `?save_history=true`. |
| `GET` | `/api/vision/samples` | No | Lists built-in allowlisted demo reaction images (`methane_combustion`, `ethene_hydrogenation`, `benzene_nitration`) for one-click upload testing. |
| `GET` | `/api/vision/samples/{sample_id}` | No | Streams the PNG bytes of an allowlisted demo reaction image (`404` for unknown IDs). |

## Saved Reactions (User-Scoped)

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/api/reactions` | Bearer | List current user's reaction history. |
| `POST` | `/api/reactions/upload` | Bearer | Upload reaction image, run hybrid pipeline, save to user's history. |
| `GET` | `/api/reactions/{id}` | Bearer | Get single reaction owned by current user (`404` if missing or owned by another user). |
| `POST` | `/api/reactions/{id}/reanalyze` | Bearer | Re-analyze saved reaction with user-edited equation (`USER_CORRECTED_INPUT`). |
| `GET` | `/api/reactions/{id}/image` | Bearer | Stream private uploaded image to owning user only (`Cache-Control: private, no-store`). |
| `DELETE` | `/api/reactions/{id}` | Bearer | Delete owned reaction record and its stored upload file. |

## Molecular Studio, Flashcards & Quizzes

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/api/studio/validate` | Bearer | Validate SMILES and return RDKit formula, MW, `properties` (exact mass, rings, HBD/HBA, rotatable bonds), `svg_2d`, and 3D coordinates. |
| `GET` | `/api/studio/search?q=` | Bearer | Search by SMILES (RDKit) or compound name (PubChem PUG REST). |
| `POST` | `/api/studio/molecules` | Bearer | Save validated molecule to user's collection (response includes RDKit `properties` and `svg_2d`). |
| `GET` | `/api/studio/molecules` | Bearer | List current user's saved molecules with persisted `visualization_data` and `properties`. |
| `GET` | `/api/flashcards` | Bearer | List flashcards with user review state (`?topic=`, `?difficulty=`, `?q=`, `?mode=all|revision`). |
| `POST` | `/api/flashcards/{id}/review` | Bearer | Record review (`known`, `learning`, `needs_revision`) and schedule next review. |
| `GET` | `/api/quizzes/questions` | Bearer | Fetch quiz questions without answer keys (`?topic=`, `?difficulty=`, `?limit=`). |
| `POST` | `/api/quizzes/submit` | Bearer | Server-side quiz grading & persistence; rejects duplicate question IDs or mismatched choice IDs (`422`). |
| `GET` | `/api/quizzes/attempts` | Bearer | List current user's recent quiz attempts. |
