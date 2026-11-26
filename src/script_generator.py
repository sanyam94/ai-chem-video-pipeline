"""Phase 2/3. The 'director' — turns either a parsed manuscript (from
manuscript_parser.py) or a raw topic into a Shot list (see concepts/base.py),
by prompting Claude and parsing its JSON response.

Usage:
    from src.manuscript_parser import parse_manuscript
    from src.script_generator import generate_shot_list

    lesson = parse_manuscript("assets/manuscripts/RS_nomenclature.pptx")
    shots = generate_shot_list(lesson, character=True, max_shots=6)

Requires ANTHROPIC_API_KEY to be set (in .env, loaded via python-dotenv or your
shell environment) — this file only builds the client lazily so importing it
doesn't fail if the key isn't set yet (useful for testing the JSON-parsing
logic without burning API calls).
"""

import json
import os

import anthropic

MODEL = "claude-sonnet-4-5"  # swap freely; see README for other options
MAX_TOKENS = 4096

SHOT_LIST_SYSTEM_PROMPT = """\
You are a chemistry video director helping turn a real college lecture into a \
short educational video script. You will be given the actual content of one of \
the instructor's own slide decks (titles, bullet points, and how many chemical \
diagrams/equations were pasted into each slide). Your job is to condense this \
into a shot list for a short video (aim for the number of shots requested), \
preserving the instructor's own explanation order and terminology rather than \
inventing a new one.

Each shot must have:
- "script_line": what the narrator (the instructor's character) says, in her \
voice/style, plain and clear, not textbook-dry
- "visual_type": one of "character" (the instructor on screen explaining),
  "molecule_diagram" (a structure/equation needs to be shown — these should be \
regenerated precisely with RDKit/ChemDraw-style rendering, NOT AI image \
generation, since chemical accuracy matters), or "equation_overlay" (text/rule \
displayed as on-screen text over the character)
- "prompt": a detailed generation prompt for this shot (for whichever tool will \
render it)
- "on_screen_text": short on-screen text/equation for this shot, or null
- "audio_cue": mood/pacing note (e.g. "curious, unhurried", "brisk recap"), or null

Respond with ONLY a JSON array of shot objects — no prose, no markdown code \
fences, nothing before or after the array.\
"""


def _client() -> "anthropic.Anthropic":
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Add it to your .env file "
            "(see .env.example) before calling generate_shot_list()."
        )
    return anthropic.Anthropic(api_key=api_key)


def _summarize_manuscript(source: dict) -> str:
    """Turn a manuscript_parser.py output dict into a compact text block for
    the prompt — full slide-by-slide detail, since that's what lets Claude
    preserve her actual teaching order instead of inventing one.
    """
    lines = [
        f"Deck title: {source.get('deck_title')}",
        f"Instructor: {source.get('instructor')}",
        f"Total slides: {source.get('total_slides')}",
        "",
        "Slides:",
    ]
    for slide in source.get("slides", []):
        title = slide.get("title") or "(no title)"
        bullets = "; ".join(slide.get("bullets", []))
        diagrams = slide.get("embedded_diagram_count", 0)
        lines.append(
            f"- Slide {slide['slide_number']}: {title} | {bullets}"
            + (f" | [{diagrams} pasted chemical diagram(s)/equation(s)]" if diagrams else "")
        )
    return "\n".join(lines)


def _summarize_topic(source: dict) -> str:
    parts = [f"Topic: {source.get('topic')}"]
    if source.get("grade_level"):
        parts.append(f"Level: {source['grade_level']}")
    if source.get("learning_objective"):
        parts.append(f"Learning objective: {source['learning_objective']}")
    return "\n".join(parts)


def generate_shot_list(source: dict, character: bool = False,
                        max_shots: int = 8, short_form: bool = False) -> list[dict]:
    is_manuscript = "slides" in source
    content_block = _summarize_manuscript(source) if is_manuscript else _summarize_topic(source)

    length_note = (
        f"Keep it to {min(max_shots, 4)} shots max, 30-60 seconds total (short-form recap)."
        if short_form else
        f"Aim for around {max_shots} shots, whatever best fits the material without padding."
    )
    character_note = (
        "The instructor's character should appear on screen for at least the "
        "opening and closing shots, and any shot introducing a new rule."
        if character else
        "This is a diagram/equation-led explainer — the character does not need "
        "to appear in every shot."
    )

    user_message = (
        f"{content_block}\n\n"
        f"{length_note}\n{character_note}\n\n"
        "Produce the shot list now, as a JSON array only."
    )

    response = _client().messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SHOT_LIST_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw_text = "".join(block.text for block in response.content if block.type == "text")
    return _parse_shot_list_json(raw_text, max_shots=max_shots)


def _parse_shot_list_json(raw_text: str, max_shots: int) -> list[dict]:
    """Robust-ish JSON extraction: strips markdown code fences if the model
    added them despite instructions, then validates required keys.
    """
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

    try:
        shots = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Model did not return valid JSON. Raw response:\n{raw_text[:500]}"
        ) from e

    if not isinstance(shots, list):
        raise ValueError(f"Expected a JSON array of shots, got: {type(shots)}")

    required_keys = {"script_line", "visual_type", "prompt"}
    for i, shot in enumerate(shots):
        missing = required_keys - shot.keys()
        if missing:
            raise ValueError(f"Shot {i} is missing required keys: {missing}")
        shot.setdefault("on_screen_text", None)
        shot.setdefault("audio_cue", None)
        shot["index"] = i + 1

    return shots[:max_shots]


if __name__ == "__main__":
    import sys

    from src.manuscript_parser import parse_manuscript

    lesson = parse_manuscript(sys.argv[1])
    shots = generate_shot_list(lesson, character=True, max_shots=6)
    print(json.dumps(shots, indent=2, ensure_ascii=False))
