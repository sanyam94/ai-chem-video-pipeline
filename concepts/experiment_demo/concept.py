"""Phase 3. Mom's character performing/narrating a demo at a virtual lab bench.
Needs the character library so she's visually consistent across every shot and
every episode — this is the concept that depends on src/character_library.py.

Each shot's prompt gets turned into an actual keyframe (src/keyframe_generator.py)
and clip (src/video_generator.py) later in the pipeline, against the character's
reference image set — build() itself just produces the shot list and confirms
the character is registered.
"""

from concepts.base import Concept, Engine, Shot
from src.character_library import get_character
from src.script_generator import generate_shot_list

SEED_CHARACTER_ID = "mom"
DEFAULT_MAX_SHOTS = 8


def build(topic: str, grade_level: str, learning_objective: str,
          character_id: str = SEED_CHARACTER_ID,
          max_shots: int = DEFAULT_MAX_SHOTS) -> Concept:
    get_character(character_id)  # raises KeyError if not registered yet

    source = {
        "topic": topic,
        "grade_level": grade_level,
        "learning_objective": learning_objective,
    }
    raw_shots = generate_shot_list(source, character=True, max_shots=max_shots)
    shots = [
        Shot(
            index=s["index"],
            script_line=s["script_line"],
            visual_type=s["visual_type"],
            prompt=s["prompt"],
            on_screen_text=s.get("on_screen_text"),
            audio_cue=s.get("audio_cue"),
        )
        for s in raw_shots
    ]

    return Concept(
        name="experiment_demo",
        engine=Engine.CHARACTER_SCENE,
        topic=topic,
        grade_level=grade_level,
        learning_objective=learning_objective,
        seed_character_id=character_id,
        shots=shots,
    )
