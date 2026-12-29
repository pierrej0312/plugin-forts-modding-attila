# Elements of a building asset

Definitions as given by the mod author. The third column was written on 2026-12-04 and corrected for LODs, animation and docking lines since.

| Element | What it is | Our tooling |
|---|---|---|
| Geometry | 3D models made of several LOD levels | LOD 0 rebuilt by script; LOD 1 to 4 made by `lods_rmv2.py` then `fixlod_rmv2.py` (`fort-modelling-rules/references/lods.md`) |
| Collision | 3D models not shown in game, the physical representation of the asset | coarse boxes and extruded polygons generated; fine door collision not done |
| Animation | several 3D models, each with its own animation clip | wall falls simulated (`destruction-physics.md`); door leaves from the vanilla curves (`doors.md`) |
| Geometry reference | a primitive that refers to an existing asset to include in this one | used by the destroyed wall to call the two bridging-column buildings |
| Hard | a closed series of lines defining the asset's shape | generated (outline with talus) |
| Ground_ad | a two-vertex line, a ground-level AI hint | measured absent on the four vanilla tower types (straight with extension, corner with extension, end left, end right): a tower gets none; on walls and gates see below |
| Platform | a plane defining where units stand | generated from platform rings; checked against the visible floor |
| Platform ground | "a primitive plane on the ground level which defines how and where unit will pass thru your destroyed asset" (author); flags `[0,1,0]` | generated for the low-wall pattern; **never inside a hard outline, and not for a scree ramp** (see below) |
| EF line | a line defining unit behaviour at a spot of the platform according to the geometry | generated from platform rings; only the low-wall action is identified by name in our notes, the other action codes are copied from the vanilla pattern |
| Docking line | a line locating the siege engine used to pass the asset | lives in the `models_building` row, not in the tech; written from a json list at pack time (`packbuild4.py`, `LISTES=`); **every gate needs one or the map crashes at loading** (the 10 vanilla gateways have two, for `piece01_destruct01` and `piece01_destruct02`; ours one, see `fort-reverse-engineering/references/engine-facts.md`) |
| Region zone | a closed series of lines with a logical purpose (role not known) | **not handled**. Vanilla: `eastern_fort_straight_zone_tech.xml`, `region_zone01` x +-11.5, z 0 to 6.0, `region_zone02` z 6.2 to 9.3, `go_regions` / `no_go_regions` empty |
| Pipes | an open series of lines defining how a unit climbs the asset (a teleport) | generated, type 30, groups of three, checked against modelled doors |
| Arrow emitter | a primitive giving the vector a tower arrow is shot from | generated on modelled slits, recess checked |
| Flag | one marker per tech file, role not documented | written by `kit_fort_logic.py` (`B['flag']`): centre of the tower, 1.3 m above the top. Vanilla: (0 ; 27.2 ; -0.35) on `eastern_fort_tower_c_straight_with_extension`, near the outer face at 18 m on walls |

## Gate leaves (measured 14 Dec on `eastern_fort_gateway_e` and our three gates)

- The tech holds **no file name** for the leaves. `piece02` has two states, each with one `gates` element (two collision meshes: closed, ajar), hard lines of type 19 named `gate_closed_hard*` / `gate_ajar_hard*`, the same quads as no-go rings, and effect points. The eight model names (`_gate_closed`, `_gate_open`, `_gate_opening_anim`, ...) are deduced by the game; how is not tested.
- Vanilla leaf: hinge x +-4.5, z 2.0, 0.5 m thick, open at 94 degrees. Ours: hinge z 2.28, 0.78 m thick, open at 88 (87 in the broken state). `tech_vantaux.py <in> <out>` replaces every corner of the vanilla quads by ours and never edits the source; `meta_vantaux.py` writes the 8 `.meta` (6 with sounds only, copied; the fire points of `gate_closed` and `gate_open` moved in front of our thicker leaves).
- Passage of our three gates: half width 4.50 m everywhere; clear width between the open leaves 7.12 m (vanilla 8.04 m).

## Walls turned 45 degrees and stepped bastions (vanilla, measured 14 Dec)

`models2.pack` holds 33 `eastern_fort_*` buildings. The 'angled' walls are turned 45 degrees **in plan**; none follows a slope. Seven of them (angled_joiner, external / internal angled_to_grid and grid_to_angled joiners, external / internal corner): 3 pieces, 3 states, walkway at 15 m, wall 12.5 m deep, two bridging columns called at the destroyed state, 3 006 to 3 353 triangles (351 for the 8.27 m angled_joiner). Ends: (0 ; 0) and (-20 ; 20) for the right angles; 12.93 / 32.93 m for the 45 degree walls. Two angled walls plus one `angled_joiner` (ends at 7.07 and 12.93) bring the line back onto the 20 m grid. End positions with angles, pan lengths, EF counts: table in `fort-asset/references/findings-5-15-december-2026.md`, section 18. `[measured]` Level change: `straight_stepped_up / _down_10m_square_bastion_a`, 20 m long, walkways at 15 and 25 m joined by one sloped platform 4.0 m wide, 12.0 m long in plan (39.8 degrees), bastion 5 m proud, 2 states only, no column call. Extracts: `_vanilla_angles_et_marches` on the author's PC; plans in project doc 25.

Read again on 24 Dec for the stepped bastion (2 states per piece, damaged terrace with a front notch, end pieces without platform at their second state, `stepped_down` not the plain mirror of `stepped_up`): `fort-asset/references/findings-december-2026.md`, section 18. A tech built on the vanilla tech of the same building keeps its platforms, EF lines and their parents as they are; only outline, no-go ring, collision and boxes are ours (`scripts/kit2/tech_marche.py`).

## Measured facts worth keeping

- Vanilla tower: six type-30 pipes in two groups of three; destroyed vanilla tower keeps its 15 m platforms and loses its six pipes.
- Vanilla end towers: L-shaped platforms at 15 m, no pipe. None of the four vanilla tower types has a ground_ad line.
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
- Door of a solid block (`massif`, `m12`, 13-14 Dec 2026): the module of the kit door wall. Six type-30 pipes in two groups of three; entries 0.5 m apart in front of each door, 1.0 m in front of the face, OUTSIDE the hard outline; second point 0.5 m above the floor and 0.3 m inside the face; the last two points are the kit points, measured from the common axis and from the near edge of the wells. One flat 15 m polygon around a hole of 5.7 x 2.3 m for the two wells on `massif` (5.7 x 2.0 m on the kit wall); near edge of the wells 0.75 m from the face, 4.95 m on `m12` (parapet, 4.0 m of free walkway, kerb). It replaces the draft door (porch, five pipes, landing at 11.4 m). `massif` was changed again on 15 Dec: check its current tech. Not tested in game. `[measured]`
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
- **Docking lines:** none in either wall. (None in a tech file, ever: they are in the `models_building` row. Vanilla rows read on 25 Dec 2026: a straight wall has its whole face line, start (10 ; 0), end (-10 ; 0), outwards (0 ; -1), the outside on the left of the travel direction; a two-pan piece has one segment of 0.25 m near the middle of each pan. Copy the vanilla row of the same piece: `scripts/kit2/b45/biais_cfg.py`, `VAN_DOCK`.)

Our ground-level wall follows this pattern (`tech_terreplein.py`, see `fort-modelling-rules/references/terreplein-walls.md`). Not tested in game.

## Low-wall pattern: EF recipe that works in game (22 December)

Our ground-level walls first kept the EF lines of the 15 m wall (LowWall 0, crenels 18 to 21, Overflow 3) on ground platforms; no vanilla file mixes these, and units could not line up. Recipe measured on `eastern_fort_small_wall_straight` and applied (`tech_terreplein_lignes_small_wall.py`): per metre one HighWall line (action 1) at 1.4 m from the outer edge of the walk, then two Overflow lines (action 3) at +1 m and +2 m; damaged state: the same rows from the remaining edge. Docking line on the wall face (z 0), 0.5 m from the walk. Units line up **[in game]**. Open: on these walls the firing lines are missing during deployment and present once the battle starts (cause not looked for).

## Stairs and ramps walked on foot (21 to 23 December)

- **A stair made of ground platforms stays OUTSIDE the hard outline**, with only narrow strips of outline along its guard rails (as the two side strips of vanilla `stairs_30m`). Inside the outline it is unreachable: that was the state of `stairs_stone`, `stairs_wood`, `stairs_door` and `stairs_door_toit` (`tech_escalier_hors_contour.py`, `tech_porte_escalier_hors_contour.py`).
- **A stair made of normal platforms** `[0,0,0]` (as the 39.8 degree ramp of the vanilla stepped bastion): its foot edge runs between two consecutive corners of the hard outline; flight, landing and walkway share edges with the same two corners; at least 4.0 m at every junction, not only on the platforms (kit rule; the landing link of the elbow piece was widened from 3.5 to 5.05 m, and the behaviour of the units did NOT change: the width was not the cause of their choice). Reference: `tech_cit_coude.py`, which asserts all of this. The path works **[in game: units walk down it]**.
- **Units still prefer the towers to go up**, even when they stand at the foot of the stair. No playable vanilla 15 m wall is known with a walked way up (teleport doors and towers only); the `eastern_display_const_wall_left` / `_right` buildings have one (ground platforms `[0,1,0]`, y 15 to -2.6, 20 to 34 degrees, no pipe) `[measured]`, not checked in a siege. No setting known.
- **A teleport entry is at ground level and outside the hard outline** (92 of 92 vanilla entries). Door walls whose entries sit on a landing at 7.5 m did not work in game, before and after the stair was taken out of the outline.
- Vanilla towers and gates get units on their platforms even when everything else is broken; do not take "it works on towers" as proof that the walls are fine.

## Rules from the 5 December audits (towers and gates) (restored in 0.9.3 from 0.7.9)

- **Every modelled arrow slit has an arrow emitter** (brattice slits, low slits and city-side slits included), and no emitter stands where there is no slit. The scripted check must look for both: emitters without a slit and slits without an emitter. (The kit towers have 11 to 14 emitters; the 13 of the audit is the tower of 5 December.)
- **No EF line inside a tower tunnel**, none on a landing that faces a blank wall, and none within 0.7 m of a pipe exit: filter by zone when the lines are tiled. Vanilla has no EF line inside the footprint of its towers.
- **Collision reaches the top of the model** (crown, merlons, brattices) and wall-end pieces are full blocks. Measured: vanilla wall-end collision 31.6 m3; a thin-skin copy gave 6.4 to 6.9 m3.
- **Smoke and torches as vanilla** (author's rule for tower tech): 4 to 8 `action_vfx_fire_smoke_small_loop` per tower, and `vfx_att` assigns every collision face to exactly one of them; `torch_sconce` file references with local X = outward normal, Y = up. The `u` field of a file reference is not understood.
- After any change of collision, rebuild `vfx_att` (indices pointing at faces that no longer exist were found) and give each piece its own collision node index.
- Platform edges at a joint are the wall's: z 9.0 on the city side, never on top of the 0.20 m lip.
- A tech file copied from vanilla describes the vanilla building. When the model is rebuilt, collision, hard outline, oil volume, torch anchors and EF codes must be regenerated from the model.

## Pipes: 8 waypoints like vanilla (5 Dec 2026) (restored in 0.9.3 from 0.7.9)

Read on `eastern_fort_tower_c_straight_with_extension`: outside at ground, threshold, deep in the corridor at ground; three hidden points upstairs at floor + 0.28 m; two exit points. Ours had 4. `kit2/tech_tours3.py` (`huit`) builds them; the three hidden points sit inside the mass between the ground doors and the tunnel. Checks treat only the last two points as exits. "Not verified in game" was written on 5 December; on 23 December units were seen going up by the towers, but not the descent. The entry is at ground level and outside the hard outline (section "Stairs and ramps walked on foot").

## Gates, version 3 (5 Dec 2026) (restored in 0.9.3 from 0.7.9)

- **Emitters come from the model's slit list, not from an older tech file.** The gatehouse kit tech had 14 emitters at positions of a previous design; the model has 20 slits (gatehouse of 5 December, redone on 18 December). Either generate emitters from the list the builder writes (`gh2_info.json`) or from the builder's constants, then run `controle_tech.py` (a recess of 0.2 to 0.8 m in front of every emitter). Vanilla `eastern_fort_gateway_e` has no emitter at all: the one-per-slit rule is the author's.
- **Sloped platform**: a platform polygon may be a tilted quad (4 vertices from walkway height at the foot to the top height). Give it the same winding as the horizontal platforms and insert the neighbours' vertices on shared edges. Collision under it stays below the plane (stepped boxes). Notes: the firing steps that were the example are dropped; the shared edges must have the SAME two corners (`engine-facts.md`, Platform links); a normal tilted platform of 38.9 degrees was walked down in game on 23 December, 41.5 degrees was never tested.
- **Firing rows on a raised platform**: copy the standing rows of the straight wall tile (rows at 1.0 and 2.0 m behind the platform's front edge), set their height and their `parent` to the new platform. `ef_sol.py` (not in the plugin on 24 Dec 2026) then checks that every line point stands on a floor. Rebuild the `EFLines` of the `models_building` row afterwards.
- **piece02 keeps both states** (closed, broken): the generator trims every piece to its intact state; take piece02 back from the kit tech file.
- Scripts: `tech_gateway2.py`, `tech_damascus3.py`, `tech_gatehouse3.py`. They are no longer "test copies only": `refait_gatehouse.sh` uses `tech_gatehouse3.py` for the delivered file, then `tech_vantaux.py` and `gatehouse_jonction_bouts.py`.

## After the tech review of lot v7 (5 Dec 2026) (restored in 0.9.3 from 0.7.9)

Shared helpers: `scripts/kit2/tech_common.py`.

- **Hard outline, no-go zone and bounding boxes are rebuilt from the model footprint whenever the footprint changes.** The gateway kept the vanilla ones: piers 0.75 m outside, 11.5 m2 of empty ground enclosed, plinth outside.
- **Every piece is checked, not only piece01**: the gateway brattice (piece05) kept the collision, bbox and smoke of the vanilla oil box.
- **Platforms share whole edges** in vanilla (0 partial link on four files). `stitch(d)` inserts the missing vertices, in every state since the v9 review; `partial_links(d)` counts what is left. Between two buildings the game links only edges with the same two corners (`engine-facts.md`).
- **Collision above an arched opening**: stepped boxes from the arch (`drop_steps`, `pointed_steps`, `arch_boxes`), never a slab from the springing (closes the arch) nor nothing (through hole above the leaves).
- **Wall ends follow the batter** (`end_boxes`, `batter`): the plain end box stood 1.9 m in front of the wall face. The batters were redone on 16 December (straight, battered, straight): check that `batter` follows the new profile.
- **Smoke anchors and torches on every main piece**, every collision face attached to the nearest anchor (`smoke`, `attach`, `torch`); joint pieces copied from the 20 m wall need their anchor moved to the real joint (`cap_vfx`).
- **Pipes**: first point 1 m outside the hard outline, second 1 m inside (vanilla); ours were 0.5 m outside and on the edge.
- **Standing lines (action 3) where there is no lip**: low-wall actions (18 to 21) in front of a crenel that goes down to the floor face nothing.

## Fire emitters and their face lists (26 Dec 2026: crash in battle, fixed, confirmed in game)

- Each destruct state has fire emitters (`vfx`, and `vfx2` on gates) and, for each emitter, a list of numbers (`vfx_att`, `vfx2_att`). **Each number is a face of the collision mesh of that state.** On `roman_fort_gateway_e` the lists of a state share out its faces (piece04: 32 faces, two lists of 19 and 13). On a gate piece the lists point into the gate collisions (closed, ajar). [measured]
- A number at or beyond the face count crashes the game when the building catches fire: access violation in `Empire.Retail.dll` + 0x1829491 (game 1.6.0), in the function that switches burning faces on and off and sums their area. It does not check the number before reading the face. The crash came a few seconds after the assault order, with no crash report. [measured on the dump] [in game]
- Cause on our side: the two stepped bastions kept the vanilla lists (numbers up to 292) on a collision mesh of 188 faces; `citadelle_m6b` state 3 had numbers up to 35 for 8 faces.
- **Rule: whenever a collision mesh is rebuilt, rebuild the face lists of its emitters.** `scripts/checks/vfxfix.py` gives each face to the emitter nearest to its centre. `scripts/checks/vfxcheck.py` (argument `all` for the whole pack) must report 0 before any pack is built.
- Collision face on disk, 81 bytes: u32 number, u8 0, 3 x u32 vertices, then 3 edges of 5 x u32 (vertex a, vertex b, own face, edge rank 0 to 2, neighbour face or 0xFFFFFFFF), then u32 0. In memory a face takes 88 bytes. `scripts/checks/collcheck.py` checks numbers, edges and neighbours. [measured]

## Passage in front of the gate leaves (26 Dec 2026, confirmed in game)

- The ram goes to the docking line of the gate (0.25 m wide, 1 m in front of the leaves) between the two hard outlines of the building.
- Measured: vanilla gateways leave 10.2 m between the hard outlines at 1.5 m in front of the line and are open beyond 3 m; our `gateway` leaves 10.54 m (x = +-5.27) from 0.6 m to 3.6 m in front of the line. The ram reached it (23 Dec).
- `gatehouse` (9 m wide over 7.1 m) and `gate_damascus` (9 m over 3.5 m, then a funnel): the ram did not move. With the hard outlines and their no-go polygons opened to x = +-5.27 up to z = -0.1 (`scripts/kit2/oneoff/couloir_portes.py`), the rams destroyed every gate. [in game]
- **Rule: at least 10.5 m between the hard outlines from the front of the building to 0.6 m before the leaves.** The outline may enter the visible masonry (0.77 m each side here). The smallest width the game accepts is not known: 9 m fails, 10.54 m works.
- A changed hard outline needs the packs rebuilt and the map regenerated. The kit pieces are not in `assembly_kit/working_data`: TEd and BOB read them from the packs.

## Stairs that units climb (26 and 27 Dec 2026, confirmed in game)

Climbed: one flight of 15 m at 45 degrees along the city face, five platform polygons with flags `[0,0,0]`, a landing of 4.7 m sharing an edge with the walkway, no pipe, the whole stair inside a closed hard outline whose two corners hold the foot edge; widths 7.5, 5 and 4 m. The lane starts 1.2 m behind the city face (z 10.5) because the hard band of a straight neighbour reaches there.

Never climbed: the same kind of stair with the ground flag `[0,1,0]` on its polygons and an open hard polyline leaving the stair outside (door walls, old stone and wood stair walls). Which of the two differences matters is not isolated: change both.

A stair wall of three states keeps its stair platforms in states 1 and 2 when the damaged model keeps the stair (measure it with `kit2/hprobe.py`); the destroyed state has ground platforms seated on the mound. The column on the landing side keeps a stump of the landing: its hard outline must cover it.

Teleports (type-30 pipes): the 110 of the vanilla `models2.pack` all start at y 0. A pipe entering on a landing is not known to work.

## Stair foot and gate ends (28 Dec 2026, confirmed in game)

**Elbow piece `gate_elbow`** (one piece, one state, `unbreachable_fort_wall`, stair 4.1 to 5 m wide at 38.9 degrees). Never climbed, always descended, while the kit stair walls (45 degrees) and citadel stairs e1 and e2 (36 to 39 degrees, ONE platform polygon from 0 to 15 m, no `ground_ad`, no EF line) were climbed. Three edits changed nothing in game: the flight cut in six polygons, a `ground_ad` line added, the lane narrowed to 4.1 m to clear the neighbour's band. The fourth cured it: the foot edge moved from x -9.7 to x -10, the end of the piece, and the outline redrawn without its 0.3 m notch, with vertices at both ends of the foot edge `(-10;10.5)` and `(-10;14.6)`. No compile of the map was needed.

Ruled out by measure on pieces that work: slope, number of polygons per flight, `ground_ad`, building category, winding of the hard outline, terrain at the foot (flat within 0.5 m), neighbours' outlines.

**Gate `gate_damascus` and its two links.** Units stopped at the end of the gate walkway and never stepped on the links, although the tile check counted 4 shared edges per side. Three edits changed nothing: link outline stopping 0.6 m before the gate, link outline to the piece end, gate outline moved from +-28.6 to +-28.0 (the walkway end). The cure: on the gate, the passage platforms of piece01 covered z 2 to 7 and the joint pieces piece03 / piece04 z 0.5 to 3, so z 2 to 3 was covered twice and one stretch of the end edge had two owners. Passage reduced to z 3 to 7. The kit gateway, gatehouse and tower have joint z 0.5 to 3 and walkway from z 3, no overlap.

**Link piece between a custom gate and the kit** (`gate_damascus_link_grid`, `gate_damascus_link_short`): one piece, one state, indestructible, built by `kit2/kit_biais.py` with the option `lien` (no siege cuts, solid crenels at the gate end). Its platform carries at the gate end the corners of the gate's end edge (here z 0.5, 2, 3, 7, 9: the joint pieces of the gate keep a vertex at z 2) and at the free end the kit corners (0.5, 3, 9).

**Bridges and engines (solved the same evening, see the last section of this file).** Ram (capsule radius 4.5 m) and siege tower (3.5 m) refuse the flat kit bridge on a test map and on Jerusalem; infantry crosses. Not the cause, each tested in game: go zone width, attack order against plain move order (so not docking), `collision_3d` true or false in the db row. Measured free width 16.8 m on the test map, 11 to 30 m on Jerusalem.

## Siege engines look at the relief only (28 and 29 Dec 2026, six tests in game)

A ram ordered across a trench on a flat strip of ground, same gate behind it each time:

| Flat ground | Between the steep-terrain outlines | Go zone | Between the no-go zones | Ram |
|---|---|---|---|---|
| 16 m | 10 m | 17 m | 17 m | goes round |
| 28 to 30 m | 20 m | 27 m | 26 m | crosses |
| 28 to 30 m | 20 m | 27 m | 19 m | crosses |
| 28 to 30 m | 20 m | 17 m | 16 m | crosses |
| 22 m | 14 m | 17 m | 16 m | crosses |
| 22 m printed by the wide bridge (deck of 24 m) | 12 m | 17 m | 16 m | crosses, on the bridge building |

Only the relief column follows the result. A go zone does not open a passage for an engine where the compiled `terrain_outlines.xml` leaves it too little room; no-go zones 16 m apart do not stop it. The steep outline forms 3 to 5 m inside each edge of the flat, on a grid of 2 m (a compile with 20 m of flat gave 10 m, not tested in game). Threshold: between 10 and 12 m from outline to outline. The first five tests had no bridge building; the sixth is the wide kit bridge. **Working rule: at least 22 m of flat relief, 14 m between the terrain outlines.** Infantry crossed in every case.

Consequence for bridges: a deck of 16.2 m on its relief leaves 8 to 10 m between the terrain outlines (8 m measured on the test map with the bridge), which is the refused case. Widen the relief under the deck to 22 m; whether the deck follows (bridges of 22 m) or stays at 16 m on a wider relief is the author's choice. Verified on 29 Dec with `crusader_jerusalem_fort_bridge_stone_wide` (see `fort-modelling-rules/references/bridges.md`).
