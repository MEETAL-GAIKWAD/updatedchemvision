from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import get_settings


settings = get_settings()
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}

engine = create_engine(settings.database_url, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def ensure_schema_columns(target_engine=engine) -> None:
    """Safely add new nullable columns to existing SQLite/SQL tables without losing data."""
    inspector = inspect(target_engine)
    if "reactions" not in inspector.get_table_names():
        return
    existing = {col["name"] for col in inspector.get_columns("reactions")}
    additions = {
        "reaction_id": "VARCHAR(120)",
        "difficulty": "VARCHAR(40)",
        "prediction_source": "VARCHAR(80)",
    }
    with target_engine.begin() as conn:
        for col_name, col_type in additions.items():
            if col_name not in existing:
                conn.execute(text(f"ALTER TABLE reactions ADD COLUMN {col_name} {col_type}"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
