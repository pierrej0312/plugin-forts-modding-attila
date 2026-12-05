# Walls

## Modules

- Same parapet, crenel and joint-end dimensions on all modules so merlons line up across joints (Jerusalem kit: crenels of 1 m every 4 m, centred on x = 2 + 4k; modules of 20 m).
- Walls and gates are placed by hand and must connect exactly: no break of the walkway from one module to the next. The visible floor must match the playable floor.
- Walls of the city enclosure and of the citadel have different geometry.

## Stairs on the city side

- **4.0 m of free width per flight, never less.** Survey of all sloped platforms in 786 vanilla tech files: the narrowest real stair is 4.0 m. Our first flights were 3.0 m.
- No vanilla fort wall has an outside stair from ground to walkway: vanilla goes up through teleport doors and towers. Our stair walls have no vanilla precedent.
- The top of each step lies on the slope of the tech platform within half a riser.
- The walkway lip stops in front of the upper landing, otherwise a 20 cm step blocks the arrival.

## Teleport walls (doors up to the walkway)

Vanilla reference `eastern_fort_straight_with_doors_a`: six type-30 pipes in two groups of three; two ground doors on the city side; two stone stair wells of about 3.2 x 3 m on the walkway; pipe exits at the edge of the well on the side where one enters the flight; platforms go around the wells.

Our rules: no wooden trapdoor (judged unrealistic), stone wells cut in the wall body; flights parallel to the rampart edge, back to back; three pipes per well; little black (steps continue under the walkway slab).

Door walls v3 (`stairs_door`, `stairs_door_toit`), first asset built through this plugin's gates:

- Stair and landing 4.0 m wide; **two doors with three pipes each** on the landing (one door carried all six before); behind each door a landing and a flight rising into the wall, top lost in the dark, never a dead-end corridor.
- **Doors and wells on the same axis.** Wells 2.2 m off the door axis read as a mistake.
- **Place the wells so that 4.0 m of walkway remains in the damaged state too**, not only when intact.
- The city-side kerb of a well merges into the walkway lip; a 20 cm slot between them looks like an accident.
- Pipe exits copied from vanilla: two at the entry end of each well, one over the long side towards the front strip; first point 0.46 m inside the hole, second 0.04 m outside.
- EF lines are cut 0.75 m back from the hole, including a line that only runs along it; every line's parent platform is recomputed. An exit never lands within 0.7 m of a line.
- In the damaged state keep well kerbs and the lip whole: cutting them a few centimetres under their top leaves stumps and zero-area triangles. No walkway rubble over a well.

## Destruction (walls only)

- Vanilla cutting: `piece01` is the whole wall with three states and two animations; the two joint ends are children of `piece01`, each with its own intact state, animation and broken state.
- **A destroyed wall stays passable**: the rubble mound carries a walkable floor that goes up then down towards the inside.
- **Damaged state: nothing floats.** The breach is a bowl, deep in the centre and rising towards both ends up to their base. Mandatory check: void under each joint end = 0 m, rendered with ends intact and ends broken.
- Break surface: irregular facets (no steps, no regular blocks), concave breach floor; joint ends cut with the same surface as the main piece.
- Destroyed state: the main piece is only a rubble mound; the tech file calls two separate **bridging column** buildings at the ends. Each wall family has its own columns with our atlases. Column state 1 = what remains of the damaged wall under the destroyed break surface, so nothing "grows back".
- Break and rubble textures at their mandatory scale (one break image covers 20.48 x 10.24 m, one rubble image 20.48 x 20.48 m). A sheet of a damaged or destroyed state always shows these textures, never a flat colour.
- After changing a breach, the collision and lines of the damaged state in the tech file must be recomputed before any game test.

### Collapse clips must land on the next state (measured 4 December)

- Measured on `eastern_fort_straight`, intact to damaged: all 31 falling pieces end exactly on the geometry of the damaged static model (every vertex at 0.00 m). The vanilla damaged model contains the fallen pieces in their final pose. Do the same: add the pieces of the first collapse, in their last-frame pose, to the damaged static model, and let them sink with the base in the second collapse.
- Set each piece's rest height so that its lowest point sits at -0.4 m (the most common vanilla value). No piece ends half buried.
- Island cleanup after a boolean cut applies only to what stays standing. Applied to debris it deletes detached blocks, which then vanish at the first frame.
- Check every clip with `scripts/kit2/anim_frames.py` against the vanilla clip (role `animator-3d`).
- **Wood is never cut by the damage boolean.** A timber stays whole or leaves whole, depending on whether its centre is inside the cut volume. An exact boolean on the timber stair of `stairs_wood` (1 153 faces) produced 20 787 wood triangles in the damaged state for 2 306 intact.
- **Stair landings are walkable places too: at least 4.0 m.** The two landings of the city-side stairs were 3.2 m and 3.3 m while the flights were 4.0 m; found only by measuring every platform polygon of the tech file, not by looking at the flights.
- **The foot rubble heap rises from the ground during the first collapse** (frames 20 to 115) and reaches its place in the damaged model; it never pops in at the state change (author's decision, 5 December).
- One-frame jumps in a collapse had two causes: a topple shorter than one frame, and a block already lower than its rest height snapping up to it at impact. Check `pop_frames` in the frame report.

### One final folder per wall, and rules from the 5 December review

- Review and deliver from the assembled lot only (`scripts/kit2/assemble_murs.py`): main piece from the bridging-column run (damaged, destroyed = mound only, both collapses), broken ends, intact models, tech file with its two column references. A review made on an intermediate folder judged a destroyed model that is never shipped.
- Island cleanup: every island of 2 m or more is a body. Keeping only the largest deleted the second wall stump (one bridging column out of two had no foot).
- The main piece, the wall ends and the bridging columns are cut with the same settings (one shared setup function).
- After a boolean cut, face orientation is taken back from the source object.
- A falling block is closed and in one piece: the walkway floor and stair treads are cut by the stone's grid and follow their block as its lid, bottom caps become break faces, two separate lumps in one cell become two blocks.
- Block sizes vary at equal count (widths 0.45 to 1.55 times the mean).
- Second collapse: every resting block sinks out of sight after it rests, staggered; whatever the destroyed model does not contain must be out of view on the last frame. `anim_frames.py` reports `pieces_in_view_not_on_next_state_0.5m` and `turn_over_60deg_frames`.

