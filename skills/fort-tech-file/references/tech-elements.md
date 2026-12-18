# Elements of a building asset

Definitions as given by the mod author. The third column is the state of this plugin's tooling on 2026-12-04.

| Element | What it is | Our tooling |
|---|---|---|
| Geometry | 3D models made of several LOD levels | LOD 0 rebuilt by script; **LOD 1 to 4 not done** |
| Collision | 3D models not shown in game, the physical representation of the asset | coarse boxes and extruded polygons generated; fine door collision not done |
| Animation | several 3D models, each with its own animation clip | **not done by this pipeline** (door states are still the vanilla files) |
| Geometry reference | a primitive that refers to an existing asset to include in this one | used by the destroyed wall to call the two bridging-column buildings |
| Hard | a closed series of lines defining the asset's shape | generated (outline with talus) |
| Ground_ad | a two-vertex line, a ground-level AI hint | measured absent on vanilla end towers; **not verified** whether and how our generator should emit it |
| Platform | a plane defining where units stand | generated from platform rings; checked against the visible floor |
| Platform ground | a ground-level plane defining how units pass through the destroyed asset | **not generated yet** for rebuilt walls |
| EF line | a line defining unit behaviour at a spot of the platform according to the geometry | generated from platform rings; only the low-wall action is identified by name in our notes, the other action codes are copied from the vanilla pattern |
| Docking line | a line locating the siege engine used to pass the asset | **not generated**; the six `eastern_fort_*` files compared with our gatehouse have none |
| Region zone | a closed series of lines with a logical purpose | **not handled** |
| Pipes | an open series of lines defining how a unit climbs the asset (a teleport) | generated, type 30, groups of three, checked against modelled doors |
| Arrow emitter | a primitive giving the vector a tower arrow is shot from | generated on modelled slits, recess checked |
| Flag | a UI position (to confirm) | **not handled** |

## Gate leaves (measured 14 Dec on `eastern_fort_gateway_e` and our three gates)

- The tech holds **no file name** for the leaves. `piece02` has two states, each with one `gates` element (two collision meshes: closed, ajar), hard lines of type 19 named `gate_closed_hard*` / `gate_ajar_hard*`, the same quads as no-go rings, and effect points. The eight model names (`_gate_closed`, `_gate_open`, `_gate_opening_anim`, ...) are deduced by the game; how is not tested.
- Vanilla leaf: hinge x +-4.5, z 2.0, 0.5 m thick, open at 94 degrees. Ours: hinge z 2.28, 0.78 m thick, open at 88 (87 in the broken state). `tech_vantaux.py <in> <out>` replaces every corner of the vanilla quads by ours and never edits the source; `meta_vantaux.py` writes the 8 `.meta` (6 with sounds only, copied; the fire points of `gate_closed` and `gate_open` moved in front of our thicker leaves).
- Passage of our three gates: half width 4.50 m everywhere; clear width between the open leaves 7.12 m (vanilla 8.04 m).

## Walls turned 45 degrees and stepped bastions (vanilla, measured 14 Dec)

`models2.pack` holds 33 `eastern_fort_*` buildings. The 'angled' walls are turned 45 degrees **in plan**; none follows a slope. Seven of them (angled_joiner, external / internal angled_to_grid and grid_to_angled joiners, external / internal corner): 3 pieces, 3 states, walkway at 15 m, wall 12.5 m deep, two bridging columns called at the destroyed state, 3 006 to 3 353 triangles (351 for the 8.27 m angled_joiner). Ends: (0 ; 0) and (-20 ; 20) for the right angles; 12.93 / 32.93 m for the 45 degree walls. Level change: `straight_stepped_up / _down_10m_square_bastion_a`, 20 m long, walkways at 15 and 25 m joined by one sloped platform 4.0 m wide, 12.0 m long in plan (39.8 degrees), bastion 5 m proud, 2 states only, no column call. Extracts: `_vanilla_angles_et_marches` on the author's PC; plans in project doc 25.

## Measured facts worth keeping

- Vanilla tower: six type-30 pipes in two groups of three; destroyed vanilla tower keeps its 15 m platforms and loses its six pipes.
- Vanilla end towers: L-shaped platforms at 15 m, no pipe, no ground_ad line.
- Vanilla corner tower with extension: joints at x = 0 and z = 20; six pipes entering along the cut-off face, exiting by two tower doors.
- Vanilla straight wall: joint ends are children of the main piece in the tech file.
- Narrowest vanilla stair with a real climb: 4.0 m.

## Scree ramp: a destroyed wall that leads up to the platform behind it (citadel, 7 December; not tested in game)

When a solid block stands right behind a destructible wall, the author wants the rubble to form a ramp up to the platform of that block. Reference implementation: `scripts/kit2/tech_cit_rampe.py`, run after the wall's own tech generation; it changes only the destroyed state of the main piece.

- Platform: ONE planar convex polygon lying on the scree, with the flags of the kit rubble polygons, from 0.5 m under the ground (kit rubble polygons also dip under y = 0) to the edge of the platform behind. Its half width stays 0.5 m off the stumps of the two bridging columns (4.2 m wide at the ground, 0.9 m at the top).
- The platform of the block behind gets a **vertex at each top corner of the scree platform**, so the two polygons share an edge. Whether the game links platforms of two buildings this way is not verified.
- Collision: one wedge 0.25 m under the plane. No EF line on a destroyed state (as in the kit).
- Slope used: 47 degrees over 15 m. Vanilla's steepest measured platform is 47.3 degrees over 10.07 m (`global_ground_large_ramp`); whether units climb 15 m at that slope is not verified.
- **Measure the heap mesh against the platform** (ray casts on a grid): on the first version the heap was 0.55 m under the plane; after the fix the median gap was -0.03 m (-0.37 to +0.31 m).
- The hole between the wall, the block and their neighbours must be a playable platform: fill it with a dedicated building rather than leaving a pit.

## Before generating an element we have never generated

Dump two or three vanilla buildings that have it, measure positions and counts, write the convention here, then generate. Do not guess a format or a meaning.
- Door of a solid block (m12, massif, 13 Dec 2026): five type-30 pipes 0.45 m apart; entries 1.0 m in front of the porch, OUTSIDE the hard outline (as on the rebuilt t1 and t2; the draft had them 0.4 m inside its outline); second and third points on a landing at 11.4 m inside the block; a sloping platform (12 steps, 11.4 to 15 m) leads to the terrace through a well of 5.0 x 1.6 m. The 15 m polygons overlap the landing in plan (two levels), as in the draft. Not tested in game.
- A building that keeps the frame of its draft keeps the draft platforms, EF lines and pipes; only what the new model changes is rewritten (`tech_cit_bloc.py`): footprint, collision, entries of the pipes, EF lines whose end no longer stands on a platform.


## Open gate through a solid block (citadel massif, 15 Dec 2026, not tested in game)

When a passage for troops goes through a block that is not a gate building, do what the tech of the leafless citadel gate (p1) has for its passage:

- hard outline (type 5) and no-go ring in TWO polygons, one each side of the passage, never one polygon around the whole footprint;
- one `ground_ad` line (type 26) across the middle of the passage, 2 m longer than the passage on each side (13 m for 9 m);
- collision open under the vault: solid prisms each side, strips over the passage that start at the height of the vault on their inner edge;
- no `gates` element and no type-19 line when there are no leaves;
- teleport doors of the same block stay clear of the mouths; their entries stay 1.0 m outside the hard outline.

An oblique passage is cut in its own frame (x across, y along the axis) and turned into place; on an oblique face the archivolt profile is stretched by 1 / cos(obliquity). Measure the free length of the face first: mouth length = width / cos(obliquity), and a neighbouring tower limits it.

When a kit wall stands between custom buildings, it keeps its files and its dirt mask (FIXED in the dirt level-matching); the custom neighbours are baked with it as a neighbour and take the whole step at the junction.

## Ground platforms and the low wall (measured 18 Dec 2026 on `eastern_fort_small_wall_straight`)

- **Platforms:** every one has flags `[0,1,0]` (the walkway of `eastern_fort_straight` has `[0,0,0]`).
  - Top: y 8, z -2.4 to 2.3.
  - Ramp to the court, in four slopes: y 8 down to 4 at z 11.5.
- **Hard outline and nogo:** `hard01` (type 5) is a strip from -2.8 to -1.78. The nogo is the same rectangle.
- **`ground_ad` (type 26):** at z -2.5, 0.1 m in front of the edge of the top platform. On `eastern_fort_straight` it is at z 5.0, inside the walkway.
- **EF lines:** 60, actions 1 (20) and 3 (40), every metre, in three rows.
- **Destroyed state:** 28 platforms on the modelled earth ramp, down to y -1.8 at 13 m outside. It calls `eastern_fort_small_wall_bridgingcolumn_right` at x 0 and `_left` at x 20, turned.
- **Docking lines:** none in either wall.

Our ground-level wall follows this pattern (`tech_terreplein.py`, see `fort-modelling-rules/references/terreplein-walls.md`). Not tested in game.
