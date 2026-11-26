"""Phase 4. Stitches selected clips into the final video: captions, equation
call-outs, consistent branding from templates/template_spec.json.

Concatenates clips with ffmpeg-python (video track only for now — audio mixing
from src/voiceover.py lines in once that module is implemented) and burns in
one caption per clip, positioned/colored from the template spec. Word-level
caption highlighting (the template's "bold-highlight-current-word" style) needs
per-word timing data this pipeline doesn't produce yet, so captions render as
static per-clip text until that's available.
"""

import json
from pathlib import Path

import ffmpeg

# drawtext falls back to fontconfig when no fontfile is given, and fontconfig
# isn't set up on every machine (this one included) — point at a real font
# file directly so captions don't depend on that being configured.
_FONTFILE_CANDIDATES = [
    "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _default_fontfile() -> str | None:
    return next((c for c in _FONTFILE_CANDIDATES if Path(c).exists()), None)


def _escape_drawtext(text: str) -> str:
    # ffmpeg's drawtext filter treats \ : and ' as special — escape for literal text
    return text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def assemble(shot_clip_paths: list[str], captions: list[str],
             template_spec_path: str, out_path: str) -> str:
    if not shot_clip_paths:
        raise ValueError("assemble() needs at least one clip")
    if len(shot_clip_paths) != len(captions):
        raise ValueError(
            f"Got {len(shot_clip_paths)} clips but {len(captions)} captions — "
            "need exactly one caption per clip (use None/empty string for no caption)."
        )

    template = json.loads(Path(template_spec_path).read_text())
    caption_position = template.get("captions", {}).get("position", "bottom-center")
    text_color = template.get("colors", {}).get("secondary", "white")

    y_expr = "h-th-40" if "bottom" in caption_position else "40"
    x_expr = "(w-tw)/2" if "center" in caption_position else "40"
    fontfile = _default_fontfile()

    captioned_streams = []
    for clip_path, caption in zip(shot_clip_paths, captions):
        stream = ffmpeg.input(str(clip_path)).video
        if caption:
            drawtext_kwargs = dict(
                text=_escape_drawtext(caption),
                fontcolor=text_color,
                fontsize=48,
                x=x_expr,
                y=y_expr,
                box=1,
                boxcolor="black@0.5",
                boxborderw=10,
            )
            if fontfile:
                drawtext_kwargs["fontfile"] = fontfile
            stream = stream.filter("drawtext", **drawtext_kwargs)
        captioned_streams.append(stream)

    joined = ffmpeg.concat(*captioned_streams, v=1, a=0)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg.output(joined, str(out_path)).overwrite_output().run(quiet=True)
    return str(out_path)
