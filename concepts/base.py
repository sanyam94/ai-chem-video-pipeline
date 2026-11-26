"""Shared schema that every concept (lesson_explainer, experiment_demo, review_short)
implements. Keeping this generic is what let the original pipeline this was adapted
from run three very different video styles through one engine.
"""

from dataclasses import dataclass, field
from enum import Enum


class Engine(str, Enum):
    SHOT_LIST = "shot_list"           # text/diagram driven, no persistent character needed
    CHARACTER_SCENE = "character_scene"  # needs the character library (Mom)


@dataclass
class Shot:
    index: int
    script_line: str
    visual_type: str          # "character" | "molecule_diagram" | "equation_overlay"
    prompt: str               # detailed generation prompt for this shot
    on_screen_text: str | None = None
    audio_cue: str | None = None


@dataclass
class Concept:
    """One 'kind of video'. A concrete concept module (see lesson_explainer/,
    experiment_demo/, review_short/) builds one of these from a topic or a parsed
    manuscript, and hands it to the matching engine in src/engines/.
    """
    name: str
    engine: Engine
    topic: str
    grade_level: str | None = None
    learning_objective: str | None = None
    shots: list[Shot] = field(default_factory=list)
    seed_character_id: str | None = None   # set for character_scene concepts (Mom)
    style_lock: dict | None = None          # brand template applied to every shot
