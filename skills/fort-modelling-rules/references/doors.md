# Door leaves

Leaves atlas: 2048 x 1024 at 113.8 px per metre. Script: `gh2_porte.py`; `vantaux_ref.py` extracts the validated leaves once so every gate reuses them.

- All gates of the kit share the same passage (9 x 8.5 m) and the same leaves.
- **V1 = the whole door seen from outside**, laid once over both leaves (1024 x 968 px for 9.0 x 8.5 m, joint at x = 512); **V2 = the whole door seen from the city**; V3 = edges. The leaves have a straight top: no arch is painted. `[measured]` Never keep vanilla UVs: each leaf showed the whole texture.
- Two leaves of 4.5 x 8.5 m, 0.5 m thick, simple boxes.
- **Diagonal braces are real tilted planks**, UV rotated with the plank.
- **Closing bar modelled**, the most protruding piece on the city side, held by four cramps, in its own vertex group.
- Vertex groups prepared: left leaf, right leaf, bar.

## Leaves broken by a ram: copy the vanilla animation (current method)

Author, 9 Dec 2026 06:55, after four simulated trials: "Regarde plutot l'animation du vanilla et reproduit l'animation a notre porte". Measure vanilla FIRST for any gate animation; the simulated trials below are kept as a record only.

Vanilla file names of the leaves piece (eastern_fort_gateway_e, piece02) - these are the names the game expects:
`_piece02_destruct01_gate_closed`, `_gate_open`, `_gate_opening_anim`, `_gate_closing_anim`, `_gate_closed_destruct_anim` (+ .anim), `_gate_open_destruct_anim` (+ .anim), `_piece02_destruct02_gate_closed`, `_destruct02_gate_open`.

Measured on `gate_closed_destruct_anim`: 167 frames at 20 fps, 19 bones, 29 meshes, 856 triangles.
- Each leaf is ONE rigid body on its hinge, with the hole already modelled (a tall splintered tear along the meeting edge, widest near 3 m). 28 degrees at frame 3, 84 at frame 6, then it swings back SHUT (frames 27 and 40), then opens slowly to 87 degrees by frame 114.
- 23 pieces of wood on 17 trajectories (blocks 0.4-1.2 m, plates 3 cm thick), from x -0.7..1.1 m and 2.0..4.4 m high, thrown towards the city at 10-19 m/s (a few at 2-7). They do NOT collide with the ground: they pass under it between frames 13 and 29 and keep falling. No debris stays in view. No bar.
- Broken state `destruct02_gate_closed`: 3 meshes, 616 triangles, leaves open.

Tools: `vanilla_anim_analyse.py` (measures and films any animated model), `vanilla_gate_dump.py` (dumps leaf angle curves and per-piece delta matrices to json), `vantaux_vanilla.py` (cuts the tear in our leaves, gives each piece the trajectory of the nearest vanilla piece re-centred on it, each leaf the vanilla angle curve; bar halves follow their leaf, the middle of the bar flies with the wood). Not tested in game; only the closed-gate destruction is done.

### The other piece02 files (validated method extended, 9 Dec 2026 11:43: "c'est parfait ! on peut passer a la suite")

Measured on vanilla: `gate_closed` / `gate_open` 1 mesh, 132 triangles, one LOD, open = 94 degrees; `gate_opening_anim` / `gate_closing_anim` 115 frames, 2 bones; `gate_open_destruct_anim` 7 frames, 2 bones (the open leaves swing 8-9 degrees towards shut, peak at frame 3, and come back); `destruct02_gate_open` 164 triangles (open leaves with a small notch). The .meta files hold SOUND_BUILDING events and EFFECT points.

`vantaux_etats.py` writes all of them with our leaves (curves in `vanilla_gate_open_close.json`, dumped by `vanilla_gate_open_close_dump.py`). Set `KD.DUR = (frames - 1) / FPS` before each animated export so the length equals vanilla (167, 115, 115, 7). Choices confirmed by the author on 14 Dec 2026: open angle 88 degrees instead of 94 (vanilla curves scaled; at 94 the tip of our thicker leaf would be 0.31 m inside the passage wall `[measured]`); the bar is whole when shut and cut in the middle, each half riding its leaf, as soon as the gate opens; a notch of 0.3 m x 1 m at about 3 m high on each leaf in the broken open state (the vanilla notch was not read). `[author's decision]` The `.meta` files and the tech were fitted the same day (`meta_vantaux.py`, `tech_vantaux.py`).

## Leaves broken by a ram (physics)

**Second trial, 8 Dec 2026 evening - the first one (leaves thrown open and a block of planks bursting on its own, below) was refused by the author as unrealistic: "imagine et simule la porte qui se fait enfoncer par un belier". Test on ONE gate first; apply to the others only once the author has validated the animation.** Script: `vantaux_belier.py`.

- No hand-given velocity at all. A kinematic ram (log 0.9 m across, head 1.3 m above ground, 6 m/s, 1 m of penetration, then pulled back) hits the meeting edge. It is not exported.
- Planks are tied to their neighbours and to their leaf with breakable FIXED constraints, weak near the meeting edge (150) and strong towards the hinge (4000); bar halves tied together (300) and to their leaf (1500).
- Measured trade-off: a ram narrower than the two weak columns (0.6 m) punches a hole and the leaves stay shut; the ram must bear on the strong columns to open the leaves (0.9 m: leaves at 80 degrees, 3 planks torn off).
- Blender's angular damping had no measurable effect on the hinged leaf (it swung shut after the rebound): use a GENERIC_SPRING constraint with angular damping about the hinge axis as hinge friction (6000).
- Parallel runs must not export to the same folder (`NOEXP=1` writes to a per-process folder).
- Planks that never leave their leaf can be merged into it to save bones (not done yet).

**Third trial, 8 Dec 2026 22:28 - the second one was judged too tame: "on doit sentir la force du belier, la poutre qui bloque la porte qui se brise, la porte se deforme et se brise au milieu aussi".** `vantaux_belier.py` rewritten (second trial kept as `vantaux_belier_v1_essai2.py`).

- Cut the WHOLE leaf: 6 vertical boards, the boards near the middle in 3 or 4 segments, the board on the jamb in one piece carrying the hinge (16 bodies per leaf).
- Every seam is double: a FIXED constraint that breaks early (60 near the middle, 2000 near the jamb) plus a HINGE along the seam that holds 12 times longer, limited to +-50 degrees. The leaf bows on its seams before pieces come off - this is how a deformation is shown with rigid bones.
- The bar is in 6 pieces, weakest in the middle (300, then 1500, 2500), tied to the boards only at its brackets. It lies inside the thickness of the leaf: put it on its own collision layer (ground, walls and ram on both) or it explodes against the boards.
- Measured: a weak bar lets the gate swing open before anything breaks (0 piece off); the bar must resist (300) so that the gate bows, breaks, and only then flies open. Weak seams without strong seam hinges and a deep ram stroke (11 m/s, 2.5 m) leave the leaves half shut.
- No angle limit on the main hinge: the leaf stops on the passage wall. Hinge friction 6000. Not explained: with a low friction the leaves slowly swing back after touching the wall.

**Fourth trial, 9 Dec 2026 01:22 - author on the third: the bar breaks but "on veut aussi des debris de la poutre, la porte doit etre egalement plus tordue et debris, explose a l'endroit de l'impact du belier".** Third trial kept as `vantaux_belier_v2_essai3.py`.

- Three classes of pieces: 'impact' (the segments the ram hits, cut again into small shards on two layers of thickness; seam 25, seam hinge x1.5: they fly), 'pres' (around the impact; seam hinge x5: they fold then tear), 'plein' (the rest; seam hinge x12). Seams fold up to 80 degrees.
- Bar in 12 pieces: 4 long ones on the brackets, 8 short slanted splinters in the middle (4 pieces split along their length). Middle seam 100 - at 300 the bar broke on both sides of the middle and the central block was thrown 15 m.
- Collision shape of a board = its planks without the ledges of the city face (clamp the vertices beyond the bar), so the bar lies against the boards without overlap and is pushed by them when the gate bows. Bar and boards on the same collision layer.
- Check positions with the translation of the recorded matrix, not matrix @ centroid (the proxy origin is already the centroid).
- Measured on the gateway: 64 bones, 13 door pieces off (9 on the ground), 4 bar splinters on the ground, largest rotation 57 degrees in one frame. Shards cut by straight planes look like small blocks, not splinters (open point).

First trial, kept for reference:

Rule of the author (8 Dec 2026): the ram breaks the door in the middle, the leaves burst there and swing open violently; simulated, no hand-written trajectory. Script: `vantaux_physique.py` (env `KIT=<gate>`, optional `FILM="x,y,z,tx,ty,tz"` for a Cycles film).

- Each leaf is cut near the meeting edge (1.6 m wide, 0.45 to 3.3 m high) into 16 planks (4 columns x 2 rows x 2 layers of thickness); the rest of the leaf is one body on a hinge at its jamb. The bar is cut in two.
- Blender rigid bodies: set `c.type = 'HINGE'` explicitly on the constraint (the operator argument is ignored and the joint behaves as fixed). Hinge limit 86 degrees, leaf angular damping 0.985: the leaf reaches about 85 degrees in 0.4 s and settles at 70 to 76 degrees. Leaves do not collide with the ground (their hull touches it and stops them dead) nor with the planks.
- Planks and bar halves start with a velocity towards the city, larger near the middle (2.5 to 5 m/s plus up to 3 m/s). Their collision proxy is the hull shrunk to 0.72.
- Keep the kinematic lead to ONE frame before release: with two frames the planks are moved into each other and are kicked apart at release (70 degrees in one frame).
- Limits kept: no mesh turns more than 60 degrees in one frame (angular damping 0.9 for planks, 0.99 for the bar halves, bar speed 2.5 to 4 m/s), nothing below the ground, every mesh of the last frame within 0.10 m of the broken state (`anim_controle.py`).
- Cost measured on the gateway: 36 meshes / 36 bones, 676 triangles for the fall model (144 triangles and 3 bones for the previous hand-made version).
- **In game (23 Dec 2026): the leaves of the gateway break under the ram without a crash**, at 0 degrees and at 135 degrees on whole coordinates. Our leaves carry the file names of the vanilla gate and the vanilla structure in the tech. Not measured: which vanilla state and animation slot the game plays.

## Ground in front of a gate

The ram needs flat, straight ground up to the leaves. The threshold of the gate passage is at terrain level; the ground comes from the battle map, not from the building. (The floor of a small ground door of a tower is 3 cm above y = 0, so that it is not coplanar with the terrain `[measured]`; flicker not seen in game.) A bent-entrance barbican may be more historical but blocks the ram's straight line. For the Damascus gate the author refused it (5 Dec 2026, « ça va empêcher le bélier d'approcher »; the behaviour of the ram is not tested). For another gate, ask him again, with this precedent.

## Broken leaves and the closed-door slit (5 Dec 2026) (restored in 0.9.3 from 0.7.9)

- **No slit between the closed leaves** (author's decision). The shared leaves had a 4 mm gap at x = 0 (visible daylight line). The inner-edge vertices of both leaves sit at x = 0. The generator is corrected (`gh2_porte.py`, gap 0; `gh2_porte_v1_fente_4mm.py` is the old one); keep the scripted check on any gate: the smallest |x| of the leaves mesh is 0.
- **Gate bodies and towers have no destruction state; only the leaves do**, with one clip for every gate of the kit because they share passage and leaves. The script of that day, `vantaux_casses.py`, is replaced by `vantaux_vanilla.py` and `vantaux_etats.py` (vanilla curves, 9 December).
- Tests that hold for any leaf animation: the open leaf ends at larger z than at rest (a swing with the wrong sign opens it toward the attacker); |x| of the open leaf against the half width of the passage; when rendering frames, every helper copy of the final pose is hidden, or it shows in frame 0. (The pivot and the 100 degree swing of the original line concern the dropped animation.)

## A gatehouse with a drawbridge: what the game offers (question of the author, 24 Dec 2026)

Nothing here was built or tried. It is the reading of the vanilla gate files against what a drawbridge needs.

- **A deck that swings.** The leaves piece (`piece02`) is animated by bones: opening and closing clips of 115 frames with 2 bones turning 94 degrees, and two destruction clips. A deck turning about a horizontal axis is the same kind of clip. `[measured]` for the format; a horizontal axis was never seen in game `[open]`.
- **A clip that differs from vanilla is accepted for the destruction.** Our leaves turn 88 degrees and not 94, and our `gate_closed_destruct_anim` has 36 bones against 19 in vanilla; the ram broke our gate in a battle without a crash (23 Dec). `[in game]` Whether our leaves were seen opening and closing for friendly troops was not reported. `[open]`
- **Blocking the way when it is up.** The tech of `piece02` holds, in each state, one `gates` element with two collision meshes, `collision3d_gate_closed` (vanilla: a box 9 m wide, 8.5 m high, 0.5 m thick across the passage, z 1.5 to 2.0) and `collision3d_gate_ajar` (two boxes along the open leaves, z 2.0 to 6.5), and hard lines `gate_closed_hard01` (the bar across) and `gate_ajar_hard01` / `hard02` (along the open leaves). The game swaps the closed set for the ajar set. `[measured]` on `eastern_fort_gateway_e`.
- **No walkable surface is tied to open or closed.** `piece02` has no platform and no pipe in either state; platforms belong to a destruction state of a piece, not to the open or closed position of the gate. `[measured]` on that one vanilla file. So the ground under the deck has to exist all the time. Our bridges only work in game as relief (`bridges.md`), that is raised terrain: with the deck up, a causeway would show where the void should be. No way is known to make a surface walkable only while the gate is open. `[hypothesis]`
- **The ram.** It docks on the line 1 m in front of the leaves and needs flat, straight ground up to them. If the raised deck is the door, the ram crosses the place of the ditch to reach it. `[working rule]`
- **What looks feasible:** a fixed bridge in relief, and a moving deck that is the leaf of the gate: down, it lies on the fixed bridge and units pass; up, it closes the gate and the `gate_closed` bar blocks the way; broken by the ram, it falls with a destruction clip. **What is not expected:** an open, impassable ditch under the raised deck. `[hypothesis]`
- **First test, without any modelling:** in a test copy of the gateway tech, move the `gate_closed` hard line and its collision mesh a few metres forward, and watch in a battle where units stop while the gate is closed and where the ram docks. If the game follows, the bar could sit at the outer end of the bridge and cut the access to it while the deck is up. `[open]`
- Also unknown: how the siege AI treats such a gate (the author says the AI only breaks outer gates; no test of ours). `[open]`

