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

## Measured facts worth keeping

- Vanilla tower: six type-30 pipes in two groups of three; destroyed vanilla tower keeps its 15 m platforms and loses its six pipes.
- Vanilla end towers: L-shaped platforms at 15 m, no pipe, no ground_ad line.
- Vanilla corner tower with extension: joints at x = 0 and z = 20; six pipes entering along the cut-off face, exiting by two tower doors.
- Vanilla straight wall: joint ends are children of the main piece in the tech file.
- Narrowest vanilla stair with a real climb: 4.0 m.

## Before generating an element we have never generated

Dump two or three vanilla buildings that have it, measure positions and counts, write the convention here, then generate. Do not guess a format or a meaning.

## Rules from the 5 December audits (towers and gates)

- **Every modelled arrow slit has an arrow emitter** (brattice slits, low slits and city-side slits included), and no emitter stands where there is no slit. The scripted check must look for both: emitters without a slit and slits without an emitter.
- **No EF line inside a tower tunnel** and none within 0.7 m of a pipe exit. Vanilla has no EF line inside the footprint of its towers.
- **Collision reaches the top of the model** (crown, merlons, brattices) and wall-end pieces are full blocks. Measured: vanilla wall-end collision 31.6 m3; a thin-skin copy gave 6.4 to 6.9 m3.
- **Smoke and torches as vanilla**: 4 to 8 `action_vfx_fire_smoke_small_loop` per tower, and `vfx_att` assigns every collision face to exactly one of them; `torch_sconce` file references with local X = outward normal, Y = up. The `u` field of a file reference is not understood.
- After any change of collision, rebuild `vfx_att` (indices pointing at faces that no longer exist were found) and give each piece its own collision node index.
- Platform edges at a joint are the wall's: z 9.0 on the city side, never on top of the 0.20 m lip.
- A tech file copied from vanilla describes the vanilla building. When the model is rebuilt, collision, hard outline, oil volume, torch anchors and EF codes must be regenerated from the model.


## Pipes: 8 waypoints like vanilla (5 Dec 2026)
Read on `eastern_fort_tower_c_straight_with_extension`: outside at ground, threshold, deep in the corridor at ground; three hidden points upstairs at floor + 0.28 m; two exit points. Ours had 4. `kit2/tech_tours3.py` (`huit`) builds them; the three hidden points sit inside the mass between the ground doors and the tunnel. Checks treat only the last two points as exits. Not verified in game.
Author's rules for tower tech: one arrow emitter per modelled slit (13 on a tower), no EF line inside the tunnel or on pipe exits, collision up to the merlons, smoke and torches like vanilla.

## Gates, version 3 (5 Dec 2026)

- **Emitters come from the model's slit list, not from an older tech file.** The gatehouse kit tech had 14 emitters at positions of a previous design; the model has 20 slits. Either generate emitters from the list the builder writes (`gh2_info.json`) or from the builder's constants, then run `controle_tech.py` (a recess of 0.2 to 0.8 m in front of every emitter). Vanilla `eastern_fort_gateway_e` has no emitter at all: the one-per-slit rule is the author's.
- **Sloped platform**: a platform polygon may be a tilted quad (firing steps: 4 vertices from walkway height at the foot to the top height). Give it the same winding as the horizontal platforms and insert the neighbours' vertices on shared edges. Collision under it stays below the plane (stepped boxes). Game behaviour of a 41.5 degree platform is not tested.
- **Firing rows on a raised platform**: copy the standing rows of the straight wall tile (rows at 1.0 and 2.0 m behind the platform's front edge), set their height and their `parent` to the new platform. `ef_sol.py` then checks that every line point stands on a floor.
- **No EF line in tunnels or on landings that face a blank wall**: filter by zone when the lines are tiled.
- **piece02 keeps both states** (closed, broken): the generator trims every piece to its intact state; take piece02 back from the kit tech file.
- Scripts: `tech_gateway2.py`, `tech_damascus3.py`, `tech_gatehouse3.py` (test copies only).
