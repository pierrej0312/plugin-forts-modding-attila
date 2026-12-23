# Destruction states and collapse animations of walls (rules learnt on the Jerusalem kit, Dec 2026)

Only walls are destructible. Towers and gate bodies keep one state; gate leaves break. In game since 21 Dec 2026: gate leaves break under the ram and the m6b breach plays, both without a crash; the rest of this file is not tested in game.

## Pipeline and deliverable
- One final folder per wall: intact, damaged, destroyed (mound only), two collapse clips, broken ends, and the two bridging columns. Reviews and checks run on this assembled lot, never on an intermediate folder.
- Scripts (plugin `scripts/`): `kit2/colonnes2.py <key>` (main piece, both clips, columns), `kit2/bouts2.py <key>` (broken ends), `kit2/assemble_murs.py`, then `kit2/post_lot.py` (cornice ends, clean-up, LODs). Trajectories live in `tech/kit_destruction.py`, timber in `kit2/bois_anim.py`.

## Break geometry
- Cut surface: irregular facets on a 0.7 m grid. A rule narrower than the grid step does not exist on that surface: make bands at least 0.75 m wide.
- The city-side rim of the walkway stays whole (shaving it leaves 15 cm blades).
- Every island of 2 m or more is a body; small islands are removed only on what stays standing, never on debris.
- After a boolean, restore face orientation from the source object.
- A fallen slab has its four bottom corners in the ground (terrain y = 0 or the mound), never resting on its centre.
- Where a break crosses a modelled void (stair cage behind a door), duplicate the break faces reversed, 2 mm behind.
- No timber in bridging columns: all timber falls in the second collapse.

## Collapse animation
- The damaged static model contains the fallen blocks of the first collapse in their last-frame pose (vanilla does this; end gap 0.00 m). Lowest point of a resting block: -0.4 m.
- Falling blocks are closed and in one piece; varied sizes for the same count (0.45 to 1.55 x mean width).
- The rubble heap at the foot stays under ground until the first ground impact, then rises until the last.
- Pieces that stay on the walkway do not rotate, and never dip below their rest height (both cause one-frame pops).
- Second collapse: a high block never starts after the ones carrying it; large blocks (5 m and more) rotate slower; each resting block sinks under ground after its rest; meshes of the same material are merged per bone.
- Measure every clip frame by frame with `kit2/anim_frames.py` next to the vanilla clip, and compare frame 0 with the previous state as well as the last frame with the next state.

## Timber
- A timber is never cut by a break boolean; it stays or leaves whole. A long timber (over 3 m) leaves with its supports (probe 9 points along it).
- Timber has its own animation, one bone per group: hinged plank panels that tilt then slide, a beam left hanging, a few loose pieces that tumble and land flat, a staircase falling section by section, a tall trestle that folds in place. End bays stay up in the damaged state and fall in the second collapse.
- Long pieces are cut at the group limits; classify the faces of a long piece one by one (touching pieces merge into one island by position).

## Details that stay consistent across states
- A decor band that runs over the wall ends (cornice) is split at the end joints: the 2 m end segments belong to the end pieces, closed at both ends.
- On a piece with joints, clip all decor to the joint planes at the end of the build script.

## LODs (author's rule)
- LOD 1 and LOD 2 richer than vanilla (85 % and 55 % of LOD 0; vanilla 71 % and 34 %) because the game shows a light model too early; LOD 3 and 4 at vanilla figures (9 % and 1.2 %).
- Tool: `kit2/lods_rmv2.py` (also removes zero-area triangles). Small detached parts are dropped at LOD 3 and 4. A mesh with alpha is never decimated: kept LOD 0 to 2, dropped after.
- Known limit: a tower body does not go below about 700 triangles by edge collapse; a hand-made proxy is needed for less.
