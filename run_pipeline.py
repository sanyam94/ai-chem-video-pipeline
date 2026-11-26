#!/usr/bin/env python3
"""CLI entry point.

Usage (once the stubs are implemented):
    python run_pipeline.py --concept lesson_explainer --manuscript assets/manuscripts/collision_theory.pptx
    python run_pipeline.py --concept experiment_demo --topic "titration basics" --grade-level "Grade 11"
    python run_pipeline.py --concept review_short --topic "balancing equations recap"

Right now this only validates arguments and shows what *would* run — the actual
stage-by-stage logic (script -> generation -> accuracy review -> assembly ->
notify -> post) lives in concepts/*/concept.py and src/*.py, and gets wired up
here as each phase in the ClickUp board is completed.
"""

import argparse
import json
import sys

from dotenv import load_dotenv

from concepts.loader import available_concepts, load_concept_module

load_dotenv()


def main():
    parser = argparse.ArgumentParser(description="AI Chemistry Video Pipeline")
    parser.add_argument("--concept", required=True, choices=available_concepts())
    parser.add_argument("--topic", help="Topic, if not starting from a manuscript")
    parser.add_argument("--grade-level", default=None)
    parser.add_argument("--learning-objective", default=None)
    parser.add_argument("--manuscript", help="Path to a PPT/DOCX/PDF to parse instead of --topic")
    parser.add_argument("--max-shots", type=int, default=8)
    args = parser.parse_args()

    print(f"[run_pipeline] concept={args.concept}")
    concept_module = load_concept_module(args.concept)

    if args.concept == "lesson_explainer":
        if args.manuscript:
            from src.manuscript_parser import parse_manuscript
            print(f"[run_pipeline] parsing manuscript: {args.manuscript}")
            manuscript = parse_manuscript(args.manuscript)
            print(f"[run_pipeline] parsed '{manuscript['deck_title']}' "
                  f"({manuscript['total_slides']} slides, "
                  f"{manuscript['total_embedded_diagrams']} embedded diagrams)")
            print("[run_pipeline] generating shot list via Claude...")
            concept = concept_module.build(manuscript, max_shots=args.max_shots)
        elif args.topic:
            print("[run_pipeline] generating shot list via Claude...")
            concept = concept_module.build_from_topic(
                args.topic, args.grade_level, args.learning_objective,
                max_shots=args.max_shots,
            )
        else:
            print("Error: provide either --topic or --manuscript", file=sys.stderr)
            sys.exit(1)

        print(f"[run_pipeline] got {len(concept.shots)} shots:\n")
        print(json.dumps([shot.__dict__ for shot in concept.shots],
                          indent=2, ensure_ascii=False))
        return

    if args.concept == "experiment_demo":
        if not args.topic:
            print("Error: --topic is required for experiment_demo", file=sys.stderr)
            sys.exit(1)
        print("[run_pipeline] generating shot list via Claude...")
        concept = concept_module.build(
            args.topic, args.grade_level, args.learning_objective,
            max_shots=args.max_shots,
        )
        print(f"[run_pipeline] got {len(concept.shots)} shots "
              f"(character: {concept.seed_character_id}):\n")
        print(json.dumps([shot.__dict__ for shot in concept.shots],
                          indent=2, ensure_ascii=False))
        return

    if args.concept == "review_short":
        if not args.topic:
            print("Error: --topic is required for review_short", file=sys.stderr)
            sys.exit(1)
        print("[run_pipeline] generating shot list via Claude...")
        concept = concept_module.build(args.topic, args.grade_level)
        print(f"[run_pipeline] got {len(concept.shots)} shots:\n")
        print(json.dumps([shot.__dict__ for shot in concept.shots],
                          indent=2, ensure_ascii=False))
        return

    print(f"[run_pipeline] '{args.concept}' isn't wired up yet — "
          f"module imported cleanly, but its build() is still a Phase stub.")


if __name__ == "__main__":
    main()
