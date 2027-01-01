# Dirt masks

## Dirt with the neighbours, whole citadel (14 Dec)

`cit_voisins.py` writes the neighbours of every building from the poses of `cit_ensemble`; `salissures_voisins.sh <key> <KIT> <blend stem>` bakes one building with them, runs `chaine_sale.py`, and `cmp_uv.py` compares the new dirty blend with the old one. Measured on 20 buildings: geometry and both UV layers come out identical, so **only the mask changes and no model has to be exported again**. Two exceptions: p2 shares the model of p1 and gets its own mask (`jerusalem_citadel_fort_p2_dirtmask`, written into the lot by `make_lot_citadelle.sh`, a one-off of 14 December that was never kept: not in this plugin nor on the author's PC); m10b, whose dirty blend was patched by hand, does not match and keeps its old dirt.

## Dirt must be continuous across neighbours (author, 14 December)

Baking with the neighbours is not enough: each building takes its streaks from what overhangs IT, so two flush faces can differ by a whole level (measured: both gates about 40 / 255 darker than the walls beside them over the full height; 51 of 226 height bands off by more than 25).

- **Measure** (`salissures_echantillons.py`, `salissures_compare.py`): every building at its pose, random samples of its mask on its faces, the samples flush against or covered by a neighbour within 0.6 m dropped (they are black and cannot be seen: before that filter the check reported a false step of 229). For each pair, the two strips on either side of the junction on a common plane, compared per 2 m of height.
- **Match** (`salissures_raccord.py`): within 4 m of a junction each texel is shifted by `share x (1 - d / 4) x (level of the neighbour at the junction - own level at the junction)`, the levels being local means on visible samples at the same height. The streak detail stays, only the level moves. Masks only: no model, no UV changes.
- **A model placed in several spots does not adapt; its neighbours do** (author). `FIXED` (p1, p2) keep their baked mask and the neighbour takes the whole step (`share` 1 instead of 0.5).
- **Keep the raw bakes** (`masques_cuits/`) and always match from them: matching a matched mask again applies the shift twice. `salissures_tout.sh` spots a fresh bake by its fingerprint, copies it there, measures, matches, and puts the matched masks back into the `*_sale.blend` files (the lot reads them there).
- Result on the citadel: bands off by more than 25: 51 to 9; more than 40: 30 to 2; mean 14.9 to 5.8. What stays is the streak pattern under the parapets, which is drawn in each building's own frame.
- Only faces on a common plane are compared and matched. Where a wall meets the flank of a tower at an angle, nothing is done.
- Order: any rebuild that changes a building's dirt UVs comes BEFORE the matching (the four towers were rebuilt first, then the whole citadel matched).

## What failed

- **Projection per facade**: on a model full of relief, merlons, parapet, brattices and wall overlap in the same island; streaks fell in blocks between merlons and nothing ran down the wall.
- Strengthening the mask fixes nothing if the dirt has almost the tint of the stone.

## Validated recipe (`kit2_salissures.py`)

1. `UVMap_1` = a non-overlapping unwrap of all pieces together (stone, walkway, ends), one mask per building.
2. Cycles bakes in that UV: ambient occlusion, world position and normal, atlas colour (to find the slits).
3. Per texel, in 3D: grime in hollows (occlusion); **streaks under everything that overhangs** (ray upward, distance to the overhang); washed band under high edges; wall foot; dirtier undersides; slits brown-black.
4. Mask 2048 x 1024, black = dirty.

## Rules

- Dirt must be well placed and at the right scale: always check by rendering the mask alone on the model.
- Under parapets, streaks start from the real crenels of the model, not from a regular step.
- **Every piece of a building gets dirt**, joint ends and walkway included, otherwise a cut shows.
- When an element that makes streaks stops before the end of the wall, extend it virtually for the computation.
- **A render sheet always shows atlas + dirt.** A sheet without dirt was taken for an oversight every time.
- Corner chains take the dirt of the wall under them.
- A face of a joint end glued against the main piece becomes visible when the wall breaks: it must not be dirtied like a hollow.
- Not verified: how the game shader combines dirt map and mask. The validated renders darken the dirt map at mix time (about x0.4); in game either a darker dirt map or the same setting will be needed.
- Two neighbouring modules must use the same recipe; streaks do not match to the pixel across a joint.

## Rules learnt from 15 to 18 December 2026

- **Stale position caches.** The 3D position of each texel is cached (`tex_<key>.npz`) and was only rebuilt when the mask was baked again, not when the building moved. After any change of pose, delete the caches of the moved buildings. Moved blocks got the dirt of their old place.
- **Fixed filling blocks ("followers", `raccord.py`).** A small block between two neighbours takes, for each texel, the 1/d²-weighted value of the neighbour points within 3 m (then 8 m) whose normal agrees (dot > 0.9). A texel left without a value takes the mean of its height. The neighbours do not move towards the block. Query by slices of 100 000 texels: the run was killed for lack of memory.
- **Stop on failure.** `salissures_tout.sh` must stop if `raccord.py` fails. It used to copy half-made masks.
- **Not exactly reproducible.** Run again with nothing changed, the matching moved 8 unrelated masks by 0.003 to 0.33 on average. Reinstall only the masks that should change.
- **Mask transferred to new UVs** (`transfert_masque.py`). When the build file no longer matches the delivered model, carry the baked mask onto the UVs of the compiled model: for each texel, take its 3D point, the nearest face of the same normal, and the value there.
- **Mask files.**
  - The `.dds` is DXT5, with the same grey in RGB and in alpha, and the texel at UV (0, 0) white (`masks_dds.py`, `install/mk_mask.py`). Masks made with full alpha (255) are wrong.
  - Write the `.tga` with PIL, never with ImageMagick `convert`. `convert` kept the bottom-left header but stored the rows in reverse order, so the image came out upside down in Blender.
  - Check every `.tga` against its `.dds`: correlation at least 0.999.
- **Bad results so far.** Mean gap at the joints 5.2 to 5.8 / 255 on the citadel. One band above 40 remains, on top of a filling block between a light and a dark neighbour.
