"""Phase 3. Turns one shot's prompt + the registered character reference set into
a single keyframe image (via Flux/Replicate), which video_generator.py then
animates into a clip.

TODO:
  - generate_keyframe(shot_prompt: str, character_id: str, out_path: str) -> str
"""


def generate_keyframe(shot_prompt: str, character_id: str, out_path: str) -> str:
    raise NotImplementedError
