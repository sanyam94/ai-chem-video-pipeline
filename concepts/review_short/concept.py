"""Phase 5. 30-60s exam-prep recap clips — one hook, one key formula/reaction,
one memorable visual. Short-form variant of the shot_list engine.
"""

from concepts.base import Concept, Engine, Shot
from src.script_generator import generate_shot_list

MAX_SHOTS = 4
TARGET_SECONDS = (30, 60)


def build(topic: str, grade_level: str) -> Concept:
    source = {"topic": topic, "grade_level": grade_level}
    raw_shots = generate_shot_list(source, character=False,
                                    max_shots=MAX_SHOTS, short_form=True)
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
        name="review_short",
        engine=Engine.SHOT_LIST,
        topic=topic,
        grade_level=grade_level,
        shots=shots,
    )
