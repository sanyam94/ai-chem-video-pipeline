# AI Chemistry Video Pipeline

Automated pipeline for producing chemistry education videos featuring a consistent
animated character (Mom), scripted from her real PPT decks / lecture notes.

Full plan (concepts, schedule, tool stack, sign-off workflow):
https://app.clickup.com/90161641108/v/dc/2kz0uxmm-656/2kz0uxmm-116

Build tracker (Phase 1–7 tasks):
https://app.clickup.com/90161641108/v/l/li/901615947241

## Status

🚧 **Phase 1 scaffold** — repo structure + stubs only. Nothing is wired up yet.
See the ClickUp board above for what's next.

## Quick start

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then fill in your API keys
```

Then open this folder in VS Code and start with `src/manuscript_parser.py`
(Phase 1/2 — turning a real PPT into a structured lesson) or
`src/character_library.py` (Phase 3 — turning Mom's photos into a reference set).

## Repo map

```
concepts/            # pluggable "what kind of video" definitions
  lesson_explainer/   # full concept lessons (shot_list engine)
  experiment_demo/     # Mom's character doing a demo (character_scene engine)
  review_short/        # 30-60s recap clips
src/                  # the actual pipeline logic (one module per pipeline stage)
assets/
  characters/mom/      # <- put her reference photos here
  manuscripts/          # <- put her PPTs / notes here
  backgrounds/
templates/
  template_spec.json    # locked-in brand look (colors, fonts, intro/outro)
output/               # generated shots/frames/clips/final videos land here
data/
  pipeline.db           # SQLite: characters, shots, topics, posts (created on first run)
```

## Before you run anything with real data

Mom's photos and lecture material are personal data — keep `assets/` and `data/`
out of version control (already covered by `.gitignore`) and don't push this repo
to a public GitHub repo without checking what's inside first.
