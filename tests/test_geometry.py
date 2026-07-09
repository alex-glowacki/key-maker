"""Tests for key_maker.geometry.build_boundary."""
from __future__ import annotations

import math

from key_maker import KeyProfile, build_boundary


def _signed_area(points):
    area = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        area += x1 * y2 - x2 * y1
    return area / 2.0


def test_boundary_is_a_closed_simple_polygon(valid_profile: KeyProfile) -> None:
    boundary = build_boundary(valid_profile)

    assert len(boundary) >= 4
    # The list represents an implicitly-closed polygon: first and last
    # points must NOT be duplicates of each other.
    assert boundary[0] != boundary[-1]


def test_boundary_includes_the_tip_point(valid_profile: KeyProfile) -> None:
    # The winding-direction fix-up in build_boundary can reverse point
    # order (so the tip isn't guaranteed to be first/last) -- just confirm
    # the tip vertex itself survived the trip.
    boundary = build_boundary(valid_profile)
    assert (0.0, 0.0) in boundary


def test_boundary_is_wound_counter_clockwise(valid_profile: KeyProfile) -> None:
    boundary = build_boundary(valid_profile)
    assert _signed_area(boundary) > 0


def test_boundary_stays_within_expected_bounding_box(valid_profile: KeyProfile) -> None:
    boundary = build_boundary(valid_profile)
    xs = [p[0] for p in boundary]
    ys = [p[1] for p in boundary]

    max_x_expected = valid_profile.blade_length + valid_profile.bow_length
    max_y_expected = max(valid_profile.blade_height, valid_profile.bow_height) / 2

    assert min(xs) >= -1e-6
    assert max(xs) <= max_x_expected + 1e-6
    assert max(ys) <= max_y_expected + 1e-6
    assert min(ys) >= -max_y_expected - 1e-6


def test_hole_points_lie_on_the_expected_circle(valid_profile: KeyProfile) -> None:
    boundary = build_boundary(valid_profile)

    hole_cx = valid_profile.blade_length + valid_profile.hole_offset
    hole_r = valid_profile.hole_diameter / 2

    # Points that sit right on the hole circle (within the small bridge
    # epsilon) should be present -- confirms the hole was actually merged
    # into the boundary rather than silently dropped.
    on_circle = [
        p for p in boundary
        if abs(math.hypot(p[0] - hole_cx, p[1]) - hole_r) < 1e-3
    ]
    assert len(on_circle) > 10  # HOLE_SEGMENTS points are generated


def test_more_cuts_produce_more_boundary_points(valid_profile: KeyProfile) -> None:
    import dataclasses

    fewer = dataclasses.replace(valid_profile, cuts=[(10.0, 3.0)])
    more = dataclasses.replace(valid_profile, cuts=[(10.0, 3.0), (18.0, 2.0), (24.0, 2.0)])

    assert len(build_boundary(more)) > len(build_boundary(fewer))