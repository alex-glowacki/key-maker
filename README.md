# Key Duplicator

Measure a standard pin-tumbler key with a caliper, answer a few prompts,
and get back a 3D-printable STL of the blade. No CAD software, no
external mesh libraries -- just the Python standard library.

## Requirements

- Python 3.9+
- Nothing else at runtime -- everything used is stdlib. `pyproject.toml`
  exists purely for standard packaging/install ergonomics, not because
  there's a dependency to pin.

## Usage

Run directly, no install needed:

```bash
python main.py
```

Or install it as a command (editable install, so edits to the source
take effect immediately):

```bash
pip install -e .
key-duplicator
```

Follow the prompts. You'll need a caliper (0.01-0.1mm resolution ideal).
When it's done you'll have:

```
output/
├── <name>.stl    # the 3D-printable blade
└── <name>.json   # every measurement you entered
```

Re-export without re-measuring (e.g. after tweaking a value by hand in
the JSON file):

```bash
python main.py --load output/<name>.json
# or, if installed:
key-duplicator --load output/<name>.json
```

## What gets measured

| # | Measurement | Where |
|---|---|---|
| 1 | Blade length | Shoulder to tip |
| 2 | Blade height | Bottom edge to top edge, near the shoulder (uncut) |
| 3 | Thickness | The thin dimension, edge to edge |
| 4 | Tip taper length | How far back the tip narrows to a point |
| 5-6 | Cuts | Distance from shoulder + depth, for each notch |
| 7 | Cutter angle | Usually 90° if unsure |
| 8-9 | Bow length/height | The part you hold |
| 10 | Hole diameter + offset | The keyring hole |

## Accuracy, honestly

This is a maker/hobbyist tool, not a locksmith-grade decoder:

- **Caliper error compounds.** Being off by 0.2mm on a cut depth is the
  difference between a key that works and one that doesn't. Measure
  each cut twice.
- **No manufacturer bitting database is built in on purpose** --
  every dimension comes from your own measurements, so nothing here
  claims to be an authoritative spec for any real-world key brand.
- **Printed plastic keys are soft.** PLA/PETG will wear fast and can
  snap in a stiff lock; treat a printed key as a fitting-check /
  short-term spare, not a permanent replacement. For daily use, take
  the generated dimensions to a locksmith or cut the file on a metal
  blank instead.
- The bow (the part you hold) is a simple rounded-rectangle shape with
  a keyring hole -- it doesn't try to replicate a specific manufacturer's
  head logo/shape.

## How it works (if you want to read the code)

1. `measure.py` turns your answers into a `KeyProfile`.
2. `geometry.py` builds the blade's 2D side-profile as a single closed
   polygon -- the V-shaped cuts, the tapered tip, and the bow with its
   keyring hole (merged into the outline with a hairline "bridge" so it
   triangulates as one simple polygon instead of needing a full
   boolean/CSG library).
3. `triangulate.py` is a small ear-clipping triangulator (stdlib only).
4. `mesh_export.py` extrudes the flat triangulated shape into a solid
   (top cap + bottom cap + side walls) and writes a binary STL.

## Printing tips

- Orient flat on the print bed (as generated) -- no supports needed.
- 100% infill, 3+ perimeters. This is a small, thin, load-bearing part;
  under-infilling it is the #1 cause of a snapped key.
- PETG > PLA for toughness if your printer/filament supports it.