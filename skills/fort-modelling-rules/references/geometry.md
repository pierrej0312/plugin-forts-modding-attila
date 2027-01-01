# Geometry

## Accepted and refused

- Nested pieces are accepted (a string course laid on a wall).
- Refused: broken shapes, flipped faces (taken as invisible in game, so holes: the author says so, not verified on a test), several vertices at the same place inside one piece, a wall cut into parts with no shared vertex, an arch made of loose fragments, a floating slab, a thin blade of stone left by a cut.
- The reference for cleanliness is the author's own models.

## How to build

- Closed primitives with a role per face (courtine, bossage, parapet, corniche, cordon, dessus, walk, noir, hidden). Union the solids, subtract the voids with the exact boolean solver, then run the common finishing step (`kit2_lib.finish`): cuts at atlas tile limits, roles to UV zones, seams, split of stone and walkway.
- Vertices welded in the edit file; sharp edges above 30 degrees; seams at UV island borders. Vertex splitting happens only at export.
- No n-gon at export: the rmv2 exporter computes tangents only on triangles and quads; triangulate at export time.
- Faces under ground (below -2 m) removed; foundations kept down to -2 m because terrain can slope (first rule of the kit; **-18 m on the citadel since 29 Nov 2026 and on every building since 18 Dec**, see `walls.md`). Everything below z = 0 goes to the foundation atlas zone and faces are cut at z = 0.
- A cut (break surface, cage, stair) never ends on a coordinate already used by another cut: it creates edges shared by three faces.
- A break surface never passes within 0.5 m of a void (it leaves a floating slab). Check: under each break face, no stone underside closer than 0.6 m.
- The vault of a gate passage starts behind the door leaves, leaving a solid tympanum above them; otherwise daylight shows over the doors.
- A wall role tiled every 15.2 m stretches above 15.2 m: use the tower stone role for faces that go higher.

- **Never identify an object by a long name.** Blender truncates names at 63 characters. A LOD 0 found by "lod0 in name" failed on `jerusalem_fort_straight_stairs_door_toit_...`: all five LODs were taken, five walls were exported on top of each other and the facade rendered black. Select by a property (camera distance, LOD level).
- A mirror in a frame change (game to Blender) flips normals: fix the orientation of each generated block separately, not with one global recalculation.
- After a destruction cut, dissolve degenerate faces and remove detached islands smaller than 0.45 m (cornice stubs).
- **A solid added flush on a face that is not along an axis breaks the boolean.** Built square in the frame of its face and turned into place, its outer face is only nearly in the plane of the face of the body: the exact solver leaves slivers, which become open or triple edges after welding (parapets added on a block: m12 face at 26.6 degrees, massif north and south-west faces; a crenellated profile instead of low wall plus merlons was not enough). Build it the other way round: the body rises to the top of the merlons with each outer face in ONE plane, then the terrace is cut out behind the parapet (inset polygon), the crenels and loops are cut through, and only overhanging parts (cap stones, porch) are added (`cit_bloc.py`). A piece that is square in one frame can still be built there and turned after the booleans (`piece(..., M=...)`).
- A face of an added or cut solid never passes exactly through a vertical edge of the body, unless both are built from the very same coordinates (a strip written from the polygon vertices is fine; a box whose end is computed to land on the corner is not).
- **A cut that removes a parapet must be wider than its coping.** Merlon copings overhang the parapet by `CAPO` (0.04 m) on each side. A cut box drawn 0.02 m outside the parapet faces removes the merlons and leaves the two 0.02 m lips of every coping: thin bars hanging 1.6 m above the terrace (kit gateway and citadel gates p1 / p2, delivered that way from 5 to 14 Dec). Size the cut from the widest thing it must remove (`PI_ - CAPO - 0.02 .. OZ + CAPO + 0.02`), and run `floating_groups.py` on the result.
- **A face made by a cut takes the role of the cutter's face, so give the cutter one role per face.** A cut box with the single role `walk` paves the floor it uncovers and also paints the vertical end of whatever it cuts through: stripes (ends of the cut merlons of the gateway end pieces, 14 Dec). Build the cutter as a prism with a role list. Role `x` means hidden: its UV has no height, so never give it to a face that rises above a walkway (back of the brattice roof, 0.7 m above the terrace). Role `courtine` clamps the texture height at 15.2 m: a face that goes higher is `parapet` above the walkway. Run `uv_scale_scan.py` and `uv_collapsed_scan.py`.
- **`kit2_lib.finish` now repairs three causes of striped or distorted faces (14 Dec).** (1) A vertical face with the role `dessus` (end face left by a `siege` cut) is unfolded as `courtine`. (2) A `courtine` or `x` face that rises above 15.2 m is cut at the walkway level (largest `z_parapet_refs` not above 15.2) and its upper part becomes `parapet`; switch off with `COURTINE_HAUTE=0`. (3) A vault whose axis is oblique in plan is unfolded along its own axis (found from the normals); vaults along x or y, and components made of two crossing vaults, are unchanged; switch off with `VOUTE_OBLIQUE=0`. A model built before that date keeps its old UVs until it is rebuilt.
- **Faces that must be flush are united in an axis-aligned frame, never after a 45 degree move.** Moved by 45 degrees, a parapet face and the wall face under it are no longer exactly coplanar in floats, and the exact boolean leaves non-manifold edges (6 and 9 on two end pieces, 14 December). A wall in several pans (`kit_biais.py`): build AND finish each pan in its own frame, let it run past the corner, end it with one oblique cut along the mitre plane, delete the faces of that cut, then move the pan and join. Give both pans the same section at the corner (solid parapet, same merlon top) so the cut edges coincide. The pan must run past the corner by more than the wall thickness times tan(turn / 2): 3 m was too short for the city face of an inner corner (a slot showed on the first render).
- **A check script must refuse an output path that is not what it writes.** `controle_rmv2.py -- <out.json> <files>` called without the json took the first model for its output and overwrote four delivered files (14 December). It now stops unless the first argument ends with `.json`.
- **A comment added at the end of a line of code hides whatever followed a `;` on that line.** (`COLL = ...; KEY = ...` in `kit2_cfg.py`, 14 December: every script failed on `KEY`.) Put the comment after the last statement.
- **Blender cuts a collection name at 63 characters**: derive it once (`COLL` in `kit2_cfg.py`, cut there) and never rebuild it from the key in a shell script.
- **A set of new bmesh vertices is a set of the vertices, never of their indices.** Vertices made after the last `index_update` all have the index -1: a `seen` set of indices lets one vertex through and skips the rest (m7, 14 Dec: every decor of the tapered court face moved by one vertex only, the cornice came out twisted and three archivolts floated). Run `floating_groups.py` on the unsoiled blend right after the build, before the long chain.
- **Court face oblique in plan (`ci_taper` in `kit2_cfg`, walls built by `cit_mur.py`).** Every vertex of the court face (Y < -8.5 in the wall frame: face, kerb, cornice, arch mouths, imposts, archivolts) moves towards the wall by a shift linear in X, after the booleans and before `finish`, decor included; `tech_cit_mur.py` moves the same coordinates (collision, lines, platforms, EF lines with z > 8.5). Used for m7, whose court face now runs from m6c's face to p2's.
- **Never park a dummy boolean operand far away.** A collection given to a boolean modifier must hold one object; a 1 m cube put at 600 m "out of the way" is united with the body and stays in the model (bastion piece02 was delivered with it up to lot v38: 22 triangles instead of 12). Put a 10 cm cube inside the body. `stray_scan.py` lists every object with a vertex further than 100 m from the origin or below the foundations.

## Junctions between buildings (author, 13 Dec 2026: "fait attention aux raccords des differents models")

- **The hard outline of a neighbour is not its face.** It is the foot of its battered base or a buffer, up to 2 m outside the walls. Read the real faces in horizontal sections of the neighbour's MODEL at 1 m (base), 8 m (wall) and 15.6 m (parapet). Two faults came from trusting outlines: a strip of 1.2 x 2.0 m of m12 "given" to p1 (a hole down to the ground), and the north face of massif started 1.6 m beyond the body of t6.
- A free face of a CUSTOM block does not stop on the face of the neighbour: it runs 1.0 m INTO its body, with parapet, base, string course and cornice. No square end of a base in view. **A kit module that joins end to end is the other case** `[working rule]` (to confirm with the author): its geometry (batter, crown, cornice), its hard outline and its end platform all stop on the joint line.
- Everything a unit walks on is at one level across a junction: no kerb between two walkways or between a walkway and a terrace (m1 lost its court kerb against m12).
- Court faces of buildings that follow each other are in one plane when a stair or another building runs along them (m6c was moved onto the line of the bastion so that stair e1 is straight).
- After any change of a building, run the junction audit on the whole assembly: `audit_jonctions.py` (height map at 0.15 m and sections per building), `audit_jonctions_analyse.py` (steps between two owners at walkway level, slots narrower than 1.2 m between two buildings), `audit_jonctions_plans.py` (plans per zone). Every inside corner shows as a false slot (m10b / t1 was announced as a slot of 2 m and was not one): read each reported line on the height map, cell by cell, before believing it or announcing it. Cameras placed automatically around a junction end up inside towers: place each view by hand on the open side.

## Thresholds (measured with the scripts)

| Check | Threshold |
|---|---|
| Vertices per position (stone) | at most 1.2 |
| Edges shared by 3 or more faces | 0 |
| Faces seen from behind from outside | 0 (a few ray hits tolerated on string-course ends) |
| Coplanar overlapping faces | 0 |
| Non-manifold edges after booleans | 0 |

By eye in Blender: select-linked (L) on an arch selects the whole arch; L on the body selects tower, wings, talus and crown together.

## Cleaning an old model

`clean_geo.py` welds, removes never-visible faces and glued backs, cuts T-junctions. It does not repair a badly built model (a wall in four quarters, an arch as a triangle fan). Rebuild those.

## Open points

- Large flat faces are n-gons linked to openings by diagonal edges, not a hand-made quad grid.
- Too many seams: each bracket, merlon and stone top is its own island.
