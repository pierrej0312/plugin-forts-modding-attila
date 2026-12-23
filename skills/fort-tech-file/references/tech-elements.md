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
| Platform ground | a ground-level plane (`[0,1,0]`) | generated for the low-wall pattern; **never inside a hard outline, and not for a scree ramp** (see below) |
| EF line | a line defining unit behaviour at a spot of the platform according to the geometry | generated from platform rings; only the low-wall action is identified by name in our notes, the other action codes are copied from the vanilla pattern |
| Docking line | a line locating the siege engine used to pass the asset | lives in the `models_building` row, not in the tech; written from a json list at pack time (`packbuild4.py`, `LISTES=`); **every gate needs one or the map crashes at loading** |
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

## Scree ramp: a destroyed wall that leads up to the platform behind it (citadel, 7 December; redone 23 December)

**The first recipe below failed in game: units did not climb a ground platform `[0,1,0]` from -0.5 m to 15 m without an outline (m6b, 22 December).** Redone as ONE normal platform `[0,0,0]`, planar, 5 corners, with a hard outline and no-go ring under the ramp between the two breach columns; the foot edge runs between two consecutive outline corners with the terrain within 1.0 m; the two top edges have the same corners as the two edges of the block behind. Not retested in game; the 47 degree slope is still unverified (vanilla ramps are about 40).

When a solid block stands right behind a destructible wall, the author wants the rubble to form a ramp up to the platform of that block. Reference implementation: `scripts/kit2/tech_cit_rampe.py`, run after the wall's own tech generation; it changes only the destroyed state of the main piece.

- Platform: ONE planar convex polygon lying on the scree, with the flags of the kit rubble polygons, from 0.5 m under the ground (kit rubble polygons also dip under y = 0) to the edge of the platform behind. Its half width stays 0.5 m off the stumps of the two bridging columns (4.2 m wide at the ground, 0.9 m at the top).
- The platform of the block behind gets a **vertex at each top corner of the scree platform**, so the two polygons share an edge: same two corners within 1.4 cm in plan and 10 cm in height (rule read in the game's code, see `engine-facts.md`, Platform links).
- Collision: one wedge 0.25 m under the plane. No EF line on a destroyed state (as in the kit).
- Slope used: 47 degrees over 15 m. Vanilla's steepest measured platform is 47.3 degrees over 10.07 m (`global_ground_large_ramp`); whether units climb 15 m at that slope is not verified.
- **Measure the heap mesh against the platform** (ray casts on a grid): on the first version the heap was 0.55 m under the plane; after the fix the median gap was -0.03 m (-0.37 to +0.31 m).
- The hole between the wall, the block and their neighbours must be a playable platform: fill it with a dedicated building rather than leaving a pit.

## Before generating an element we have never generated

Dump two or three vanilla buildings that have it, measure positions and counts, write the convention here, then generate. Do not guess a format or a meaning.
- Door of a solid block (m12, massif, 13 Dec 2026): five type-30 pipes 0.45 m apart; entries 1.0 m in front of the porch, OUTSIDE the hard outline (as on the rebuilt t1 and t2; the draft had them 0.4 m inside its outline); second and third points on a landing at 11.4 m inside the block; a sloping platform (12 steps, 11.4 to 15 m) leads to the terrace through a well of 5.0 x 1.6 m. The 15 m polygons overlap the landing in plan (two levels), as in the draft. Not tested in game.
- A building that keeps the frame of its draft keeps the draft platforms, EF lines and pipes; only what the new model changes is rewritten (`tech_cit_bloc.py`): footprint, collision, entries of the pipes, EF lines whose end no longer stands on a platform.


## Open gate through a solid block (citadel massif, 15 Dec 2026; corrected and walked in game 22 Dec)

When a passage for troops goes through a block that is not a gate building, do what the tech of the leafless citadel gate (p1) has for its passage:

- hard outline (type 5) and no-go ring in TWO polygons, one each side of the passage, never one polygon around the whole footprint;
- **no `ground_ad` line across the passage, and the two outlines named `outline01_hard` / `outline02_hard`.** With a `ground_ad` across the tunnel and outlines named `hard01` / `hard02`, the tunnel of the massif showed a red cross in game; with both changed, units walk through **[in game, 22 December; the two changes were made together]**;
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

## Low-wall pattern: EF recipe that works in game (22 December)

Our ground-level walls first kept the EF lines of the 15 m wall (LowWall 0, crenels 18 to 21, Overflow 3) on ground platforms; no vanilla file mixes these, and units could not line up. Recipe measured on `eastern_fort_small_wall_straight` and applied (`tech_terreplein_lignes_small_wall.py`): per metre one HighWall line (action 1) at 1.4 m from the outer edge of the walk, then two Overflow lines (action 3) at +1 m and +2 m; damaged state: the same rows from the remaining edge. Docking line on the wall face (z 0), 0.5 m from the walk. Units line up **[in game]**. Open: on these walls the firing lines are missing during deployment and present once the battle starts (cause not looked for).

## Stairs and ramps walked on foot (21 to 23 December)

- **A stair made of ground platforms stays OUTSIDE the hard outline**, with only narrow strips of outline along its guard rails (as the two side strips of vanilla `stairs_30m`). Inside the outline it is unreachable: that was the state of `stairs_stone`, `stairs_wood`, `stairs_door` and `stairs_door_toit` (`tech_escalier_hors_contour.py`, `tech_porte_escalier_hors_contour.py`).
- **A stair made of normal platforms** `[0,0,0]` (as the 39.8 degree ramp of the vanilla stepped bastion): its foot edge runs between two consecutive corners of the hard outline; flight, landing and walkway share edges with the same two corners; at least 4.0 m at every junction, not only on the platforms (kit rule; the landing link of the elbow piece was widened from 3.5 to 5.05 m, and the behaviour of the units did NOT change: the width was not the cause of their choice). Reference: `tech_cit_coude.py`, which asserts all of this. The path works **[in game: units walk down it]**.
- **Units still prefer the towers to go up**, even when they stand at the foot of the stair. Vanilla 15 m walls have no walked way up at all (teleport doors and towers only). No setting known.
- **A teleport entry is at ground level and outside the hard outline** (92 of 92 vanilla entries). Door walls whose entries sit on a landing at 7.5 m did not work in game, before and after the stair was taken out of the outline.
- Vanilla towers and gates get units on their platforms even when everything else is broken; do not take "it works on towers" as proof that the walls are fine.
