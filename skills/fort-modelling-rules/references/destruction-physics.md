# Wall falls: rigid-body simulation

Rule given by the mod author on 7 December 2026, first on one citadel wall ("it falls straight down, simulate a real collapse with real physics"), then for everything: **every destruction animation follows physics.** The blocks of any fall (intact to damaged, damaged to destroyed, joint ends, bridging columns) are rigid bodies simulated in Blender (Bullet) and written frame by frame into the bones of the `.anim` file. No hand-written trajectory for a block of stone.

Nothing here was tested in game when written; since 21 Dec 2026 the m6b breach has played in game without a crash (its ramp was not climbed, see `fort-tech-file/references/tech-elements.md`). Measured on the citadel walls `m6b` (22 m, 15 m high, solid block 9.3 m thick), `m4` and `m10b` (arcades).

## Added on 14 Dec

- **The simulation does not give the same fall twice.** Three runs of the first fall of m7 on the same input: no thrown block, then one released at frame 33, then one released at frame 21. Never promise an unchanged fall after a rebuild: film it and have it validated again.
- **Fourth safety test (`phys_chute.py`, `deplacement_max`, 2.2 m).** A block is given the plain fall when a corner of its box moves more than 2.2 m in one frame, even if its centre passes the speed, jump and spin tests (m7: a 5.4 m walkway slab moved 2.75 m in one frame at release; the frame control `anim_controle.py` counts a jump above 2.5 m).
- **Decor left alone after a cut (`destr2.nettoie`): 0.08 m, not 0.3 m.** A stone island under 2 m whose nearest vertex is more than 0.08 m from the body is removed (m7: a 0.86 x 1.05 m piece of cornice hung 0.10 m from the remains in the left column).
- **`colonnes2.py` runs the falls again**, it is not a pure cut: re-running it changes the animations of piece01.
- **A UV repair on the dirty blend of a destructible wall** (`patch_uv_faces_de_bout.py`, m10b): the geometry gains two edges, so the export and the falls have to be run again, and the dirt UVs of a later bake no longer match (m10b keeps its dirt without neighbours for that reason).

## What stays true from the scripted falls

- The blocks of the first fall are copied into the damaged static model in their last-frame pose: no jump at the change of state.
- At the end of the second fall only what exists in the destroyed state is still in view.
- Every clip is measured frame by frame before delivery (below).
- Cost is compared with vanilla (`eastern_fort_straight`: first fall 3 764 triangles; second fall 9 376 triangles and 98 animated meshes).

The trajectory rules of the scripted generator (start times copied from vanilla, toppling, one rebound, rest at -0.4 m, "a piece left on the walkway does not turn") no longer apply to simulated blocks.

## Settings that work (`scripts/kit2/phys_chute.py`, defaults `PHYS_DEFAUT` in `destr2.py`, per-wall override with the `physique` key of `kit2_cfg.py`)

- One block = one ACTIVE body, the convex hull of its vertices **shrunk to 80 %**. Neighbours that start inside each other throw each other away.
- **A hull that still bites is shrunk further**: a block that is not convex (piece of an arch, L-shaped piece) has a hull that overlaps its neighbours or what stays standing. Before the simulation each hull is tested against the fixed meshes and the hulls already made, and shrunk by 0.8 up to three times until it touches nothing.
- **A falling block is a closed stone, cut from a closed volume** (`solide_de` in `kit_destruction.py`, see below).
- Each block is **held (kinematic) until its release frame**: top and front first, some disorder, frames 2 to 55; a small outward push at release (0.6 to 1.8 m/s).
- PASSIVE bodies: the ground, what stays standing, the neighbours (boxes), the final heap.
- **Blocks under the final surface of the heap do not fall**: they are the heap. They are merged into at most 6 groups (one bone each), the faces they share are removed, and they are swallowed while the heap arrives. On `m6b`: 115 buried blocks became 6 groups; the clip went from 291 animated meshes to 73.
- The body of a block that straddles the heap surface is only the part above it.
- Second fall: a block at rest then sinks into the heap, one after the other (frames 120 to 165), **deep enough for its top to go under the ground** (not just "its size + 1 m": two 8 m blocks of `m10b` stayed 1.8 m above the heap on the last frame).
- **Safety**: a block thrown faster than 30 m/s, upwards by more than 1 m, or spun by more than 50 degrees in one frame gets a plain fall instead (pushed outward, slow roll, down to the ground or the heap).
- **Irregular blocks**: the grid of boxes keeps its cells but its **corners are moved at random** (30 % of a cell). Neighbouring cells share corners, so they still fill the wall without gap or overlap, and every face is slanted. Sizes on `m6b`: 2.7 m (first fall), 3.0 m (second fall).

## Closed blocks: the break faces come from a closed volume

The stone of a rebuilt wall is not the skin of one volume: it is open under the ground and under the walkway, and its reliefs (band around an arch, impost, string course) are shells laid on the wall face or pushed into it (edges shared by three faces, overlapping coplanar faces). Cut by a cell, such a skin gives the right pieces of wall face, but the faces of the cut itself are kept or dropped at random, and it gets worse at the second cut. Measured on the citadel wall `m10b` (arcades): 51 edges with three faces before the first cut, 441 after; cells of 12 faces for 141 m2 in the second fall (open plates and spikes); 20 to 26 blocks out of 76 thrown by the simulation.

- Build once a **closed volume of the stone**: stone + walkway planes + a bottom, voxel remesh at 10 cm with adaptivity 0.5 (28 579 faces on `m10b` against 672 440 without adaptivity, same volume to 9 m3 in 16 494), flat areas merged. Cut it with the same cutters as the wall: volume of the first debris, of what stays, of the second debris. **Weld the result of each boolean** (0.01 mm): cut again unwelded, the exact boolean returned an empty mesh.
- Block of a cell = pieces of wall face from the stone skin cut by the cell (faces made by that cut dropped) + break faces from the closed volume cut by the same cell (its own skin dropped). One block per piece of volume in one piece; pieces under 0.5 m are left out. Break faces are merged again by plane (4 degrees) to remove the points left by the voxel faces.
- Things tried and dropped: keeping a copy of the standing wall with its break faces for the second cut (the skin was still not one volume); removing "fins" (faces with a free edge and a three-face edge: it also removed real faces of the debris); cutting the reliefs apart from the body (welding them back for the second cut produced dozens of tiny faces taken for reliefs).
- Bmesh `dissolve_limit` or the Decimate modifier on 670 000 voxel faces takes minutes; the adaptivity of the remesh does the same job in under a second.

## Mistakes already made (do not repeat)

- Ground as a single 600 m quad: blocks went through it (743 m of travel). The ground is a thick box.
- Scripted groups (heap that slides, foot that sinks) used as MOVING obstacles: they squeezed free blocks against what stays (120 m/s). Scripted groups are fixed obstacles: the heap at its final place from the first frame, the others where they start.
- A body that starts inside the mesh of the heap: thrown out at 180 m/s. Hence the clipping above.
- A column's own remains (talus, lying slabs) used as obstacles: the blocks start inside them; 10 to 12 blocks out of 19 were thrown. They are not obstacles.
- Voronoi cells (nearest seed) as cutters: the exact boolean often returned nothing (139 m2 of stone kept out of about 950). Use the grid with moved corners (952 m2 kept).
- `import_anim` attaches the SELECTED meshes: deselect everything, select the model's meshes, then import; with several animated models in one scene, park each imported model outside the scene while the next is imported. Otherwise the render shows a still clip.
- Relief noise in [-1, 1] treated as [0, 1]: the heap lay 0.55 m under its nominal slope. Measure the mesh against the platform after every change of the heap.

## A high heap does not rise from the ground

A rubble heap that must reach a platform behind the wall (scree ramp, see `fort-tech-file`) is far too high to rise from the ground like the 3.4 m vanilla mound: a 15 m heap coming up in 3.7 s was refused ("the scree comes out of the ground").

- Build the hidden copy of the heap **pushed back horizontally into the masonry** of the wall and of the block behind (8 m on `m6b`), and slide it out during the fall (frames 8 to 90). Validated by the author ("much better").
- For the simulation the heap is at its final place from the first frame: it is the slope the blocks roll down, even before it is seen.
- Shape of a scree: it spreads (wider than the breach), no gap at its sides, it runs into the stumps of the bridging columns, steep (47 degrees on `m6b`; vanilla's steepest platform is 47.3 degrees over 10 m).
- **UV of a scree run ALONG the slope** (u along the wall, v = length down the slope), at the mandatory rubble scale. "Projection by the face" switches between top view and front view from one facet to the next near 45 degrees: stretched stones and seams everywhere.
- Not decided for the kit walls (3.4 m mound that rises 3.5 m as in vanilla): judge on the first sheet of a simulated kit wall.

## Checks before delivery

- `scripts/kit2/anim_frames.py` (full report and contact sheet, compare with the vanilla clip) and `scripts/kit2/anim_controle.py` (quick: largest move and largest rotation in one frame, jumps, and on the last frame the distance of every mesh still in view to the next state; a mesh under the surface of the next state is not counted as in view).
- Target: 0 jump (more than 2.5 m or 60 degrees in one frame); first fall, every mesh on the next state.
- For the second fall of a wall, the next state is the destroyed model of the wall **plus the two bridging columns** (intact column model, `file:half_length:0` for the right one, `file:half_length:180` for the left one): the fall keeps the stumps as fixed meshes, and they are not in the wall's destroyed model. Without the columns the check reports them 12 to 20 m away from the next state.
- Render a film or a contact sheet **with the neighbours in the scene and with the textures**, and look at it. A clip was once delivered as stills because the animation was not attached.
- Count meshes, bones and triangles against vanilla.

## A fall must START from the state before it (author, 9 December 2026, wall m7)

Reported on the film of m7: at the first frame of the total destruction a rubble-textured surface covered the whole wall face - the second fall did not start from the end of the first one. The frame-by-frame control had passed: it compares the LAST frame with the next state, and positions only.

- **Run `scripts/kit2/anim_depart.py` on every fall of every wall** (`-- <static state before> <fall model> <half length>`; `25` works for any wall). It shoots rays from outside and from the city side every 0.5 m at the static state and at frame 0 of the fall, and counts the rays whose depth changes by more than 0.25 m or whose texture family changes. m7 with the defect: 1173 rays out of 1815; corrected: 1. Good walls: 0 to 24.
- **The delivered wall files come from the columns run (`colonnes2.py`), not from `destr2.py`.** Measure the delivered folder, never the folder of the first run: on m7 the first run was right and the second one was wrong.
- **Cause found:** after the first cut the closed volume carried 3 loose open quads about 1 m outside the wall (4 islands, 12 open edges, same volume). The wider cutter of the columns run crossed them and the exact boolean returned 17 082 m3 out of a wall of 7 852 m3. `_sans_feuilles` now removes open or empty islands from a closed volume before and after each cut.
- **Every cut of the closed volume is checked:** volume kept + volume removed must give back the volume cut (`_coupe_volume`, error under 0.1 %); otherwise the cut is tried again, then with the fast solver, then refused. Do not accept the fast solver without looking: at 0.4 % it left two holes near the ends.
- Not explained yet: m6b second fall differs on its city side (1270 rays), the side against the bastion.

## Timber follows the same physics (author, 7 and 8 December 2026)

"All destructible walls of the kit must be redone: they do not follow the simulation and pieces have invisible faces"; "I also mean the wooden roof that collapses"; "the wooden roof can be broken into planks, about ten, but the half-destroyed wall must not be cluttered".

- Timber groups (roof, hoarding, wooden stairs) are rigid bodies in the same simulation as the stone blocks; no hand-written trajectory.
- Roof and hoarding are cut every 2 m; each strip is a body of its own (ten strips on a 20 m wall: six in the first fall, four in the second).
- Timber is pushed harder (2.2 to 3.6 m/s) to the nearer side of the wall. A piece that still ends on the standing wall (lowest point more than 4.5 m above the ground) sinks into the masonry during the last 36 frames and is kept out of the damaged state. Measured: 7 to 8 pieces out of 17 on the roofed walls end that way, and 4 to 6 meshes are still in view on the last frame (a pop): the push is not enough, to be improved.
- **Open meshes of a simulated group are doubled** (faces turned over, 2 mm behind): a roof covering seen from above only turns over when it falls and would be invisible in game.
- **Check the closed volume after each cut**: on `straight_arches` the exact boolean of the second cut returned an empty volume and the wall vanished at the first frame of the second fall. An empty result is redone with the fast solver.

## Decisions of 8 December 2026 (author)

- Timber that ends on the standing wall and sinks at the end of the fall: accepted as it is.
- Blocks of the second fall stay at 3 m; the mound of the kit keeps rising from the ground (3.5 m).
- **Column next to a scree**: "no geometry bug may be seen and the slope that arrives must appear more naturally". The state 2 of the column of a wall with a scree is the same slope as the scree, at full height up to the neighbouring wall (no sideways fall), UV along the slope; in the fall of the column that piece slides out of the masonry like the scree of the wall. The left column is turned by half a turn: its slide vector is mirrored.
- Gate leaves broken by a ram: simulated (see towers-and-gates). Not implemented yet.

## Open points

- Whether the game can reach the state 2 of a column when both neighbours are indestructible is not verified.

## Rules learnt from 16 to 18 December 2026

### 1. The last frame of a fall IS the next state

Every mesh still in view on the last frame must exist in the next state, at the same place within 0.10 m. Gate: `anim_controle.py -- <fall> <next state>`.

- **Timber that jumped:** on the roofed and hoarded walls, 2 to 6 timber pieces of the first fall existed neither in the damaged state nor in the second fall, so they vanished at the end.
- **Fix:** add them to `piece01_destruct02`, at every LOD, at their last-frame pose (`bois_fin_de_chute.py`, position read by `helpers/anim_fin.py`).
- The animated format has no dirt UVs, so they get (0, 0), the white texel of the mask.
- **Planks of a fall:** unweld them, give them flat face normals and tangents taken from the UVs, and turn over any face whose winding contradicts its normals (`aplatit_bois.py`). One 9.2 m² board was seen from behind.
- **Still open:** those pieces are not in the second fall, so they disappear when it starts.

### 2. Never drag the fallen blocks with a foundation pass

Deepening the foundations to -18 m (`fondations_rmv2.py`, `CREUSE=-18`) pulled down every mesh of `piece01_destruct02` that touched the ground, the fallen blocks and the rubble included. Their sides were stretched over 18 m and showed above the ground (up to 13.5 m² per wall), and the damaged state no longer matched the end of the fall.

- **Rule:** never run the foundation pass on `destruct02` or `destruct03` without excluding the blocks; only the body of the wall goes down.
- **Repair tool:** `remonte_blocs_casses.py` puts back every mesh that was not already below -1.9 m.

### 3. Measure how far the blocks travel

The `destr2` log prints `travel m min/median/max`.

- **First fall of a kit or citadel wall:** median 12 to 15 m.
- **A median of about 2 m means the blocks are stuck on the floor of the breach.** That is what the author sees as "held as if by an elastic".
- Cure on a fully battered wall: see `terreplein-walls.md`. Raise the push, lower the block friction, and keep the ground friction (`friction_sol`).

### 4. Sloping ground outside

`physique.coques` takes passive convex hulls given by their points in game coordinates, for example a slope down to -6 m. Use it when the wall stands above lower ground, so that blocks land lower outside, as the author asked.

The damaged heap and its platforms must follow the same slope (`destr2.PENTE`).

### 5. The heap behind a wall that has earth behind it

When the wall has earth behind it (a ground-level wall), the destroyed state keeps the bank behind the scree:
- continuous with the top of the scree, so no step at `z_block`;
- only over the wall's own length.

### 6. Look at the fall as a film

Before delivery, render each fall between two intact neighbours:

`VOISINS=1 anim_video.py -- <lot> <key> <column key> <out> <camera dir>`

The film shows intact, first fall, damaged, second fall, then destroyed with its columns. The frame-by-frame numbers did not show the "elastic" stuck blocks; the film did.
