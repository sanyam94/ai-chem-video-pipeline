"""Phase 2. Turns one of Mom's real PPT decks (or note files) into a structured
lesson dict that script_generator.py can turn into a shot list — preserving her
existing explanation order instead of inventing a new one.

Built and tested against a real deck (R-S nomenclature.pptx, 21 slides) rather
than guessed from scratch, so the placeholder-type handling below reflects how
her decks are actually built in PowerPoint/Google Slides (title + object
placeholders, date/slide-number placeholders to ignore, and embedded OLE
objects for pasted chemical structures/equations).

Usage:
    lesson = parse_manuscript("assets/manuscripts/RS_nomenclature.pptx")
    # -> {"source_file": ..., "deck_title": ..., "instructor": ...,
    #     "slides": [{"slide_number", "title", "bullets", "image_count",
    #                  "embedded_diagram_count"}, ...]}
"""

from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

# Placeholder types that are metadata, not lesson content
_EXCLUDE_PLACEHOLDER_TYPES = {"DATE", "SLIDE_NUMBER", "FOOTER"}
_TITLE_PLACEHOLDER_TYPES = {"TITLE", "CENTER_TITLE", "SUBTITLE"}


def parse_manuscript(path: str | Path) -> dict:
    path = Path(path)
    if path.suffix == ".pptx":
        return _parse_pptx(path)
    elif path.suffix == ".docx":
        return _parse_docx(path)
    elif path.suffix == ".pdf":
        return _parse_pdf(path)
    raise ValueError(f"Unsupported manuscript type: {path.suffix}")


def _placeholder_type_name(shape) -> str:
    # str(shape.placeholder_format.type) looks like "TITLE (1)" — strip the "(n)"
    return str(shape.placeholder_format.type).split(" (")[0]


def _parse_pptx(path: Path) -> dict:
    prs = Presentation(str(path))
    slides_out = []

    for i, slide in enumerate(prs.slides):
        title = None
        bullets: list[str] = []
        image_count = 0
        embedded_diagram_count = 0  # embedded OLE objects: usually ChemDraw
                                      # structures/equations pasted into the slide

        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                image_count += 1
                continue
            if shape.shape_type == MSO_SHAPE_TYPE.EMBEDDED_OLE_OBJECT:
                embedded_diagram_count += 1
                continue

            if shape.is_placeholder:
                ph_type = _placeholder_type_name(shape)
                if ph_type in _EXCLUDE_PLACEHOLDER_TYPES:
                    continue
                if not shape.has_text_frame:
                    continue
                text = shape.text_frame.text.strip()
                if not text:
                    continue
                if ph_type in _TITLE_PLACEHOLDER_TYPES and title is None:
                    title = text
                else:
                    bullets.extend(line.strip() for line in text.split("\n") if line.strip())
            elif shape.has_text_frame:
                text = shape.text_frame.text.strip()
                if text:
                    bullets.append(text)

        slides_out.append({
            "slide_number": i + 1,
            "title": title,
            "bullets": bullets,
            "image_count": image_count,
            "embedded_diagram_count": embedded_diagram_count,
        })

    # First slide is almost always the deck title (title placeholder) + instructor
    # name (subtitle/first bullet) in her decks
    deck_title = path.stem
    instructor = None
    if slides_out:
        first = slides_out[0]
        deck_title = first["title"] or (first["bullets"][0] if first["bullets"] else path.stem)
        if first["bullets"]:
            instructor = first["bullets"][0]

    return {
        "source_file": str(path),
        "deck_title": deck_title,
        "instructor": instructor,
        "slides": slides_out,
        "total_slides": len(slides_out),
        "total_embedded_diagrams": sum(s["embedded_diagram_count"] for s in slides_out),
    }


def _parse_docx(path: Path) -> dict:
    # TODO: use python-docx for lecture notes in Word form. Not yet needed —
    # all of Mom's real source material so far is .pptx.
    raise NotImplementedError


def _parse_pdf(path: Path) -> dict:
    # TODO: use pypdf for scanned/exported notes.
    raise NotImplementedError


if __name__ == "__main__":
    import json
    import sys

    result = parse_manuscript(sys.argv[1])
    print(json.dumps(result, indent=2, ensure_ascii=False))
