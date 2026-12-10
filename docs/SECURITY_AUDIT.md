# ChemVision AI — Security Audit

**Audit Date:** 2026-12-10

## Verified Controls

1. **Password Handling (`backend/app/core/security.py`)**:
   - Passwords hashed using `bcrypt` via `passlib.context.CryptContext`. Plaintext passwords are never stored or logged.
2. **Authentication & Authorization (`auth.py`, `security.py`)**:
   - HS256 JWT tokens with expiration (`ACCESS_TOKEN_EXPIRE_MINUTES`, default 1440 min).
   - `get_current_user` verifies token signature, subject ID, and `user.is_active`.
   - `UserCreate` and `ProfileUpdate` validate `full_name` non-whitespace length (`>= 2`).
3. **User Data Isolation**:
   - All `Reaction`, `SavedMolecule`, `FlashcardReview`, and `QuizAttempt` queries filter by `user_id == current_user.id`.
   - Cross-user `GET`, `POST /reanalyze`, `GET /image`, and `DELETE` on `/api/reactions/{id}` return `404` (verified by automated tests).
4. **File Upload Security (`backend/vision/image_validator.py`)**:
   - Restricts MIME types to `image/png`, `image/jpeg`, `image/webp`.
   - Enforces `MAX_UPLOAD_MB` (`8 MB`) during streaming read and rejects empty files.
   - Decodes and verifies actual image bytes via `PIL.Image.verify()`, rejecting spoofed text/corrupt files (`400`).
   - Generates random UUID filenames (`uuid4().hex + ext`) and guards download/delete paths with `(upload_root / Path(image_path).name).resolve()` parent checks against path traversal.
   - Public static `/uploads` mount is disabled; images are served exclusively through authenticated `/api/reactions/{id}/image` with `Cache-Control: private, no-store`.
5. **Production Configuration & Headers (`config.py`, `main.py`, `.env.example`)**:
   - `ENVIRONMENT=production` raises `ValueError` at startup if `JWT_SECRET_KEY` is still a placeholder or if `FRONTEND_ORIGINS` is empty, `"null"`, or non-HTTPS.
   - Response middleware sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, and `Referrer-Policy: strict-origin-when-cross-origin`.
   - `.env.example` contains placeholder values only; no real secrets are committed.
6. **SQL Injection Resistance**:
   - All database queries use SQLAlchemy 2.0 parameterized ORM statements; `ensure_schema_columns` iterates only over a static hardcoded column dictionary.

## Remaining Recommendations

- Add rate limiting (e.g. Nginx `limit_req_zone` or reverse-proxy WAF) on `/api/auth/login`, `/api/auth/signup`, and `/api/reactions/upload` in public production deployments.
- Periodically upgrade `python-jose` or migrate to `PyJWT` to eliminate Python 3.12 `datetime.utcnow()` deprecation warnings inside `jose/jwt.py`.
- Run `pip-audit` / `npm audit` in CI before each production release.
