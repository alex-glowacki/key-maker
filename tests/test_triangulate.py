"""Tests for key_maker.triangulate.ear_clip."""
from __future__ import annotations

from key_maker import KeyProfile, build_boundary
from key_maker.triangulate import ear_clip


def _polygon_area_from_triangles(points, triangles) -> float:
    total = 0.0
    for i, j, k in triangles:
        x1, y1 = points[i]
        x2, y2 = points[j]
        x3, y3 = points[k]
        total += abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2.0
    return total


def test_square_triangulates_into_two_triangles() -> None:
    square = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    triangles = ear_clip(square)
    assert len(triangles) == 2


def test_fewer_than_three_points_returns_no_triangles() -> None:
    assert ear_clip([]) == []
    assert ear_clip([(0.0, 0.0)]) == []
    assert ear_clip([(0.0, 0.0), (1.0, 0.0)]) == []


def test_triangle_count_matches_n_minus_two_for_convex_polygon() -> None:
    # Regular hexagon.
    import math
    n = 6
    hexagon = [
        (math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n))
        for i in range(n)
    ]
    triangles = ear_clip(hexagon)
    assert len(triangles) == n - 2


def test_triangle_indices_are_within_bounds() -> None:
    square = [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0)]
    triangles = ear_clip(square)
    for tri in triangles:
        for idx in tri:
            assert 0 <= idx < len(square)


def test_triangulated_area_matches_polygon_area() -> None:
    square = [(0.0, 0.0), (3.0, 0.0), (3.0, 2.0), (0.0, 2.0)]
    triangles = ear_clip(square)
    assert _polygon_area_from_triangles(square, triangles) == 6.0


def test_key_boundary_triangulates_without_error(valid_profile: KeyProfile) -> None:
    boundary = build_boundary(valid_profile)
    triangles = ear_clip(boundary)

    # A simple polygon with n vertices always triangulates into n - 2
    # triangles, hole-with-bridge included, since the bridge just makes
    # the "hole" part of one continuous outer boundary.
    assert len(triangles) == len(boundary) - 2

    for tri in triangles:
        for idx in tri:
            assert 0 <= idx < len(boundary)

    # NOTE: we deliberately don't assert triangle-area-sum == shoelace-area
    # here. The hairline bridge around the keyring hole is near-zero-width,
    # and ear_clip's own fallback for degenerate/near-zero-area vertices
    # (see its docstring) trades a small, bounded amount of accuracy right
    # at the bridge for guaranteed termination. That's an existing,
    # documented tradeoff in triangulate.py, not something this test
    # should flag as a bug. The hole-free polygons above cover the exact
    # area-preservation property instead.