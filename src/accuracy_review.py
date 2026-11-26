"""Phase 4. The most important addition versus a generic video pipeline: before
any shot is selected/assembled, check that the chemistry is correct and that any
real-world demo is framed safely.

This should flag, not silently fix — a human (Mom) makes the final call per the
Sign-Off Workflow in the Master Plan doc.

TODO:
  - check_shot(shot: dict) -> ReviewResult
    Ask Claude to check: are equations/units correct, are any safety concerns
    present (e.g. implying an unsafe combination, missing PPE in a demo framing),
    and return flags + suggested fixes rather than auto-editing.
"""

from dataclasses import dataclass, field


@dataclass
class ReviewResult:
    passed: bool
    accuracy_flags: list[str] = field(default_factory=list)
    safety_flags: list[str] = field(default_factory=list)


def check_shot(shot: dict) -> ReviewResult:
    raise NotImplementedError
