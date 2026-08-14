"""
Database configuration.

Uses the DATABASE_URL environment variable when present (e.g. the Postgres
instance Render provides). Falls back to a local SQLite file so the app
still runs with zero configuration during local development.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./farmguard.db")

# Render (and most managed Postgres providers) hand out URLs starting with
# "postgres://", but SQLAlchemy 1.4+/2.x requires "postgresql://".
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    # Imported here (not at module top) to avoid circular imports with models.py
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
