"""
key_maker.wizard
----------------
Pure question-sequence logic for the key-measurement wizard, with no UI
dependency at all. This is what a front-end (Textual, plain input(), a
test, anything) drives to figure out what to ask next.

build_profile_wizard() is a coroutine-style generator:

    gen = build_profile_wizard()
    step = gen.send(None)          # get the first Step
    while True:
        answer = ...                # get + validate `answer` for `step`
        try:
            step = gen.send(answer)  # advance, get the next Step
        except StopIteration as done:
            profile_kwargs = done.value   # dict ready for KeyProfile(**...)
            break

Validation (numeric parsing, minimums) is deliberately NOT done here --
that's UI-specific (a Textual Input vs. a raw input() prompt handle
invalid entries differently). This module only knows the order of
questions, the cuts loop, and what to call each answer.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Generator, List, Optional, Tuple


@dataclass
class Step:
    """One question in the wizard."""
    key: str                              # KeyProfile kwarg name (or synthetic, e.g. "cut_1_pos")
    prompt: str                           # the question text
    kind: str                             # "str" | "float" | "int"
    minimum: Optional[float] = None       # inclusive/exclusive per kind, UI's job to enforce
    section: Optional[str] = None         # section header to show above this step, if new section
    help_text: Optional[List[str]] = None # extra explanatory lines under the section header
    default: Optional[str] = None         # placeholder / fallback value


def build_profile_wizard() -> Generator[Step, Any, dict]:
    """Walks through every question needed to build a KeyProfile, in the
    same order as the original guide_user(). Returns (via StopIteration.value)
    a dict suitable for KeyProfile(**dict)."""
    data: dict[str, Any] = {}

    data["name"] = yield Step(
        key="name",
        prompt="Name this key profile (e.g. 'front_door')",
        kind="str",
        default="key",
    )

    data["blade_length"] = yield Step(
        key="blade_length",
        prompt=(
            "1) Blade length: from the shoulder (the little ledge where the "
            "blade meets the bow) to the very tip of the key"
        ),
        kind="float",
        minimum=0.0,
        section="BLADE",
        help_text=[
            "The 'blade' is the flat cut part of the key, not the plastic/metal",
            "head you hold (that's the 'bow', measured later).",
        ],
    )
    data["blade_height"] = yield Step(
        key="blade_height",
        prompt=(
            "2) Blade height: from the bottom edge straight up to the TOP of "
            "the uncut part of the blade (measure near the shoulder, before any cuts)"
        ),
        kind="float",
        minimum=0.0,
    )
    data["thickness"] = yield Step(
        key="thickness",
        prompt=(
            "3) Blade thickness: the thin dimensions, edge to edge (this is what "
            "a caliper's jaws close around most naturally)"
        ),
        kind="float",
        minimum=0.0,
    )
    data["tip_taper_length"] = yield Step(
        key="tip_taper_length",
        prompt=(
            "4) Tip taper length: how far back from the very tip the key is "
            "still narrowing to a point (usually 2-4mm)"
        ),
        kind="float",
        minimum=0.0,
    )

    num_cuts = yield Step(
        key="num_cuts",
        prompt="5) How many cuts does this key have",
        kind="int",
        minimum=1,
        section="CUTS (the bitting)",
        help_text=[
            "Cuts are the V-shaped notches along the top edge. For each one,",
            "you'll enter its distance from the shoulder and how deep it cuts.",
            "Tip for depth: measure the remaining height at the bottom of the",
            "notch, then depth = blade_height - that remaining height.",
        ],
    )

    cuts: List[Tuple[float, float]] = []
    for i in range(1, num_cuts + 1):
        pos = yield Step(
            key=f"cut_{i}_pos",
            prompt=f"distance from the shoulder to cut #{i}",
            kind="float",
            minimum=0.0,
            section=f"Cut #{i} (count from the shoulder toward the tip)",
        )
        depth = yield Step(
            key=f"cut_{i}_depth",
            prompt=f"depth of cut #{i} (0 < depth < {data['blade_height']})",
            kind="float",
            minimum=0.0,
        )
        cuts.append((pos, depth))
    data["cuts"] = cuts

    data["cut_angle_deg"] = yield Step(
        key="cut_angle_deg",
        prompt="6) Cutter angle in degrees (60-100 is typical; if unsure, use 90)",
        kind="float",
        minimum=0.0,
    )

    data["bow_length"] = yield Step(
        key="bow_length",
        prompt="7) Bow length: from the shoulder to the far edge of the bow",
        kind="float",
        minimum=0.0,
        section="BOW (the part you hold)",
    )
    data["bow_height"] = yield Step(
        key="bow_height",
        prompt="8) Bow height: full height of the bow (top to bottom)",
        kind="float",
        minimum=0.0,
    )
    data["hole_diameter"] = yield Step(
        key="hole_diameter",
        prompt="9) Keyring hole diameter",
        kind="float",
        minimum=0.0,
    )
    data["hole_offset"] = yield Step(
        key="hole_offset",
        prompt="10) Distance from the shoulder to the center of the hole",
        kind="float",
        minimum=0.0,
    )

    return data