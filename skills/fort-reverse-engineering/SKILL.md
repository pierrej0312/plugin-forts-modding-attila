---
name: fort-reverse-engineering
description: Method for reverse engineering vanilla Total War Attila buildings before designing a new asset - extracting models and tech files, measuring pieces, joints, platforms, pipes, emitters, stair widths and triangle counts per LOD. Use when a question starts with "how does vanilla do", "what does the game expect", when a new asset type has no precedent in the kit, or before answering any question about game behaviour that has not been measured.
---

# Reverse engineering vanilla

Rule of the project: **verify by measuring vanilla rather than guessing**. An answer that is not measured or sourced is labelled "not verified".

## When

- Before modelling any new asset type: find the closest vanilla building.
- Before generating a tech element never generated before.
- When another dev makes a claim about the game ("CA only put those corner pieces in to make room for the doors"): measure, then answer with numbers.
- When a design has no vanilla precedent (our outside stairs): say so; it raises the need for an in-game test.

## Method

1. **Locate** the vanilla building key (for example `eastern_fort_tower_b_corner_with_extension`) and extract its `rigid_model_v2` files and `_tech.cs2.parsed` from the game pack into a `_vanilla_<topic>` folder. Read only; never write to game files or to WCE.
2. **Dump the tech file** (`scripts/van/dump_tech.py`, `scripts/tech/cs2rw.py`): pieces and parents, destruct states, bounding box, platforms, pipes, EF lines by action, emitters, hard outline, calls to other buildings.
3. **Import the models** in Blender with the rmv2 import add-on (not bundled; see the README) and measure: footprint, joints, heights, piece split, triangles per LOD.
4. **Survey when one sample is not enough**: scan all tech files for the feature (the 4.0 m stair width came from all sloped platforms of 786 vanilla tech files).
5. **Write the facts** in the project docs with the mention "measured", the file names and the date. Separate what vanilla does from the rule we derive.

## Facts already measured

See `../fort-tech-file/references/tech-elements.md` and `../fort-modelling-rules/references/towers-and-gates.md`.

Triangle counts, LOD 0 then lower LODs:

| Vanilla piece | Triangles per LOD |
|---|---|
| `eastern_fort_tower_b_corner_with_extension` piece01 | 5 872 / 2 371 / 731 / 130 |
| `eastern_fort_tower_c_straight_with_extension` piece01 | 4 039 / 2 991 / 1 703 / 542 / 96 |
| `eastern_fort_tower_end_left`, `eastern_fort_tower_end_right` | 4 337 each (LOD 0) |
| `eastern_fort_gateway_e` main piece | 1 667 (LOD 0) |
| `eastern_fort_straight` piece01, intact | 1 107 (LOD 0) |
| `eastern_fort_straight` piece01, damaged | 4 173 / 2 949 / 1 430 / 372 / 47 |
| `eastern_fort_straight` piece01, destroyed | 3 430 (LOD 0) |

Ours at LOD 0: current tower 3 710, corner tower v5 4 685, Damascus gate 7 104, straight wall 402.

## History is reverse engineering too

A reference photo shows the building as it is today. Use the `historian` agent to establish the state at the mod's date before copying the photo.

For alpha overlays (corner chains) and the files BOB writes next to a building, read `references/alpha-overlays-and-bob-files.md`.

Facts already measured in game files (frames, pivots, rmv2 format, texture slots, DXT1 / DXT5, tech elements, TEd rotation, columns, pipes) are in `references/engine-facts.md`. Use them before measuring again, and re-measure if a file disagrees.
