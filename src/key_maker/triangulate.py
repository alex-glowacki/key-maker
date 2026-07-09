"""
key_maker.triangulate
----------------------------
Minimal ear-clipping triangulator. Only depends on the standard library.
Expects a simple (non-self-intersecting), CCW-wound polygon as produced by
geometry.build_boundary(). O(n^2) -- fine for the ~150-250 point outlines
this project produces.
"""
from __future__ import annotations

from typing import List, Tuple

Point = Tuple[float, float]
Triangle = Tuple[int, int, int]

EPS = 1e-9


def _cross(o: Point, a: Point, b: Point) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _point_in_triangle(p: Point, a: Point, b: Point, c: Point) -> bool:
    d1 = _cross(a, b, p)
    d2 = _cross(b, c, p)
    d3 = _cross(c, a, p)
    has_neg = (d1 < -EPS) or (d2 < -EPS) or (d3 < -EPS)
    has_pos = (d1 > EPS) or (d2 > EPS) or (d3 > EPS)
    return not (has_neg and has_pos)


def ear_clip(points: List[Point]) -> List[Triangle]:
    """Triangulate a simple CCW polygon. Returns triangles as index triples into `points'."""
    n = len(points)
    if n < 3:
        return []
    
    indices = list(range(n))
    triangles: List[Triangle] = []
    
    # Safety cap: each successful clip removes one vertex, so this should
    # never need more than a small multiple of n attempts.
    max_attempts = n * n + 10
    attempts = 0
    
    while len(indices) > 3 and attempts < max_attempts:
        ear_found = False
        m = len(indices)
        for i in range(m):
            i_prev = indices[(i - 1) % m]
            i_curr = indices[i]
            i_next = indices[(i + 1) % m]
            a, b, c = points[i_prev], points[i_curr], points[i_next]
            
            if _cross(a, b, c) <= EPS:
                attempts += 1
                continue    # reflex or degenerate vertex, can't be an ear
            
            # An ear must contain no other polygon vertex.
            contains_other = False
            for j in indices:
                if j in (i_prev, i_curr, i_next):
                    continue
                if _point_in_triangle(points[j], a, b, c):
                    contains_other = True
                    break
                
            attempts += 1
            if not contains_other:
                triangles.append((i_prev, i_curr, i_next))
                del indices[i]
                ear_found = True
                break
            
        if not ear_found:
            # Degenerate/near-zero-area remainder (can happen right at the
            # hairline hole bridge). Clip the least-reflex vertex to keep
            # making progress rather than looping forever.
            best_i, best_cross = 0, float("-inf")
            for i in range(m):
                i_prev = indices[(i - 1) % m]
                i_curr = indices[i]
                i_next = indices[(i + 1) % m]
                cr = _cross(points[i_prev], points[i_curr], points[i_next])
                if cr > best_cross:
                    best_cross, best_i = cr, i
            i_prev = indices[(best_i - 1) % m]
            i_curr = indices[best_i]
            i_next = indices[(best_i + 1) % m]
            triangles.append((i_prev, i_curr, i_next))
            del indices[best_i]
            
    if len(indices) == 3:
        triangles.append((indices[0], indices[1], indices[2]))
        
    return triangles