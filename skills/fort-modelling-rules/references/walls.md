# Walls

## Modules

- Same parapet, crenel and joint-end dimensions on all modules so merlons line up across joints (Jerusalem kit: crenels of 1 m every 4 m, centred on x = 2 + 4k; modules of 20 m).
- Walls and gates are placed by hand and must connect exactly: no break of the walkway from one module to the next. The visible floor must match the playable floor.
- Walls of the city enclosure and of the citadel have different geometry.
- **The battered base (talus) of a building runs INTO the body of its neighbour** (0.3 m), never a square end in the open. Compute its end from the poses of the two buildings, do not hard-code it: when a neighbour is moved or shortened, a base left at the old position shows a cut in the foundations (seen on a citadel tower after its wall was shortened by 2.1 m). Re-render the junction in an assembly view. **Everything that belongs to the base moves with it**: its string course, its corner chains, and the dirt mask is baked again; extending the base alone left a tower with a base that reached the wall and a string course that stopped 1.9 m short (author, 7 December).

## Stairs on the city side

- **4.0 m of free width per flight, never less.** Survey of all sloped platforms in 786 vanilla tech files: the narrowest real stair is 4.0 m. Our first flights were 3.0 m.
- No vanilla fort wall has an outside stair from ground to walkway: vanilla goes up through teleport doors and towers. The only vanilla precedent known is `eastern_display_const_wall_left` / `_right` (ground platforms from the 15 m walkway down to y -2.6, 20 to 34 degrees), whose use in a playable siege was not checked `[measured]`. **In game (23 December): a walked stair works as a path (units come down it) but units choose the towers to go up; the door walls with entries on a landing do not work.** Tech rules: `fort-tech-file/references/tech-elements.md`, 'Stairs and ramps walked on foot'.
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

- **A bridging column takes 4.2 m at the ground (0.9 m at its top): 8.4 m for the two, not each.** On a 22 m wall the breach at the ground is 13.6 m. An earlier note said 8.4 m each; it was wrong.
- **Every fall is a rigid-body simulation** (author's rule, 7 December). Read `destruction-physics.md` before generating or changing any collapse.

### Collapse clips must land on the next state (measured 4 December)

- Measured on `eastern_fort_straight`, intact to damaged: all 31 falling pieces end exactly on the geometry of the damaged static model (every vertex at 0.00 m). The vanilla damaged model contains the fallen pieces in their final pose. Do the same: add the pieces of the first collapse, in their last-frame pose, to the damaged static model, and let them sink with the base in the second collapse.
- Scripted falls only (superseded by the simulation): set each piece's rest height so that its lowest point sits at -0.4 m (the most common vanilla value). With simulated blocks the ground of the simulation is at -0.25 m.
- Island cleanup after a boolean cut applies only to what stays standing. Applied to debris it deletes detached blocks, which then vanish at the first frame.
- Check every clip with `scripts/kit2/anim_frames.py` against the vanilla clip (role `animator-3d`), and with `scripts/kit2/anim_controle.py` for jumps and rotation per frame.
- **Wood is never cut by the damage boolean.** A timber stays whole or leaves whole, depending on whether its centre is inside the cut volume. An exact boolean on the timber stair of `stairs_wood` (1 153 faces) produced 20 787 wood triangles in the damaged state for 2 306 intact.
- **Stair landings are walkable places too: at least 4.0 m.** The two landings of the city-side stairs were 3.2 m and 3.3 m while the flights were 4.0 m; found only by measuring every platform polygon of the tech file, not by looking at the flights.

### One final folder per wall, and rules from the 5 December review (restored in 0.9.3 from 0.7.9)

- The main piece, the wall ends and the bridging columns are cut with the same settings (one shared setup function).

## Angled and corner walls, stepped bastion (14 December 2026, intact state only)

- **The seven vanilla angled / corner walls exist in the kit, solid on the city side** (author: "do the 7, solid walls on the city side"): `kit_biais.py`, keys `jerusalem_fort_angled_joiner`, `external_angled_to_grid_joiner`, `external_grid_to_angled_joiner`, `internal_angled_to_grid_joiner`, `internal_grid_to_angled_joiner`, `external_corner`, `internal_corner` (`KIT=biais_<name>`).
- "Inclined" in vanilla means turned 45 degrees IN PLAN, never sloped. Plan = the `ground_ad` line of the vanilla tech of the same building (axis of the wall, 5 m behind the face line), directions snapped to 45 degrees, corner at the intersection of the two end lines. Checked: both ends land on the vanilla bridging-column positions within 0.01 m; the pan on the grid is 20.0 m on its face line.
- Section of the kit straight wall. Crenels in phase with the kit at each end: **a crenel astride each joint, then every 4 m** (kit centres are 2 + 4k on x -10..10, so the ends are crenel centres; "first centre 2 m from the end" was a wrong reading). No crenel within 1.5 m of a corner; the two corner merlons get the same top.
- No buttresses (vanilla outer corners have some, 1.5 to 1.9 m): the kit walls have none.
- **Stepped bastion** (`kit_marche.py`, `KIT=marche_up` / `marche_down`, keys `jerusalem_fort_straight_stepped_up_10m_square_bastion_a` and `..._down_...`): vanilla footprint and levels (walkways 15 and 25 m, bastion 17 m wide 7 m in front of the face line, stair 12.0 m long for 10 m, 4.0 m clear). 40 risers of 0.25 m, each tread through the vanilla slope.
- **The wall stone zone of the atlas stops at 15.2 m.** Anything that rises higher (bastion, stair flanks, high city face, the seat cut of a high end piece) takes the tower stone (`bossage`, bands of 10.08 m), with a cornice at 15 m marking the change. A `courtine` or `dessus` face above 15.2 m comes out with no texture height (3 faces on the first build, hidden until the end piece falls).
- `'down'` is the mirror of `'up'`: mirror the boolean result and flip its normals BEFORE `finish`, and mirror the decor boxes in the callback; corner chains take mirrored corners and signs.
- **The two 90 degree corners: finished with three states, as vanilla, and installed** (24 Dec, `coin_etats.py`, `tech_coin.py`; redone on 25 Dec with `b45/`, see next line). Broken states composed from the compiled straight wall, cut on the diagonal. Not tested in game.
- **The five 45 degree pieces: finished with three states and installed (25 Dec)**, with a general composer (`scripts/kit2/b45/`: `biais_cfg.py`, `biais_lib.py`, `biais_etats.py`, `tech_biais.py`, `assemble45.sh <name>`). A piece is two arms of the compiled straight and a cut plane through the bend; `angled_joiner` is the two ends of the straight on a seam. Rules that came out of it, valid for any wall composed from another:
  - a falling block that crosses the cut is clipped at its start pose and closed, never kept or dropped whole by its centre;
  - the fallen blocks of the damaged state are the blocks of the fall at its last frame;
  - the rubble of the two arms is brought to the same height on the cut;
  - **nothing stands at a bend at the destroyed state**: columns are called at the free ends only, as vanilla; what stood at the bend sinks during the second fall;
  - **the second fall stays under 100 bones** (the largest vanilla count read, on the internal corner): merge the groups that only sink, attach the smallest blocks to a neighbour;
  - **the docking lines of a two-pan piece are those of the vanilla row**: one segment of 0.25 m near the middle of each pan, not a line along the pan;
  - run every check on the kit straight first: its figure is the reference.
  Method, vanilla readings and figures: `fort-asset/references/findings-december-2026.md`, section 20. Not tested in game.
- **Stepped bastions, 24 Dec 2026: finished with two states, as vanilla** (`refait_marche.sh`, `marche_destr.py`, `tech_marche.py`, `assemble_marche.sh`). The wall chain runs with `levels = 2` and a height function of its own. Three things learnt on the way: a bite with a flat floor keeps the fallen blocks perched on its lip (give it a chute, 58 degrees here); the cut surface is a 0.7 m grid moved by 0.28 m, so a zone border placed next to a parapet cuts that parapet (the end-piece zones are used in the run of the end pieces only) and the bite is pulled inside the platform notch (0.6 m was enough, measured); an indestructible category does not mean one state (vanilla: `unbreachable_fort_wall` with an intact and a damaged state). Figures in `fort-asset/references/findings-december-2026.md`, section 18.

## Rules learnt from 15 to 18 December 2026

- **Foundations go down to -18 m** on every building of the kit and of the citadel, at every LOD (author, citadel 29 Nov, kit 18 Dec), about the height of the wall, because he digs ditches in front. Under the ground the base leans less than the visible batter (29 Nov: 1.5 m over 18 m, against 0.7 m over 2.5 m above ground). **Only the body of a wall goes down; fallen blocks and rubble stay where they are** (see `destruction-physics.md`).
- **Battered bases are | / |:** straight plinth, battered pan, straight wall, with a string course at the top of the battered pan (author, 16 Dec). Not one continuous slope.
  - Plinths advance about 1.0 to 1.1 m. The hard outline stays in front of the plinth everywhere; siege engines stop at the hard outline. Docking lines are in the `models_building` row (see `engine-facts.md`); the 0.8.0 text said there were none.
  - A batter that is more advanced than vanilla between 4 and 9 m is not tested in game.
- **Gate modules (18 Dec).**
  - The gatehouse is the tower alone on a 20 m module. The tower keeps its 22.4 m and overlaps each neighbour by 1.2 m.
  - The Damascus gate is cut at the faces of its towers.
  - Their end pieces are the last 2 m inside the tunnel, without merlons.
- **A small fixed block fills a joint between two walls at an angle** (`cit_coin.py`, `tech_cit_coin.py`). It has one platform at 15 m, a prism collision, a hard outline and a nogo. Take its polygon from the walkway tops of the compiled neighbours, widened by 0.4 m.
- **Ground-level walls:** see `terreplein-walls.md`.
- **Angled and corner walls:** the destruction chain (`destr2`, `colonnes2`) cuts straight walls only; the seven angled and corner walls of the kit have their broken states composed from the compiled straight (`b45/`). An L wall of the citadel (`cit_L`, m10b) still keeps its corner whole.

## Elbow piece next to a gate (`gate_elbow`, 23 December 2026)

A wall never turns at a joint. Where the line of walls turns to meet a gate, build one indestructible piece that contains the elbow: kit wall section, right angle, kit ends on both sides, a walked stair on the city side (18.6 x 5 m, 60 steps, 38.9 degrees, landing joined to the walkway over 5.05 m). Category `unbreachable_fort_wall`. Reference: `coude_geo.py` (shared geometry), `cit_coude.py`, `tech_cit_coude.py`, `refait_coude.sh`.

- First version with plain volumes: refused ("on a perdu beaucoup de details"). Take the copings, slits, string course, cornices, gargoyles and the 0.2 m city kerb of `straight2.py` from the start.
- An oblique elbow (gate at 121 degrees) crashed the game; the piece is a right angle with the gate on the grid (see `fort-siege-map`).
- The outline goes round the front buttress of the neighbouring gateway when it bites the base.
- Triangulate n-gons and quads with three aligned corners before export, then check the UVs on the exported file triangle by triangle (`controle_lods_uv_rmv2.py`): a concave 18-gon gave a black triangle, a degenerate quad a texture stretched 20 times.
- When `fixlod_rmv2.py` rejects the reduced LODs of a small piece, all five LODs keep the LOD 0 geometry.
