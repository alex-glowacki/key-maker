"""Tests for key_maker.profile.KeyProfile."""
from __future__ import annotations

import dataclasses

import pytest

from key_maker import KeyProfile


def test_valid_profile_passes_validation(valid_profile: KeyProfile) -> None:
    valid_profile.validate()    # should not raise
    
    
@pytest.mark.parametrize(
    "field, value",
    [
        ("blade_length", 0.0),
        ("blade_length", -5.0),
        ("blade_height", 0.0),
        ("blade_height", 0.0),
        ("thickness", 0.0),
        ("bow_length", 0.0),
        ("bow_height", 0.0),
        ("hole_diameter", 0.0),
    ],
)
def test_non_positive_dimensions_are_rejected(
    valid_profile: KeyProfile, field: str, value: float
) -> None:
    bad = dataclasses.replace(valid_profile, **{field: value})
    with pytest.raises(ValueError):
        bad.validate()
        
        
def test_tip_taper_longer_than_blade_is_rejected(valid_profile: KeyProfile) -> None:
    bad = dataclasses.replace(valid_profile, tip_taper_length=valid_profile.blade_length + 1)
    with pytest.raises(ValueError):
        bad.validate()


def test_cut_outside_flat_section_is_rejected(valid_profile: KeyProfile) -> None:
    # tip_taper_length is 3.0, so a cut at position 1.0 falls inside the taper.
    bad = dataclasses.replace(valid_profile, cuts=[(1.0, 3.0)])
    with pytest.raises(ValueError):
        bad.validate()


def test_cut_deeper_than_blade_height_is_rejected(valid_profile: KeyProfile) -> None:
    bad = dataclasses.replace(valid_profile, cuts=[(10.0, valid_profile.blade_height)])
    with pytest.raises(ValueError):
        bad.validate()


def test_overlapping_adjacent_cuts_are_rejected(valid_profile: KeyProfile) -> None:
    # Two deep, wide cuts placed right next to each other should overlap
    # given a narrow (deep-cutting) cut_angle_deg.
    bad = dataclasses.replace(
        valid_profile,
        cuts=[(10.0, 4.0), (11.0, 4.0)],
        cut_angle_deg=30.0,
    )
    with pytest.raises(ValueError):
        bad.validate()


def test_hole_offset_too_close_to_bow_edge_is_rejected(valid_profile: KeyProfile) -> None:
    bad = dataclasses.replace(valid_profile, hole_offset=0.5)
    with pytest.raises(ValueError):
        bad.validate()


def test_hole_offset_too_close_to_bow_end_is_rejected(valid_profile: KeyProfile) -> None:
    bad = dataclasses.replace(valid_profile, hole_offset=valid_profile.bow_length - 0.5)
    with pytest.raises(ValueError):
        bad.validate()


def test_error_message_lists_all_problems(valid_profile: KeyProfile) -> None:
    bad = dataclasses.replace(valid_profile, blade_length=0.0, thickness=0.0)
    with pytest.raises(ValueError) as exc_info:
        bad.validate()
    message = str(exc_info.value)
    assert "blade_length" in message
    assert "thickness" in message


def test_json_roundtrip_preserves_all_fields(valid_profile: KeyProfile, tmp_path) -> None:
    path = tmp_path / "profile.json"
    valid_profile.to_json(path)

    loaded = KeyProfile.from_json(path)

    assert loaded == valid_profile
    # Cuts must come back as tuples, not lists (JSON has no tuple type).
    assert all(isinstance(cut, tuple) for cut in loaded.cuts)


def test_from_json_missing_file_raises(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        KeyProfile.from_json(tmp_path / "does_not_exist.json")