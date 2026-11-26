"""Phase 3. Animates a keyframe image into a short clip (image-to-video), and
also handles plain text-to-video generation for non-character shots if needed.

TODO:
  - image_to_video(keyframe_path: str, motion_prompt: str, out_path: str, variants: int = 3) -> list[str]
  - text_to_video(prompt: str, out_path: str, variants: int = 3) -> list[str]
"""


def image_to_video(keyframe_path: str, motion_prompt: str, out_path: str, variants: int = 3) -> list[str]:
    raise NotImplementedError


def text_to_video(prompt: str, out_path: str, variants: int = 3) -> list[str]:
    raise NotImplementedError
