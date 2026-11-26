"""Phase 3. Keeps Mom's character consistent across every shot/episode.

Reference photos live in assets/characters/mom/. This module registers them as
a character record in data/pipeline.db so every other module (keyframe_generator,
video_generator) points at the same identity and the same photo set.

Generating an actual Flux/Replicate reference-set or fine-tune job from these
photos is a separate step (needs Replicate credits) — this module only tracks
which photos belong to which character.
"""

import re
from pathlib import Path

from sqlalchemy import select

from src.db import characters, get_engine, init_db, utcnow

CHARACTERS_DIR = Path(__file__).parent.parent / "assets" / "characters"
_MIN_PHOTOS = 8
_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")
    if not slug:
        raise ValueError(f"Can't derive a character id from name: {name!r}")
    return slug


def register_character(name: str, photo_dir: str | Path) -> str:
    photo_dir = Path(photo_dir)
    photos = sorted(p for p in photo_dir.glob("*.*") if p.suffix.lower() in _IMAGE_EXTENSIONS)
    if len(photos) < _MIN_PHOTOS:
        raise ValueError(
            f"Only {len(photos)} usable photo(s) found in {photo_dir} — need at "
            f"least {_MIN_PHOTOS} (see README: 8-15 photos, varied angles, good lighting)."
        )

    character_id = _slugify(name)
    init_db()
    engine = get_engine()
    with engine.begin() as conn:
        existing = conn.execute(
            select(characters.c.id).where(characters.c.id == character_id)
        ).first()
        if existing:
            conn.execute(
                characters.update()
                .where(characters.c.id == character_id)
                .values(name=name, reference_photo_dir=str(photo_dir))
            )
        else:
            conn.execute(
                characters.insert().values(
                    id=character_id,
                    name=name,
                    reference_photo_dir=str(photo_dir),
                    voice_id=None,
                    created_at=utcnow(),
                )
            )
    return character_id


def get_character(character_id: str) -> dict:
    init_db()
    engine = get_engine()
    with engine.begin() as conn:
        row = conn.execute(
            select(characters).where(characters.c.id == character_id)
        ).mappings().first()

    if row is None:
        raise KeyError(f"No character registered with id {character_id!r}")

    photo_dir = Path(row["reference_photo_dir"])
    reference_image_paths = sorted(
        str(p) for p in photo_dir.glob("*.*") if p.suffix.lower() in _IMAGE_EXTENSIONS
    )

    return {
        "id": row["id"],
        "name": row["name"],
        "reference_photo_dir": str(photo_dir),
        "reference_image_paths": reference_image_paths,
        "voice_id": row["voice_id"],
        "created_at": row["created_at"],
    }
