from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.core.config import get_settings
from app.database import Base, SessionLocal, engine, ensure_schema_columns
from app.routes import auth, flashcards, profile, quizzes, reaction_hybrid, reactions, studio
from app.services.learning_content import seed_learning_content


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ALLOWED_FRONTEND_FILES = {
    "home.html",
    "signup.html",
    "dashboard.html",
    "visualizer.html",
    "studio.html",
    "flashcards.html",
    "quiz.html",
    "profile.html",
    "app.css",
    "theme-polish.css",
}


settings = get_settings()
settings.upload_dir.mkdir(parents=True, exist_ok=True)
Base.metadata.create_all(bind=engine)
ensure_schema_columns(engine)
with SessionLocal() as seed_db:
    seed_learning_content(seed_db)

app = FastAPI(title="ChemVision AI API", version="0.1.0")

# Allow all origins in local development so the frontend can be opened
# directly as a file:// URL or from any local HTTP server port.
# In production set FRONTEND_ORIGINS explicitly via the .env file.
_origins = settings.frontend_origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_origin_regex=(
        r"^(https?://localhost(:\d+)?|https?://127\.0\.0\.1(:\d+)?)$"
        if settings.environment != "production" else None
    ),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(reactions.router)
app.include_router(reaction_hybrid.router)
app.include_router(studio.router)
app.include_router(flashcards.router)
app.include_router(quizzes.router)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


@app.get("/health")
def health_check():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ok", "database": "available"}


# Serve static frontend assets safely for single-origin deployments (e.g., Render / Docker)
_js_dir = PROJECT_ROOT / "js"
if _js_dir.is_dir():
    app.mount("/js", StaticFiles(directory=str(_js_dir)), name="frontend-js")


@app.get("/", include_in_schema=False)
def serve_root():
    home_file = PROJECT_ROOT / "home.html"
    if home_file.is_file():
        return RedirectResponse(url="/home.html")
    return {"status": "ok", "service": "ChemVision AI API"}


@app.get("/{filename}", include_in_schema=False)
def serve_frontend_file(filename: str):
    if filename not in ALLOWED_FRONTEND_FILES:
        raise HTTPException(status_code=404, detail="Not found")
    target = PROJECT_ROOT / filename
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    return FileResponse(target)
