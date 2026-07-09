"""
key_maker.measure
------------------------
Walks the user through measuring a standard pin-tumbler key with a caliper
and turns their answered into a KeyProfile. Every prompt tells you exactly
where on the key to put the calipers.
"""
from __future__ import annotations

from .profile import KeyProfile
from . import theme


def _ask_float(prompt: str, minimum: float = 0.0) -> float:
    while True:
        raw = input(theme.prompt(f"{prompt}: ")).strip()
        try:
            value = float(raw)
        except ValueError:
            print(theme.error("  Please enter a number (e.g. 24.6)."))
            continue
        if value <= minimum:
            print(theme.error(f"  Must be greater than {minimum}."))
            continue
        return value
    
    
def _ask_int(prompt: str, minimum: int = 0) -> int:
    while True:
        raw = input(theme.prompt(f"{prompt}: ")).strip()
        try:
            value = int(raw)
        except ValueError:
            print(theme.error("  Please enter a whole number."))
            continue
        if value < minimum:
            print(theme.error(f"  Must be >= {minimum}."))
            continue
        return value
    
    
def guide_user() -> KeyProfile:
    print(theme.header("=" * 60))
    print(theme.header("KEY MEASUREMENT GUIDE"))
    print("Grab a caliper (0.01mm/0.1mm resolution) and the key.")
    print("All measurements are in millimeters.")
    print(theme.header("=" * 60))
    
    name = input(theme.prompt("\nName this key profile (e.g. 'front_door'): ")).strip() or "key"
    
    print(theme.muted("\n--- BLADE ---"))
    print("The 'blade' is the flat cut part of the key, not the plastic/metal")
    print("head you hold (that's the 'bow', measured later).")
    blade_length = _ask_float(
        "1) Blade length: from the shoulder (the little ledge where the "
        "blade meets the bow) to the very tip of the key"
    )
    blade_height = _ask_float(
        "2) Blade height: from the bottom edge straight up to the TOP of "
        "the uncut part of the blade (measure near the shoulder, before any cuts)"
    )
    thickness = _ask_float(
        "3) Blade thickness: the thin dimensions, edge to edge (this is what "
        "a caliper's jaws close around most naturally)"
    )
    tip_taper_length = _ask_float(
        "4) Tip taper length: how far back from the very tip the key is "
        "still narrowing to a point (usually 2-4mm)"
    )
    
    print(theme.muted("\n--- CUTS (the bitting) ---"))
    print("Cuts are the V-shaped notches along the top edge. For each one,")
    print("you'll enter its distance from the shoulder and how deep it cuts.")
    print("Tip for depth: measure the remaining height at the bottom of the")
    print("notch, then depth = blade_height - that remaining height.")
    num_cuts = _ask_int("5) How many cuts does this key have", minimum=1)
    cuts = []
    for i in range(1, num_cuts + 1):
        print(theme.muted(f"\n  Cut #{i} (count from the shoulder toward the tip):"))
        pos = _ask_float(f"   distance from the shoulder to cut #{i}")
        depth = _ask_float(f"   depth of cut #{i} (0 < depth < {blade_height})")
        cuts.append((pos, depth))
        
    cut_angle_deg = _ask_float(
        "6) Cutter angle in degrees (60-100 is typical; if unsure, use 90)",
    )
    
    print(theme.muted("\n --- BOW (the part you hold) ---"))
    bow_length = _ask_float("7) Bow length: from the shoulder to the far edge of the bow")
    bow_height = _ask_float("8) Bow height: full height of the bow (top to bottom)")
    hole_diameter = _ask_float("9) Keyring hole diameter")
    hole_offset = _ask_float("10) Distance from the shoulder to the center of the hole")
    
    profile = KeyProfile(
        name=name,
        blade_length=blade_length,
        blade_height=blade_height,
        thickness=thickness,
        tip_taper_length=tip_taper_length,
        cuts=cuts,
        cut_angle_deg=cut_angle_deg,
        bow_length=bow_length,
        bow_height=bow_height,
        hole_diameter=hole_diameter,
        hole_offset=hole_offset,
    )
    profile.validate()
    return profile