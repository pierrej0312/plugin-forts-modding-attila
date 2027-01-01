# The `working_models` folder (author's layout, 14 December 2026)

The author asked for one clean tree on his PC. Everything delivered goes there; nothing is delivered loose in other folders.

```
working_models\
  <key>\                       one folder per building key (bridging columns included: one folder each)
     <key>.blend               the model re-read from its compiled files, game shader imitated
     compiles\                 compiled files ready to import, every file name starts with the key
     captures\                 render sheets and videos
  citadelle\                   the assembled citadel: citadelle.blend + captures\
  Textures\                    the author's .tga (copied from his Assembly Kit Textures folder, never written back)
     a_traiter\                textures the models call that are NOT yet in his Assembly Kit Textures folder
     gabarits\                 one template per texture (png, psd when it exists) + atlas layout json
  final_mod\                   to merge into his existing mod; same structure as his pack: db\ and RigidModels\Buildings\
  docs\  _references_vanilla\  scripts\
```

## Key naming (decided 14 December 2026)

- Kit: `crusader_jerusalem_fort_<piece>`.
- Citadel: `crusader_jerusalem_fort_citadelle_<piece>`.
- A rename is done everywhere at once with `scripts/kit2/reorg.py`: folders, file names, the dirt-mask path inside every `.rigid_model_v2` (text field, zero padded, patched in place), the bridging-column keys called by wall tech files (`pieces[]/destructs[]/file_refs[]/key` and `/file`), mask file names. Check afterwards that no old key string remains in any compiled file.
- Atlas names are the author's and are never renamed.
- Longest vanilla key: 56 characters. Ours reach 66. Whether the game has a limit is NOT known: say so.

## Blend files

- Built by `scripts/kit2/wm_blend.py` from the compiled files (LOD 0), one collection per compiled file, only the intact state visible. Blender 4.3.
- Textures are linked relative (`//../Textures/...`), not packed.
- Materials imitate the author's shader in `jerusalem.blend`: diffuse to Base Color (and Alpha), metalness to Metallic, gloss_map inverted to Roughness, normal through a Normal Map node, specular to Specular Tint, roughness to Displacement height (midlevel 0.5, scale 0.5).
- Added for `tiled_dirtmap` materials: dirt map on UV1 (tiled 2 x 4) mixed by the building mask on UV2. The game's exact blend is not verified.
- `scripts/kit2/wm_citadelle.py` assembles the citadel from the intact compiled files with the poses of `cit_ensemble.py`.

## Textures

- Compiled models call four maps only: diffuse, normal, gloss_map, specular (measured on our files and on the author's 472 models). roughness, smoothness, metalness serve his Blender shader and BOB; no model names them.
- The author works in `.tga` with plain RGB tangent normals. A normal laid out like a vanilla `.dds` (x in alpha, y in green, red 255) renders black in Blender: convert before handing a `.tga` to him, keep the original beside it.
- Audit every texture for the seven maps he listed (diffuse, gloss_map, normal, roughness, smoothness, metalness, specular) and say which are missing; write it in `Textures\LISEZMOI_textures.md`.

## final_mod and db

- Structure measured on his pack: `db\battlefield_buildings_tables\`, `db\models_building_tables\`, `RigidModels\Buildings\<key>\`, `RigidModels\Buildings\Textures\`.
- Only keys that have a tech file go in `final_mod`. List the ones left out.
- He enters db rows by hand: give him the rows as `.tsv` next to the tables (`scripts/kit2/wm_docs.py`), never a binary table.

## PC clean-up rules given by the author

- Never touch the game folder (assembly_kit, data...), `Inspi`, `jerusalem_blend`, nor the loose files at the root of `attila modding`.
- Old folders we created go to `_to_delete` (move, never delete). Folders whose origin is not certain are listed for his decision.

## Defects found while tidying (15 December 2026) - check them on every delivery

- List the textures a delivery calls by reading the paths inside every `.rigid_model_v2`, never from memory. This found 24 door-leaf files still calling an atlas name that no longer existed (`jerusalem_citadel_vantaux_atlas_*`); they were repointed to `jerusalem_fort_doors_atlas_*` in place (shorter name, field padded with zero bytes, file length unchanged).
- A `.tga` handed to the author must read identical to its `.dds` (open both, compare pixels). Our trial `.tga` and dirt-mask `.tga` were stored upside down while the `.dds` were right; in Blender the dirt then shows as hard rectangles instead of streaks under the crenels.
- Dirt in the blends uses the same formula as the earlier review renders: dirt map on UV1 tiled 4 x 4, multiplied by (0.42, 0.38, 0.33), mixed over the diffuse by (1 - mask on UV2).
- A shell script that is already running does not pick up a step appended to its last line: launch the added step by hand.

## Blender material defects found on 15 December 2026 (author's report: "big texture and dirt bugs")

- One material per dirt mask. `wm_blend.py` cached materials by atlas name only, so in the assembled citadel every building got the mask of the first building loaded: hard dark rectangles, striped minaret, dark roof slabs. The material name now carries the mask key. Per-model blends were not affected (one mask per building). Check after any assembly: every object's mask image equals the mask its compiled file calls.
- Diagnose a "dirty texture" report in this order, with one preview render each: diffuse only, mask only (as base colour), diffuse + dirt, then the full shader. The mask-only view shows a wrong mask at once.
- Before blaming the masks or the UVs, compare with the construction blend: UV2 per triangle (BVH nearest point, barycentric UV) and mask pixels. Here both were identical; the defect was only in the material.
- Normal map images must be Non-Color.
- `cit_cycles.py`: Cycles beauty views of the citadel lit only by the Sky Texture (Nishita), two cameras placed after the author's reference photos.
- Delivered masks must be compared with the construction blend before every delivery: for each key, mean absolute difference between the delivered `.dds` and the mask image used by most visible faces of the `_sale.blend` (expected below 5 on 255; t1, t2 and p1 were at 37 to 43). `masks_dds.py` used to take the first image named dirtmask in the blend; a rebuilt building keeps its old bake as a second image and a blend can hold neighbours' masks. It now takes the image the visible faces use.

- Back faces are made transparent in the review materials, as in the construction blends. Whether the game culls back faces on these materials is not verified.

## Kerbs and masks, 15 December 2026 (afternoon)

- Author's rule: the kerb on the court side is continuous, meets the neighbour's kerb in an L at corners, with no stub running on and no hole.
- Check on the assembled site with a height map (ray cast from above, 0.15 m step): `controle_rebord_carte_hauteurs.py` then `controle_rebord_analyse.py`. Use only the largest enclosed ground component as the courtyard: single cells with no ray hit are cracks between two buildings, not courtyard, and gave three false holes.
- Stub test: kerb cells (15.12 to 15.3 m) farther than 0.5 m from any drop. Kerbs around stair wells are intended.
- `cit_bloc.py`: `kerb_end1` on a face stops its kerb at a given distance past the END vertex of the face. Local x runs from the start vertex; check on the built mesh which end moved before running the whole chain.
- A dirt-mask `.dds` is made from the matched `.png` written by `salissures_tout.sh` in `geo/kit2/`, never from the image packed in the construction blend (that one can be the raw bake, an old bake or a neighbour's mask). Two keys that share a model (p1, p2) still have their own mask, baked with their own neighbours.
- `reorg_un.py`: one rebuilt building into `working_models/<key>/compiles`, same renaming as `reorg.py`; the former files are kept aside.
- Author's decision (15 Dec 2026): gates p1 and p2 keep ONE model. A junction defect at one of them is fixed on the neighbour, not on the gate. Done for m12: its court face went back 2.0 m to the end face of p1, so the rear kerb of p1 ends at the corner where the parapet of m12 starts.
- When a face of a block moves, its tech (built from the draft tech) must follow: cut the draft platform polygons along the new face, move the firing rows of the parapet by the same distance, rebake the dirt of the block AND of every neighbour whose hidden faces changed, then rerun the dirt matching.
- Author's decision (15 Dec 2026): in the blends the floor normal map stays at full strength, as in his shader.

## Installing a rebuilt building (as done on 18 December 2026)

1. **Rename** the lot folder to the new keys with `install/reorg_un.py <lot>/<old key> <tag>`. It renames the files, the dirt-mask path inside each `.rigid_model_v2` (same field length) and the column keys called by the tech. The old compiled files go to `compiles_avant_<tag>`.
2. **Mask:** `.dds` DXT5 and `.tga` written with PIL (see `fort-modelling-rules/references/dirt.md`). The `.dds` goes in `final_mod/RigidModels/Buildings/Textures`, the `.tga` in `Textures/a_traiter/dirtmasks`.
3. **db rows:** one line per building in `final_mod/db/...`, as a file that says what to put in each field. The author types them into his tables.
4. **Check after copying:**
   - every installed file is identical to the container (md5);
   - every tech exists;
   - every piece cited by a tech has its model;
   - no model folder is without a db line.
5. **Replaced files** go to `_to_delete/rangement_2026-12-15/remplaces_<date>_<what>` on the PC. Never delete. Append the step to `final_mod/LISEZMOI_final_mod.md`.

- **`final_mod_en_attente`** holds the db lines and masks of buildings that have no tech or no destruction states yet. Empty since 25 Dec 2026 (bastions, corners and 45 degree pieces are in `final_mod`). Put a building's lines and masks back into `final_mod` with its models when they are finished.
- **Replacing files already in the packs** (`packbuild4.py` with `REPLACE=1 DB=1`): every pack entry that has a file of the same name in `final_mod` is taken from `final_mod`. First compare all of `final_mod` with the pack (25 Dec: 1 283 files, 0 different), then copy the new files, build, and compare the new pack with the old one entry by entry: only the files meant to change, and the db table, may differ.
- **Never create a folder inside `final_mod/Textures`.** One was created there by mistake and moved to `_to_delete`.
- **The author compiles with BOB and builds the packs himself.** Do not rebuild them unless he asks.
- The corrected leaf models of 18 Dec 2026 (`*_piece02*`, except the `gate_open_destruct_anim` files) were sent to the PC and their install was run with a guard: a file on the PC is replaced only when it still has the checksum of the last delivered version, otherwise it is skipped as modified by the author; the old files are saved (`remplaces_18dec_soir`). The commands were run; how many files were replaced is not shown. `[measured]`
