"""Phase 1/2. Wraps ElevenLabs for Mom's cloned voice.

TODO:
  - clone_voice(sample_paths: list[str], name="mom") -> voice_id
    One-time setup: feed a handful of clean audio samples of Mom speaking
    (with her consent) to create a reusable voice_id.
  - synthesize(text: str, voice_id: str, out_path: str) -> str
    Used per-shot to generate the voiceover line for that shot's script_line.
"""

import os


def clone_voice(sample_paths: list[str], name: str = "mom") -> str:
    raise NotImplementedError


def synthesize(text: str, voice_id: str, out_path: str) -> str:
    raise NotImplementedError
