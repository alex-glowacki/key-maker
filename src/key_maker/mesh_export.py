"""
key_maker.mesh_export
-----------------------------
Extrudes a triangulated 2D outline into a 3D solid (bottom cap, top cap,
side walls) and writes it out as a binary STL. Pure standard-library +
struct, no mesh library required.
"""
from __future__ import annotations

import struct
from typing import List, Tuple

from .triangulate import ear_clip

Point = Tuple[float, float]
Vec3 = Tuple[float, float, float]
Face = Tuple[Vec3, Vec3, Vec3]


def _normal(a: Vec3, b: Vec3, c: Vec3) -> Vec3:
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    length = (nx ** 2 + ny ** 2 + nz ** 2) ** 0.5
    if length < 1e-12:
        return (0.0, 0.0, 0.0)
    return (nx / length, ny / length, nz / length)


def extrude(boundary: List[Point], thickness: float) -> List[Face]:
    """Build a watertight-ish solid by extruding `boundary` (CCW, z=0) up to z=thickness."""
    triangles = ear_clip(boundary)
    faces: List[Face] = []
    
    # Bottom cap (z=0), normal points -z, so reverse the CCW winding.
    for i, j, k in triangles:
        a = (boundary[i][0], boundary[i][1], 0.0)
        b = (boundary[j][0], boundary[j][1], 0.0)
        c = (boundary[k][0], boundary[k][1], 0.0)
        faces.append((a, c, b))
        
    # Top cap (z=thickness), keeps CCW winding -> normal points +z.
    for i, j, k in triangles:
        a = (boundary[i][0], boundary[i][1], thickness)
        b = (boundary[j][0], boundary[j][1], thickness)
        c = (boundary[k][0], boundary[k][1], thickness)
        faces.append((a, b, c))
        
    # Side walls: one quad (two triangles) per boundary edge.
    n = len(boundary)
    for idx in range(n):
        x1, y1 = boundary[idx]
        x2, y2 = boundary[(idx + 1) % n]
        p1_bot, p2_bot = (x1, y1, 0.0), (x2, y2, 0.0)
        p1_top, p2_top = (x1, y1, thickness), (x2, y2, thickness)
        faces.append((p1_bot, p2_bot, p2_top))
        faces.append((p1_bot, p2_top, p1_top))
        
    return faces

def mesh_volume(faces: List[Face]) -> float:
    """Signed volume via the divergence theorem -- should be positive if all
    face windings/normals point outward. Useful as a sanity check."""
    total = 0.0
    for a, b, c in faces:
        total += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        )
    return total / 6.0


def write_stl_binary(faces: List[Face], path: str, name: bytes = b"key") -> None:
    with open(path, "wb") as f:
        header = name.ljust(80, b"\0")[:80]
        f.write(header)
        f.write(struct.pack("<I", len(faces)))
        for a, b, c in faces:
            nx, ny, nz = _normal(a, b, c)
            f.write(struct.pack("<3f", nx, ny, nz))
            for v in (a, b, c):
                f.write(struct.pack("<3f", *v))
            f.write(struct.pack("<H", 0))