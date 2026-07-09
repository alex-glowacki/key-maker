"""
key_maker.profile
-----------------------
Defines the KeyProfile dataclass: every measurement needed to regenerate
a pin-tumbler key blade as a printable 3D solid, plus JSON save/load so a
profile can be re-used or tweaked without re-measuring the key.

All linear units are millimeters. Angles are degrees.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Tuple

@dataclass
class KeyProfile:
    name: str
    
    # --- Blade ---
    blade_length: float         # shoulder to tip, along the cutting edge
    blade_height: float         # full (uncut) height of the blade
    thickness: float            # blade thickness (extrusion depth)
    tip_taper_length: float     # length over which top+bottom edges taper to a point at the tip
    
    # --- Cuts (the bitting) ---
    # Each cut is (distance_from_shoulder_mm, depth_mm). Depth is how far the
    # V-notch cuts down from the uncut top edge (blade_height).
    cuts: List[Tuple[float, float]] = field(default_factory=list)
    cut_angle_deg: float = 90.0     # included angle of the cutting wheel/file used
    
    # --- Bow (the part you hold / put on a keyring) ---
    bow_length: float = 20.0
    bow_height: float = 25.0
    hole_diameter: float = 6.0
    hole_offset: float = 10.0       # distance from shoulder to hole center, along the blade axis
    
    def validate(self) -> None:
        errors = []
        if self.blade_length <= 0:
            errors.append("blade_length must be > 0")
        if self.blade_height <= 0:
            errors.append("blade_height must be > 0")
        if self.thickness <= 0:
            errors.append("thickness must be > 0")
        if not (0 < self.tip_taper_length <= self.blade_length):
            errors.append("tip_taper_length must be > 0 and <= blade_length")
        if self.bow_length <= 0 or self.bow_height <= 0:
            errors.append("bow_length and bow_height must be > 0")
        if self.hole_diameter <= 0:
            errors.append("hole_diameter must be > 0")
            
        margin = self.hole_diameter / 2 + 1.0   # 1mm print-safe margin
        if not (margin <= self.hole_offset <= self.bow_length - margin):
            errors.append(
                f"hole_offset must leave at least {margin:.2f}mm clearance "
                f"from both ends of the bow (bow_length={self.bow_length})"
            )
        if self.hole_diameter >= self.blade_height - 2.0:
            errors.append("hole_diameter is too large for bow_height (need >=1mm wall on each side)")
            
        for pos, depth in self.cuts:
            if not (self.tip_taper_length <= pos <= self.blade_length):
                errors.append(f"cut at {pos}mm is outside the blade's flat section")
            if not (0 < depth < self.blade_height):
                errors.append(f"cut depth {depth}mm at position {pos}mm must be > 0 and < blade_height")
                
        # Check adjacent cuts (and the tip-taper/shoulder boundaries) don't overlap.
        import math
        half_angle = math.radians(self.cut_angle_deg / 2)
        sorted_cuts = sorted(self.cuts, key=lambda c: c[0])
        bounds = [self.tip_taper_length] + [p for p, _ in sorted_cuts] + [self.blade_length]
        for i, (pos, depth) in enumerate(sorted_cuts):
            half_width = depth / math.tan(half_angle)
            left_limit = bounds[i]
            right_limit = bounds[i + 2] if i + 2 < len(bounds) else self.blade_length
            if pos - half_width < left_limit or pos + half_width > right_limit:
                errors.append(
                    f"cut at {pos}mm (depth {depth}mm) is wide enough to overlap its "
                    f"neighbor -- space cuts further apart or reduce cut_angle_deg"
                )
                
        if errors:
            raise ValueError("Invalid KeyProfile:\n  - " + "\n  - ".join(errors))
        
    def to_json(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2))
        
    @classmethod
    def from_json(cls, path: str | Path) -> "KeyProfile":
        data = json.loads(Path(path).read_text())
        data["cuts"] = [tuple(c) for c in data.get("cuts", [])]
        return cls(**data)