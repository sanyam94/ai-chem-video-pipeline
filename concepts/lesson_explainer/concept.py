"""Phase 2. Full concept lessons — mostly diagrams/equations, character on-screen
only for hooks/transitions. Built from either a parsed manuscript (preferred) or
a fresh topic.

Both entry points call src/script_generator.py to turn the input into a Shot
list, then wrap it in a Concept (see concepts/base.py).
"""

from concepts.base import Concept, Engine, Shot
from src.script_generator import generate_shot_list

DEFAULT_MAX_SHOTS = 8


def _shots_from_dicts(raw_shots: list[dict]) -> list[Shot]:
    return [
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


def build(manuscript: dict, max_shots: int = DEFAULT_MAX_SHOTS) -> Concept:
    """Build a lesson_explainer Concept from src/manuscript_parser.py output."""
    raw_shots = generate_shot_list(manuscript, character=False, max_shots=max_shots)
    return Concept(
        name="lesson_explainer",
        engine=Engine.SHOT_LIST,
        topic=manuscript.get("deck_title"),
        shots=_shots_from_dicts(raw_shots),
    )


def build_from_topic(topic: str, grade_level: str, learning_objective: str,
                      max_shots: int = DEFAULT_MAX_SHOTS) -> Concept:
    source = {
        "topic": topic,
        "grade_level": grade_level,
        "learning_objective": learning_objective,
    }
    raw_shots = generate_shot_list(source, character=False, max_shots=max_shots)
    return Concept(
        name="lesson_explainer",
        engine=Engine.SHOT_LIST,
        topic=topic,
        grade_level=grade_level,
        learning_objective=learning_objective,
        shots=_shots_from_dicts(raw_shots),
    )
