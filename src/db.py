"""SQLite-backed storage at data/pipeline.db. Kept deliberately simple
(sqlalchemy core, not a full ORM) since this is a single-user pipeline.

Tables: characters, topics, shots, posts (see column comments below).
"""

from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import (
    Column, DateTime, Integer, MetaData, String, Table, create_engine,
)

DB_PATH = Path(__file__).parent.parent / "data" / "pipeline.db"

metadata = MetaData()

characters = Table(
    "characters", metadata,
    Column("id", String, primary_key=True),
    Column("name", String, nullable=False),
    Column("reference_photo_dir", String, nullable=False),
    Column("voice_id", String, nullable=True),
    Column("created_at", DateTime, nullable=False),
)

topics = Table(
    "topics", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("source", String, nullable=False),  # manuscript path or "manual"
    Column("grade_level", String, nullable=True),
    Column("learning_objective", String, nullable=True),
    Column("concept", String, nullable=False),
    Column("status", String, nullable=False, default="draft"),
    Column("created_at", DateTime, nullable=False),
)

shots = Table(
    "shots", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("topic_id", Integer, nullable=False),
    Column("shot_index", Integer, nullable=False),
    Column("script_line", String, nullable=False),
    Column("visual_type", String, nullable=False),
    Column("prompt", String, nullable=False),
    Column("selected_variant_path", String, nullable=True),
    Column("accuracy_status", String, nullable=False, default="pending"),
)

posts = Table(
    "posts", metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("topic_id", Integer, nullable=False),
    Column("platform", String, nullable=False),
    Column("external_id", String, nullable=True),
    Column("posted_at", DateTime, nullable=True),
)

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        _engine = create_engine(f"sqlite:///{DB_PATH}")
    return _engine


def init_db() -> None:
    metadata.create_all(get_engine())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
