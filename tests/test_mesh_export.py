"""Tests for key_maker.mesh_export."""
from __future__ import annotations

import struct

from key_maker import KeyProfile, build_boundary, extrude, mesh_volume, write_stl_binary

STL_HEADER_BYTES = 80 + 4          # 80-byte header + uint32 triangle count
BYTES_PER_TRIANGLE = 12 + 3 * 12 + 2  # normal + 3 vertices + attribute byte count


def test_extrude_square_produces_expected_face_count() -> None:
    square = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    faces = extrude(square, thickness=2.0)

    # 2 triangles (bottom cap) + 2 (top cap) + 2 per edge * 4 edges = 12
    assert len(faces) == 12


def test_extrude_volume_matches_area_times_thickness() -> None:
    square = [(0.0, 0.0), (2.0, 0.0), (2.0, 3.0), (0.0, 3.0)]
    thickness = 4.0
    faces = extrude(square, thickness)

    volume = mesh_volume(faces)
    expected = 2.0 * 3.0 * thickness
    assert abs(volume - expected) < 1e-6


def test_mesh_volume_is_positive_for_ccw_boundary(valid_profile: KeyProfile) -> None:
    boundary = build_boundary(valid_profile)
    faces = extrude(boundary, valid_profile.thickness)
    assert mesh_volume(faces) > 0


def test_no_degenerate_zero_area_faces(valid_profile: KeyProfile) -> None:
    boundary = build_boundary(valid_profile)
    faces = extrude(boundary, valid_profile.thickness)

    for a, b, c in faces:
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        area = (nx ** 2 + ny ** 2 + nz ** 2) ** 0.5 / 2.0
        assert area > 1e-9


def test_write_stl_binary_produces_correctly_sized_file(
    valid_profile: KeyProfile, tmp_path
) -> None:
    boundary = build_boundary(valid_profile)
    faces = extrude(boundary, valid_profile.thickness)

    stl_path = tmp_path / "key.stl"
    write_stl_binary(faces, str(stl_path))

    expected_size = STL_HEADER_BYTES + len(faces) * BYTES_PER_TRIANGLE
    assert stl_path.stat().st_size == expected_size


def test_write_stl_binary_triangle_count_matches_header(
    valid_profile: KeyProfile, tmp_path
) -> None:
    boundary = build_boundary(valid_profile)
    faces = extrude(boundary, valid_profile.thickness)

    stl_path = tmp_path / "key.stl"
    write_stl_binary(faces, str(stl_path))

    with open(stl_path, "rb") as f:
        f.read(80)
        (count,) = struct.unpack("<I", f.read(4))
    assert count == len(faces)


def test_write_stl_binary_name_is_written_to_header(tmp_path) -> None:
    square = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    faces = extrude(square, thickness=1.0)
    stl_path = tmp_path / "named.stl"
    write_stl_binary(faces, str(stl_path), name=b"front_door")

    with open(stl_path, "rb") as f:
        header = f.read(80)
    assert header.startswith(b"front_door")