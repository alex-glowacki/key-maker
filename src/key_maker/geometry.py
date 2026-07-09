"""
key_maker.geometry
------------------------
Turns a KeyProfile into a single closed 2D polygon boundary:

    tip -> top edge (with V-shaped cuts) -> shoulder -> bow top edge
    -> (bridge down into the keyring hole and back) -> bow end -> bow
    bottom edge -> shoulder -> bottom edge -> tip

x = 0 is the tip. x increases toward the bow. y = 0 is the blade's
vertical centerline (the bow is centered on it).

The keyring hole is merged into the outer boundary with a hairline
"bridge" (a standard trick for triangulating a polygon with a hole
without a full CSG/boolean library). The bridge is offset by a tiny
epsilon so the triangulator never sees an exact zero-area edge.
"""
from __future__ import annotations

import math
from typing import List, Tuple

from .profile import KeyProfile

Point = Tuple[float, float]

BRIDGE_EPS = 1e-4       # mm, keeps the bridge from being an exact duplicate edge
HOLE_SEGMENTS = 48      # points used to approximate the round hole


def _dedupe(points: List[Point], tol: float = 1e-9) -> List[Point]:
    out = [points[0]]
    for p in points[1:]:
        if abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol:
            out.append(p)
    return out

def _hole_points(cx: float, cy: float, r: float, start_deg: float, end_deg: float, n: int) -> List[Point]:
    """Points along the hole circle from start_deg down to end_deg (clockwise, i.e. decreasing angle)."""
    pts = []
    span = start_deg - end_deg  # positive, since start > end
    for i in range(n + 1):
        a = math.radians(start_deg - span * i / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def build_boundary(profile: KeyProfile) -> List[Point]:
    """Return the ordered, closed CCW boundary of the key as a list of (x, y) points."""
    profile.validate()
    
    bh = profile.blade_height
    half_bh = bh / 2
    half_bow_h = profile.bow_height / 2
    shoulder_x = profile.blade_length
    bow_end_x = shoulder_x + profile.bow_length
    
    half_angle = math.radians(profile.cut_angle_deg / 2)
    
    # --- Top edge: tip taper -> flat with V-cuts -> shoulder ---
    top: List[Point] = [(0.0, 0.0), (profile.tip_taper_length, half_bh)]
    for pos, depth in sorted(profile.cuts, key=lambda c: c[0]):
        half_width = depth / math.tan(half_angle)
        top.append((pos - half_width, half_bh))
        top.append((pos, half_bh - depth))
        top.append((pos + half_width, half_bh))
    top.append((shoulder_x, half_bh))
    top = _dedupe(top)
    
    # --- Bow, top side: shoulder step up -> across the top -> bridge to hole -> bow end corner ---
    hole_cx = shoulder_x + profile.hole_offset
    hole_r = profile.hole_diameter / 2
    
    bow_top: List[Point] = [(shoulder_x, half_bow_h)]
    # Bridge in, just left of the hole's centerline.
    bow_top.append((hole_cx - BRIDGE_EPS, half_bow_h))
    bow_top.append((hole_cx - BRIDGE_EPS, hole_r))
    # Almost all the way around the hole, clockwise, starting just left of
    # top-dead-center and ending just right of it.
    bow_top.extend(_hole_points(hole_cx, 0.0, hole_r, 90.5, -269.5, HOLE_SEGMENTS))
    # Bridge back out, just right of the hole's centerline.
    bow_top.append((hole_cx + BRIDGE_EPS, hole_r))
    bow_top.append((hole_cx + BRIDGE_EPS, half_bow_h))
    bow_top.append((bow_end_x, half_bow_h))
    bow_top = _dedupe(bow_top)
    
    # --- Bow end cap + bottom side (mirrors the top, no hole) ---
    bottom_side: List[Point] = [
        (bow_end_x, -half_bow_h),
        (shoulder_x, -half_bow_h),
        (shoulder_x, -half_bh),
        (profile.tip_taper_length, -half_bh),
        (0.0, 0.0),
    ]
    
    boundary = _dedupe(top + bow_top + bottom_side)
    
    # The polygon is implicitly closed (last point connects back to the
    # first), so if the tip point got listed at both ends, drop the
    # duplicate -- otherwise the closing edge has zero length.
    if len(boundary) > 1:
        x1, y1 = boundary[0]
        x2, y2 = boundary[-1]
        if abs(x1 - x2) < 1e-9 and abs(y1 - y2) < 1e-9:
            boundary.pop()
            
    # Ensure CCW orientation (positive signed area) so downstream triangulation
    # and normal-direction logic can rely on a consistent winding.
    area = 0.0
    for (x1, y1), (x2, y2) in zip(boundary, boundary[1:] + boundary[:1]):
        area += x1 * y2 - x2 * y1
    if area < 0:
        boundary.reverse()
        
    return boundary