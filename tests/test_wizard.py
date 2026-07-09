"""Tests for key_maker.wizard.

These drive the wizard generator directly with canned answers -- no
Textual import needed, so this suite runs even in environments without
the textual package installed.
"""
from __future__ import annotations

from key_maker import KeyProfile
from key_maker.wizard import Step, build_profile_wizard


def _drive(answers: list) -> dict:
    """Feed a list of answers into the wizard generator in order and
    return the final profile_kwargs dict."""
    gen = build_profile_wizard()
    step = gen.send(None)
    for answer in answers:
        assert isinstance(step, Step)
        try:
            step = gen.send(answer)
        except StopIteration as done:
            return done.value
    raise AssertionError("Wizard did not finish after supplied answers")


def test_wizard_with_two_cuts_produces_expected_keys() -> None:
    answers = [
        "front_door",  # name
        24.6,          # blade_length
        6.0,           # blade_height
        2.0,           # thickness
        3.0,           # tip_taper_length
        2,             # num_cuts
        5.0, 1.5,      # cut 1: pos, depth
        10.0, 2.0,     # cut 2: pos, depth
        90.0,          # cut_angle_deg
        20.0,          # bow_length
        25.0,          # bow_height
        6.0,           # hole_diameter
        10.0,          # hole_offset
    ]
    result = _drive(answers)

    assert result["name"] == "front_door"
    assert result["blade_length"] == 24.6
    assert result["cuts"] == [(5.0, 1.5), (10.0, 2.0)]
    assert result["cut_angle_deg"] == 90.0
    assert result["hole_offset"] == 10.0


def test_wizard_num_cuts_controls_loop_length() -> None:
    answers = [
        "key", 24.6, 6.0, 2.0, 3.0,
        3,  # num_cuts = 3
        1.0, 1.0, 2.0, 1.0, 3.0, 1.0,  # three (pos, depth) pairs
        90.0, 20.0, 25.0, 6.0, 10.0,
    ]
    result = _drive(answers)
    assert len(result["cuts"]) == 3


def test_wizard_first_step_is_name_with_default() -> None:
    gen = build_profile_wizard()
    step = gen.send(None)
    assert step.key == "name"
    assert step.default == "key"


def test_wizard_step_after_five_answers_starts_cuts_section() -> None:
    gen = build_profile_wizard()
    step = gen.send(None)
    for _ in range(5):
        step = gen.send(1.0)
    assert step.key == "num_cuts"
    assert step.section == "CUTS (the bitting)"


def test_wizard_output_feeds_a_valid_keyprofile() -> None:
    answers = [
        "front_door", 24.6, 6.0, 2.0, 3.0,
        1, 5.0, 1.5,
        90.0, 20.0, 25.0, 3.0, 10.0,
    ]
    result = _drive(answers)
    profile = KeyProfile(**result)
    profile.validate()  # should not raise
    assert profile.name == "front_door"