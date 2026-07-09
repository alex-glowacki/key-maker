"""Shared fixtures for the key_maker test suite."""
from __future__ import annotations

import pytest

from key_maker import KeyProfile


@pytest.fixture
def valid_profile() -> KeyProfile:
    """A KeyProfile known to pass validate() -- use as a baseline and
    mutate individual fields in tests that need to trigger a failure."""
    return KeyProfile(
        name="test_key",
        blade_length=30.0,
        blade_height=10.0,
        thickness=2.0,
        tip_taper_length=3.0,
        cuts=[(10.0, 3.0), (20.0, 4.0)],
        cut_angle_deg=90.0,
        bow_length=20.0,
        bow_height=25.0,
        hole_diameter=6.0,
        hole_offset=10.0,
    )