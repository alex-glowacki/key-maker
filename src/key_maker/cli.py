"""
Key Maker -- measure a pin-tumbler key, get a 3D-printable STL back.

Usage:
    python main.py                      # interactive measurement -> STL
    python main.py --load profile.json  # re-export a previously saved profile
    python main.py --load profile.json --output custon_name.stl
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from key_maker import (
    KeyProfile,
    build_boundary,
    extrude,
    write_stl_binary,
    mesh_volume
)
from key_maker import theme
from key_maker.measure import guide_user


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--load", type=str, help="Load a previously saved profile JSON instead of measuring"
    )
    parser.add_argument("--output", type=str, help="Output STL path (default: <name>.stl)")
    parser.add_argument(
        "--outdir", type=str, default="output", help="Directory for generated files"
    )
    args = parser.parse_args()

    if args.load:
        try:
            profile = KeyProfile.from_json(args.load)
        except (FileNotFoundError, ValueError) as exc:
            print(theme.error(f"Could not load profile: {exc}"))
            return 1
        print(theme.success(f"Loaded profile '{profile.name}' from {args.load}"))
    else:
        try:
            profile = guide_user()
        except ValueError as exc:
            print(theme.error(f"\n{exc}"))
            return 1

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    stl_path = Path(args.output) if args.output else outdir / f"{profile.name}.stl"
    json_path = outdir / f"{profile.name}.json"

    boundary = build_boundary(profile)
    faces = extrude(boundary, profile.thickness)
    write_stl_binary(faces, str(stl_path))
    profile.to_json(json_path)

    volume_mm3 = mesh_volume(faces)

    print("\n" + theme.header("=" * 64))
    print(theme.success(f"Done. {len(faces)} triangles, ~{volume_mm3:.1f} mm^3."))
    print(f"STL:      {stl_path}")
    print(f"Profile:  {json_path}  " + theme.muted("(re-run with --load to tweak & re-export)"))
    print(theme.header("=" * 64))
    return 0


if __name__ == "__main__":
    sys.exit(main())