# Asset-side findings of December 2026

This file holds the facts about the assets themselves (models, textures and what BOB does to them, dirt, LODs, corner chains, foundations, doors, bridging columns, junctions, destruction, tech files and db rows, ground-level walls, stairs and breaches, bridges, vanilla references) and the author's standing decisions on the kit and the citadel, that were stated during the work and not yet written in the plugin. The defects the author saw, with cause, fix and status, are in `skills/fort-qa/references/defects-seen-by-the-author.md` and are not repeated here. It comes from the re-reading of the working session of 15-24 December 2026. Evidence tags, at the end of each statement: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in the editor or on a render; `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself, read in its source; `[measured]` read in files; `[hypothesis]` deduction not proven; `[author's decision]`; `[open]` not settled.

## 1. Textures and BOB

- The compiled models call four maps per material: diffuse, normal, gloss_map, specular. No compiled model calls `material_map` or `roughness`, neither ours nor the author's house compiled by BOB. `[measured]`
- According to the author, BOB needs the `_smoothness` and `_metalness` `.tga` to build `<atlas>_material_map.dds`; BOB also writes `_roughness.dds`. These maps are therefore needed for BOB, not for the pack: `_material_map.dds` and `_roughness.dds` are not copied to `final_mod`. This replaces the earlier statement that smoothness "serves nothing". `[hypothesis]`
- In the sets that work (the author's atlases stone, floor, wood, doors, breaks, rubble, and the Christian atlases `walls`, `floors`, `foundation`, `details` used by his working house), `_smoothness` is pixel for pixel the same file as `_roughness`, not its inverse. Both follow the gloss_map (correlation 0.90 to 1.00) but are much darker (mean 10 to 31 against 84 to 145). What BOB expects exactly is not known. `[measured]`
- Every map of a set gets the same size, the same resize and the same seam correction, so that they stay aligned. Two `_smoothness` maps had been left at 1774 x 887 and 1254 x 1254 while the five other maps of the same atlases were 2048 x 1024 and 2048 x 2048; what BOB does with two different sizes when it combines smoothness and metalness is not known. `[measured]`
- `breaks`, `rubble` and the dirt map repeat on the models and must tile. A texture tiles when the mean difference between its left and right columns (and between its top and bottom rows) is about the same as between two neighbouring pixels. The author's first files were about twice as strong at the border (for example 10.9 against 7.5), which shows as seams. `[measured]`
- Seam correction used: cross-fade over a quarter of the size, then resize on a 3 x 3 tiling, applied identically to the six maps of a set; the normals are renormalised afterwards. `[measured]`
- `test_white.dds` is a real file of `models2.pack` (`rigidmodels\buildings\textures\`). `test_mask.dds` and `test_gray.dds` exist in none of the base packs (`models`, `models2`, `models3`, `data`, `boot`, `charlemagne`, `slavs`, `blood`) at that path, nor in the author's `crusader_models.pack` (only ship versions exist); on the author's PC they were found only in the packs of other mods. `[measured]`
- Vanilla building models still reference `test_mask` 31 645 times and `test_gray` 7 466 times in `models2.pack`; the author's pack references them 472 and 95 times. In our kit all 66 buildings call `test_mask.dds` and 14 call `test_gray.dds`. `[measured]`
- The author's pack references the two files (472 and 95 times) and his house `hezekiah_house01` works in game without them: no custom version is needed. `[in game]`
- Both files were nevertheless written into the two packs, as 16 x 16 textures with the values found in the other mods: `test_gray` grey 128 in DXT1, `test_mask` red with alpha 1/255 in DXT5. How the game uses them when it finds them is not known. `[measured]`
- A BOB run can stop half-way with no error and no warning: one run announced 83 actions and did 36 (the dirt masks up to `straight_stairs_door`), the log stops there and none of the expected `.dds` was in `working_data`. The next run did 83 of 83 in 11 minutes. `[measured]`
- After each compile, count in `bob.log` the actions done against the actions announced, and check that every expected `.dds` is in `working_data\RigidModels\Buildings\Textures`; an empty `bob_error.log` would not have caught the stopped run. `[measured]`
- A diffuse made outside BOB would be written in DXT1 with its mipmaps. `[measured]`
- BOB compiled the stone diffuse in DXT1, without alpha (header read): nothing in the stone atlas may depend on alpha. `[measured]`
- 7 sliver triangles (0.3 m²) left after the fixes of 23 Dec 2026 measure correct in the `.blend` and stretched in the exported `rigid_model_v2`: the UV check is made on the exported file. A rounding of the UVs at export is suspected, not verified. `[measured]`

## 2. Dirt

- The dirt map is one colour map only: the models call `jerusalem_fort_dirtmap.dds` (7 165 references), with no suffix and no normal, gloss or specular for the dirt. `[measured]`
- Its source must be named exactly `<name>_dirtmap.tga` for BOB and come out as `<name>_dirtmap.dds`; with `_diffuse` in the name the models do not find it. `[measured]`
- The door leaves of the three gates still call the vanilla `greek_fort_test_dirtmap.dds` (303 references). `[measured]`
- The author's dirt map has a mean colour of 92 / 75 / 55 (76 / 60 / 53 in his final version) against 196 / 170 / 136 for the stone; the old trial map (147 / 129 / 97) was too close to the stone. `[measured]`
- The author's dirt map goes to BOB as it is `[author's decision]`. Requirements stated for it in the session: no direction (no runs, no lines: the mask gives the shape of the streaks), no large repeating motif, tiling in both directions. `[measured]`
- Since 17 Dec 2026 the `.blend` files no longer darken the dirt map: the multiply of 0.42 / 0.38 / 0.33 that was applied to the old trial map is set to 1. The real blend in the game is still not verified. `[measured]`
- On 17 Dec 2026 BOB compiled the dirt masks from their `.tga`. Compared with our own `.dds` they have the same size (2048 x 1024), the same format (DXT5) and the same orientation (correlation 0.998 to 0.999, no flipped mask). 37 masks of `final_mod` were replaced by BOB's. `[measured]`
- The installed dirt masks are DXT5 with 12 mipmaps (2048 wide). Masks first written without mipmaps on 19 Dec 2026 were redone with them. `[measured]`
- The kit's dirt unwrap gives about 3.5 times more mask texels per metre horizontally than vertically: 33.6 / 9.2 px/m on citadel e1, 22.6 / 6.5 px/m on the elbow piece. A bigger piece on the same 2048 x 1024 mask has blurrier streaks. `[measured]`
- The ground mesh of a ground-level wall (material 86, `terrain_blend`) gets no dirt, pieces that fall included, as in vanilla. This was stated as vanilla practice, with no measurement shown. `[hypothesis]`
- Reference values of the mean dirt gap at the joints, on 255: 4.6 to 8.8 at the joints of the kit wall put in the citadel; 5.2 with no point above 40 over 237 junction bands on 16 Dec; 23.4 before and 10.5 after the matching of 18 Dec, with 12 joints still above 40; 21.8 before and 5.7 after the matching of 19 Dec, with no band above 40. `[measured]`
- A small filling block bakes much cleaner than its neighbours (95 to 150 apart on 255) and has to be made to follow them. `[measured]`
- When a kit wall is used inside the citadel its dirt mask stays unchanged: it is the dirt of the custom neighbours that adapts to it. `[author's decision]`

## 3. LODs and corner chains

- When the corner-chain overlays are kept at LOD 3 and 4, measure that each overlay triangle is no further from the LOD 3 stone surface than from the LOD 0 one, with a limit of 10 cm. On the 16 models with chains the worst case was t1: 2 % of the chain area lifted by 13 cm. `[measured]`
- That 13 cm on 2 % of the chains does not show at 400 m was judged, not seen. `[hypothesis]`
- To remove the black of the chains only the diffuse of the stone atlas needs recompiling: in the voids of the chain band the normal, gloss and specular hold harmless values (they were filled too, for consistency). Checked on a render with the atlas without alpha, not in game: the black stays in game until the author compiles the corrected atlas with BOB. `[measured]`
- The black chains of t1 did not come from chains sunk too far into the wall. `[measured]`
- On the ground-level corner (20 Dec 2026) the chain was not cut because `chaines_rmv2.py` ran before `retarget_textures.py`: before the retargeting it does not recognise the chain and cuts nothing. Order to keep, as in `scripts/kit2/refait_corner_terreplein.sh` (lines 11 to 13 of the copy in the plugin, read on 24 Dec 2026; not from the re-reading of the session): `retarget_textures.py`, then `chaines_rmv2.py`, then `fixlod_rmv2.py`. `[measured]`

## 4. Foundations and battered bases

- The kit has the same foundation depth as the citadel, -18 m, since 18 Dec 2026; it replaces the -2 m at which the kit stopped (79 files dug). `[author's decision]`
- Citadel towers `t2`, `t4_minaret` and `t6` have no high battered base, only a low plinth like `t3`: 0.6 m out, up to 2.5 m (16 Dec 2026). `[author's decision]`
- Only `t1`, the older tower, has a high base: straight to 10 m, battered from 10 to 15 m. The top of its batter sits at the level of the rampart platform and tunnel floor, not higher. `[author's decision]`
- `m6a`, `m6b`, `m6c`: straight to 7 m, battered from 7 to 10 m, except the stub of `m6c` aligned with `m7`, which keeps the low 2.5 m foot. These values replace two earlier versions (a continuous slope up to 9 m and 11 m; then straight to 9 m with a batter from 9 to 11 m for t1, 7 to 9 m for m6, and a plinth 2 m out). `[author's decision]`
- The citadel plinth advances 1.0 to 1.1 m and is straight up to 7 m. Against the vanilla foot (section 13) it is less advanced at ground level (1.1 m against 2.0 m) and up to 0.7 m more advanced between 4 and 9 m. The effect on ladders and siege towers was not tested in game. `[measured]`

## 5. Doors

- On the gate leaves the diagonal braces, the locking bar and the cramps are real 3D parts; the 4 cross rails are painted in zone V2 (at y 76, 349, 621, 889 of the atlas). Braces, bar and cramps must not be painted in V2, or they appear twice. This is deduced from the model rules and measured on the atlas, not verified on a render; it replaces the earlier wording that listed the cross rails among the modelled parts. `[measured]`
- Zone V3 must look like a straight plank seen from the front, with the grain along its length, not end grain. `[hypothesis]`
- The four edges of a leaf read band V3 over the 0.5 m thickness. Braces and bar read only the middle of V3 (atlas rows 977 to 1015); the two rims (rows 968 to 976 and 1016 to 1024) serve the edges only. `[measured]`
- The edges of a leaf stay wood: no iron rim. `[author's decision]`
- A diagonal brace works in compression: it starts at the bottom on the hinge (pivot) side and rises to the top on the joint side, mirrored on the two leaves. `[author's decision]`
- The generator `gh2_porte.py` lays the braces in the same sense on both leaves, so those of the left leaf were upside down on the three gates. `kit2/miroir_echarpes.py` mirrors them in the three `*_sale.blend`; it must be run again after any regeneration of the leaves, then the 12 `piece02` files of each gate are rebuilt. `[measured]`
- An image generator given the four-zone door template produced four material swatches, not a door (the author saw it on the generated image). Method kept: ask for four separate images and assemble the 2048 x 1024 atlas by script, with the joints at x = 512 and x = 1536. `[hypothesis]`
- The gate animations concern the leaves only: their debris stay within |x| ≤ 6.14 m of the axis. When the gatehouse lost its side walls (removed parts start at 8 m) and the Damascus gate was cut at its towers (removed parts start at 26 m), nothing had to be re-animated. Before changing a gate, check whether the change reaches the debris zone of the leaves. `[measured]`
- Our gate leaves carry exactly the file names of the vanilla gate (`..._piece02_destruct01_gate_closed_destruct_anim`, `..._piece02_destruct02_gate_closed`), the leaf block of the tech has the vanilla structure for the intact and the broken state, and the animation has the same format as the breach animation of m6b. `[measured]`
- The gate breaks under the ram without a crash, at 0 degrees before and at 135 degrees on 23 Dec 2026. `[in game]`

## 6. Bridging columns

- A bridging column has no dirt mask of its own: it calls the dirt mask of its wall (`bridgingcolumn_arches_left/right` call `straight_arches_dirtmask.dds`; `citadelle_bridgingcolumn_m6b_*` call `citadelle_m6b_dirtmask.dds`) and the same atlases as the walls. 28 column folders were read, 18 of the kit and 10 of the citadel. Whether the dirt of a column joins the dirt of its wall was not checked. `[measured]`
- A bridging column has no `_tech.cs2.parsed`, which is normal (28 column folders read, 18 of the kit and 10 of the citadel): a check "every building has a tech file" must treat the columns apart. `[measured]` Exception, read in `scripts/kit2/tech_terreplein.py` and not in the re-reading of the session: the two columns of the ground-level wall get a tech file, for their scree platforms.
- In a destruction film the columns stand at ± the half length of the wall (14 m for m7), not at ±10 m: give `DEMI=<half length>`. `[measured]`
- The bridging columns of a kit wall used in the citadel must be in the pack with it. `[hypothesis]`

## 7. Junctions between buildings

- The gatehouse is the tower alone on the 20 m module (x -10 to +10), connectable to the straight walls, without shrinking the tower. As built on 18 Dec 2026 it is 22.7 m wide (x ±11.35): the tower overlaps each neighbour by 1.35 m, and the hard outlines are the tower alone (±11.6). These values replace the planned 22.4 m and 1.2 m. Not tested in game. `[measured]`
- A gate with its own wall stubs cannot be joined to a straight wall: the stubs occupy the place of the neighbour. `[seen in TEd]`
- The Damascus gate stops at the faces of its towers (x ±28; brattices and batter reach ±28.6; hard outlines at ±28.6). The walkway end pieces (piece03 / piece04) are the last 2 m inside the tunnels, without merlons; end pieces inside tunnels had never been tried in game on 18 Dec 2026. `[measured]`
- A gate module that can be placed on a diagonal must leave room for the inclined joiner: placed at 45 degrees with its 2 m wall ends, the Damascus gate left none. `[seen in TEd]`
- A kit wall is placed straight, on a grid line. The neighbouring custom blocks (m6c, bastion, e1) are trimmed to meet it. No kit wall is posed obliquely and joined by filler corner blocks (19 Dec 2026; it replaces the 10 degree line of 18 Dec and its two corner blocks). `[author's decision]`
- A straight wall re-aimed between two fixed neighbours leaves a wedge at one end (3 to 4 m) and an overlap at the other (20 m²). `[measured]`
- After any pose change, refresh every tool that reads poses before measuring: the junction audit, the per-texel dirt caches and the neighbour lists used for baking. `audit_jonctions.py` took the first `POSE['p2']` line of `cit_ensemble.py`, not the last, and audited the old layout without any warning. `[measured]`
- In WCE two aligned edges at 0 cm that do not have the same two corners get neither a blue line nor an orange one, and are not linked: this was the case of the gatehouse against the kit walls on 20 Dec 2026 (p1-t2 was not reported either). Only a blue line proves a joint. `[WCE]`
- Two steps were left as known on 19 Dec 2026: 12 cm between the bastion and e1 over 8.8 m, and 15.0 m against 15.2 m between the massif and the arcaded wall. `[measured]`

## 8. Destruction states and falls

- When the intact shape of a destructible wall changes, its falls are redone: when the base of `m6b` changed, both destruction animations and the two bridging columns were recomputed. `[author's decision]`
- The chain that was rerun for m6b: `export_s`, `destr2`, `colonnes2`, `bouts2`, `assemble_murs`, `post_lot`, the LODs, the tech; then `anim_controle.py` (no jump). `[measured]`
- A destruction film of a wall that stands on flat ground is made with `SOL_PLAT=1`. Without it the film tool puts the wall on the sloping ground of the ground-level wall, which uncovers buried rubble before the fall. `[measured]`
- The full-height scree spreads sideways at 50 degrees. On the destroyed ground-level wall it passes in front of the foot of the two intact neighbours (same setting as m6b, much more visible there); not changed. `[measured]`
- The breach of m6b plays in game without a crash, with the wall on decimal coordinates (TEd 493.383 ; 230 ; 939.683) and turned at exactly 90 degrees. It is a wall, not a gate: this proves nothing for gate leaves. `[in game]`
- The relief recipe (`height_map_mesh`) cannot serve for anything that changes during the battle, such as the rubble ramp of a destroyed state: the stamped relief is frozen when the map is compiled. `[hypothesis]`
- The kit wall `crusader_jerusalem_fort_straight_arches` (20 m module, 3 states, with its bridging columns) replaces the custom gate `p2` between `massif` and `m7`, which are not destructible. Whether its columns and its destroyed states fit against those neighbours was not checked. `[author's decision]`

## 9. Tech file and db rows of a building

- For the game a unit can stand wherever there is a platform and EF lines; the width of the wall does not decide. `[hypothesis]`
- On 20 Dec 2026 `straight_narrow` had a platform of 16 x 2.5 m at 15 m, 40 EF lines at the intact state, no stair, no pipe, no joint, category `fort_wall` and a docking line. `[measured]`
- With such a tech and such a row the AI could pick the narrow wall for ladders or a siege tower and land attackers on a dead end. Not verified in game. `[hypothesis]`
- Vanilla `sassanid_fort_straight_display` has 0 EF line in the db and 0 in its tech, and a category that is not `fort_wall`. `[measured]`
- State of `straight_narrow` on 21 Dec 2026: its 56 EF lines were removed from its tech in the three states, its db list is empty; its platforms, its collision and the category `fort_wall` were kept. It is therefore neither a vanilla display wall nor a real fort wall. This replaces the state of 20 Dec, where only the db lists had been removed. `[author's decision]`
- With 6 `straight_narrow` on the map (category `fort_wall`, empty db list, 56 EF lines in the tech) the game got past the wall-preparation step and crashed only later, at the garrison: that mismatch did not crash. `[hypothesis]`
- The complete way to make a wall pure decor is the category `generic` (as the houses), with no platform and no EF line, at the price of the fort-wall destruction settings (`weak_wall`, `ai_breachable`). Stated without a measure shown. `[hypothesis]`
- In vanilla, 764 tech files of 766 have the same EF lines as their `models_building` row: the same lines on both sides, or none on either. `[measured]`
- A real fort wall has its lines in the db: 125 for `eastern_fort_straight`. `[measured]`
- Vanilla rows with EF lines and WITHOUT a docking line, by category: gates 0 of 10, fort walls 4 of 87, unbreachable fort walls 9 of 22, towers 10 of 24. `[measured]`
- Docking lines in the kit: every straight wall has one over its whole length (20 m); the ground-level corner has one per face; the decorative narrow wall, the towers and the unbreachable citadel walls have none; `citadelle_m10b` (`fort_wall`, destructible) has none. `[measured]`
- The map loaded with these rows as they are, after a docking line was added to the 4 gates only. `[in game]`
- The 194 older rows of the author's `models_building` table all have empty EF and docking lists. This is not a model to follow: empty lists were later found to crash on gates. `[measured]`
- Our `battlefield_buildings` table has the format of the game's: version 19, 20 fields. `models_building` is version 3. `[measured]`
- The db category `bridge` alone makes a building a bridge for the game; besides the 1.0 m tolerance between the ground and the platform (0.1 m otherwise) it gives a reduced path cost. `[code]`
- An EF line may overhang its platform at a joint. On `citadelle_m10b` two EF lines of the end piece (0.5 m long) overhang the edge of their platform by 0.4 m on the joint side: their start is on the right platform and the rest lies over the neighbour's. It is not "a line without a platform". `[measured]`
- Never add a platform on a shared edge to cover such a line: it would overlap the neighbour's platform and break the shared edge. Correct the line, not the platform; if the line is moved back, update its coordinates in the db list too. `[author's decision]`
- `ef_parents.py` tests the middle of the line, which falls 8 to 15 cm beyond the edge in that case: it reported the lines of m10b wrongly. `[measured]`
- The collision is what projectiles hit; the hard outline is what blocks units. A hole in the collision (2 x 2 m at the foot of the outer corner of the ground-level corner) is not a hole for units when the outline covers it. Stated without a measure or a source. `[hypothesis]`
- Whether arrows pass through or under a building depends on its 3D collision, not on its hard outline: with a collision limited to the upper part, low shots pass under; to let arrows through a dome, remove the collision, not the outline. Not observed in game. `[hypothesis]`
- After the author's own Max export the two market domes keep only a collision block of about 2 m at 11.3 m. `[measured]`
- BOB makes the no-go ring from the hard object: in the tech the ring repeats the rectangle of the hard outline, and after `piece01_destruct01_hard01` was removed in 3ds Max and the building recompiled, the tech of the two domes had neither hard line nor no-go ring (only the collision and the model). When a tech is patched by hand, remove both. `[measured]`
- A raw `.CS2` exported from Max with the objects `piece01_destruct01_hard01` and `piece01_destruct01_hard02` compiles to a tech with `hard01` only. Observed on two files, not read in BOB's code. `[measured]`
- The Max names proposed for several outlines are `piece01_destruct01_outline01_hard` and `piece01_destruct01_outline02_hard`. It is not verified that BOB accepts them at compile, nor what attribute value they need: the author's kit holds no raw `.CS2` of a vanilla gate or aqueduct. This replaces the first advice "two Max objects `hard01` and `hard02`". `[hypothesis]`
- A second outline added by hand in the tech also needs its own no-go polygon, and is lost at each recompile. `[measured]`
- A whole building compiled without hard outline nor no-go ring, with a collision that reaches the ground (`rich_house16`: collision from the ground to 11.4 m on 12 x 7 m), will be walked through by units. Removing the outline is right only for something troops pass under, whose collision starts several metres up. The question was put to the author and not answered. `[hypothesis]`
- A `ground_ad` line across a passage is what a vanilla GATE has: `eastern_fort_gateway_e` (category `gate`) has a platform at 15 m over its passage, a `ground_ad` line across the passage, no collision below 8.5 m, a door piece (closed, ajar) and outlines named `outline01_hard` / `outline02_hard`, handled by a code path of their own. `[measured]`
- According to the WCE documentation the game inserts into the walkable ground the "wall lines" of buildings of a wall category. `[code]`
- On a vanilla wall that line lies inside the hard outline, so it has no effect on free ground; put across the tunnel of a block classed `unbreachable_fort_wall` it probably amounts to drawing a wall across the passage. The documentation does not say precisely what the game does with these lines. The rule "no `ground_ad` across a passage" is therefore tied to the wall category, not to passages in general. `[hypothesis]`
- A block with an open tunnel could be declared category `gate` with no leaves piece, as `citadelle_p1` already is; there is no in-game result on a leafless gate. A `gate` category makes the block stop being an indestructible wall for the game, and a real gate with leaves can be rammed and is treated by the AI as an entrance to take. `[hypothesis]`
- The kit gatehouse, a building of category `gate`, has both teleport doors and platforms `[measured]`; that they can therefore stay on a tunnel block declared `gate` is a deduction, not tested. `[hypothesis]`
- The kit towers are complete: the 9 kit towers have `gun_type` `att_tower_stone` and category `fort_tower` like the 28 vanilla stone towers, and 11 to 14 arrow emitters in their tech (8 on the vanilla end tower). `[measured]`
- On a custom piece whose foot is bitten by the front buttress of the neighbouring gateway (3.1 m deep, 0.65 m from the end of the gateway), the docking line stops 2 m before that buttress. Not tested in game separately. `[measured]`
- The line generator emits firing lines on a branch of walkway only above 3 m of length: a stub of 0.5 m carries none, and no line is placed past the end of the parapet. Once the branch of the elbow piece was lengthened it got its crenel and its lines (66 instead of 48). `[measured]`
- rpfm, the library WCE reads tech files with, accepts only the pipe types 1, 2, 3, 8, 9, 10, 11, 13, 14, 30, 32 to 35 and 38, and the EF line types 0 to 27. A tech outside these values cannot be read by WCE. All kit and citadel tech files passed. `[WCE]`
- A building with no tech file cannot be placed nor walked in TEd: this is the reason given for keeping the 9 unfinished buildings (7 angled walls, 2 stepped bastions) out of `final_mod`. Asserted, not tested. `[hypothesis]`
- A change of a building's hard outline requires regenerating the map (TEd "save as battlefield", then BOB); a change of other logic of the tech does not, because that logic is read from the models pack at battle time: the packs are rebuilt and TEd and the game restarted. Consistent with the massif tunnel working after a pack-only change, but never tested in isolation, and on 23 Dec 2026 it was stated as not known; the map was re-exported after every change of the elbow piece. `[hypothesis]`

## 10. Ground-level walls

- On vanilla `eastern_fort_small_wall_straight` every vertex of the ground meshes (material 86, `terrain_blend`) has vertex colour (1, 1, 1) and alpha 0; the `damaged_soil` meshes have alpha 1, or 0 to 1 at their edges. `[measured]`
- The vertex alpha is read as the weight of the mesh's own texture against the terrain painted in TEd. Not confirmed. `[hypothesis]`
- In the tech of the ground-level wall the ground platforms are cut in z: 15 m up to z 4.6; a slope from 15 to 14.7 m over 0.4 m (z 4.6 to 5.0) to pass the retaining step; 14.7 m up to z 9.3; then the ramp, lowered by 0.3 m. Whether units cross the 0.3 m step is not verified. `[measured]`
- The 0.3 m of the retaining step was taken from the vanilla low wall, whose steps are 0.3 and 0.5 m. `[author's decision]`
- Since v4 the ground and the court ramp are top faces only, with nothing underneath: the terrain of the map must fill under the ramp, otherwise the court face of the wall shows below it. Since v2 the ramp ends at 10.7 m (z 18.3), which replaces the 11 m of v1. Not tested in TEd. `[hypothesis]`
- The destroyed scree and its platforms are fitted to an outside ground that goes down to -6 m at 15 m in front of the wall. On another slope the scree floats or is buried a little, and its platforms with it; platforms that go down to -6 m are buried under a higher terrain. Nothing tested in game. `[hypothesis]`
- Distance between the docking line and the edge of the walk: 0.1 m on vanilla `eastern_fort_small_wall_straight`, 0.5 m on the vanilla 15 m wall, 2.6 m on our ground-level wall before 22 Dec 2026 (line at z -2.1; x -22.1 on the corner). Where the vanilla values were read is not stated. `[measured]`
- Since 22 Dec 2026 the docking line is on the wall face (z 0; x -20 on the corner), 0.5 m from the walk. Because the face is battered, the ladder feet visually cross the bottom of the talus, by up to 2 m. Whether ladders are climbed after the change is not reported. `[measured]`
- The WCE documentation reports that units do not climb when the platforms of two neighbouring walls do not meet exactly. `[code]`
- The junctions between the ground-level walls were measured exact (0.000 m). `[measured]`
- Units stand and line up on the ground platforms `[0,1,0]` of the ground-level walls, which lie above flat terrain. `[in game]`
- Known residuals of the ground-level corner, left as they are on 20 Dec 2026: the destroyed bank tops at 14.85 m against an intact ground at 14.7 m; LOD 3 and 4 lower the end of the ramp by 0.26 m; the dust and sound positions of its `.meta` were copied from the straight without being moved; the scree of the outer quadrant has no collision. `[measured]`

## 11. Stairs, ramps and breaches

- The vanilla destroyed wall has only a low mound (3.5 m at most; the wall measured is not named, and the vanilla low wall of section 13 is another case, an 8 m wall that leaves a mound of about 6 m): troops cross the breach at ground level, they do not climb to the walkway. `[measured]`
- Vanilla walls have no hard outline in their destroyed state. The redone ramp of m6b (a normal platform over an outline) leans on the vanilla wooden bridge, which has a platform above its outline: it is an experiment. Fallback if it fails: the vanilla low heap crossed at ground level. `[hypothesis]`
- Two results seen in game on ground platforms `[0,1,0]` laid above flat terrain: units stand and line up on the ground-level walls, and did not climb the rubble ramp of m6b (0 to 15 m) `[in game]`. That the two are the same kind of platform is the assistant's own reading; if it holds, "a ground platform above flat terrain cannot work" is not true in general. `[hypothesis]`
- For the door walls (small ramp, then teleport door) the cause of the failure is not isolated: the ramp, or the entry at 7.5 m. `[hypothesis]`
- Vanilla stairs made of ground platforms (`stairs_30m`) are only known on terrain that already rises. Remark made in the session, with no measurement shown. `[hypothesis]`
- Stamping a stair into the relief, as the bridge decks, is doubtful and was never tried: the relief mesh is 2 m, the slope contours of BOB ate about 4 m on each side of a 16 m deck so nothing may remain of a 4.7 m stair, and BOB blocks slopes above 30 degrees while the kit flights are at 37 to 38 degrees. `[hypothesis]`
- The author suggests that the masonry of a stair continues below z 0, in case the ground is not perfectly flat against the stair. It is right for the look (no void when the ground is uneven); it was not recorded as a decision. `[hypothesis]`
- Whether units take a stair does not depend on that masonry: the game compares the terrain with the edge of the platform, within 1 m. `[code]`
- On the map the foot of the only `straight_stairs_stone`, at TEd (265 ; 654), is buried by 1.2 to 2.9 m. `[measured]`
- With the landing of the elbow piece joined to the walkway over 3.5 m, then over 5.05 m, units went up by the towers in both cases, and walked down the stair. The 3.5 m link breached the 4 m rule of the kit but is not shown to be what turned the units away; this replaces the wording "a 3.5 m link was refused by the units". `[in game]`
- A unit standing at the foot of the stair still went to a tower: the idea that the game takes the shorter path (a tower costs almost no distance, the stair flight is 24 m) is contradicted. `[in game]`
- The reverse-engineering notes of WCE were searched and say nothing about the cost of a passage by teleport (pipe): the rule by which the game chooses a tower door over a walked stair is not known. `[open]`

## 12. Bridges

- The vanilla `bridge_stone_1` has no platform and no outline: it works by its relief only. Its raw `.cs2` is missing from the author's Assembly Kit (no `global/bridges` folder), so its `height_map_mesh` was set to 0 on 21 Dec 2026 to let BOB compile; since then it does not stamp its relief on maps compiled with this kit, and the value cannot go back to 1 while the raw `.cs2` is missing. `[measured]`
- On the three vanilla stone bridges of the map the terrain was 8.4 to 12.7 m under the deck. `[measured]`
- Units walked on the terrain under those decks, sank into the deck and did not cross near the citadel. `[in game]`
- Ways out named for a vanilla stone bridge: have Steam verify the Assembly Kit files (at the risk of overwriting the author's changes), sculpt the terrain under the bridge, or build our own bridge. `[hypothesis]`
- In a relief bridge the height-map mesh is added under the model and does not replace it: the deck of the model stays visible with its paving, BOB raises the terrain to 5 cm under it and units walk on that terrain. `[hypothesis]`
- The raised terrain may show on the sides and under the arch, where the model does not hide it. The vanilla mesh could not be compared (its `.cs2` is missing), so the shape CA uses at the edges and under the arches is unknown; no in-game answer was read. `[hypothesis]`
- The map is regenerated in full (TEd "save as battlefield", then BOB) every time a relief bridge is placed or moved, because BOB stamps the relief. `[hypothesis]`
- "Ground platforms as the ground": when a ground platform borders a foot of a platform bridge, the ground height at that foot would be that of the ground platform, not of the terrain. It is inferred from a vanilla bridge that works (on the tile `river_crossing/2x2_riv_lb_br_road_bl_tr/aa` the feet of `bridge_wood_complete` are about 2.3 units above the terrain), not read in the code. The kit's platform bridge relied on it for its laying margin, and that bridge was refused in game on 22 Dec 2026. `[hypothesis]`
- BOB applies the rotation of the building when it stamps the relief, so a tilted relief bridge should work; a bridge tilted in TEd, or a ramp module given an extra tilt or rotation on top of its own slope, was never verified. On the map a flat bridge kept a 15 degree tilt and a ramp was about 5 degrees off. `[hypothesis]`
- Use a fixed-ramp module posed flat instead of a flat module tilted in TEd. A ramp rises towards local +z; turn the bridge by 180 degrees for the other direction. `[hypothesis]`
- A bridge has a small access ramp at each foot, so that it need not always be laid flush with the ground. `[author's decision]`
- These ramps stay small, so that several sloped modules can be joined foot to foot, edge to edge, to rebuild the bridge of the citadel of Aleppo. `[author's decision]`
- The bridge is made of modules, not of one whole bridge, and its supporting arches are much taller (+30 m). `[author's decision]`
- If vanilla rocks (`attila_rock_01/03/04/05/06`) must stay under a deck for the look, the alternative to removing them is to pose copies of these models without a hard outline. Offered, not built, not tested: the author chose to remove the rocks. `[hypothesis]`

## 13. Vanilla references measured

- Foot of the vanilla wall, ray-cast on the compiled `eastern_fort_straight`, distance in front of the wall face by height: 2.02 m at 0.5 m; 1.21 m at 2 m; 0.67 m at 4 m; 0.41 m at 6 m; 0.14 m at 8 m; 0.01 m at 9 m. `[measured]`
- Vanilla low wall `eastern_fort_small_wall_straight`, intact: 4.7 m of flat top, then a ramp down 4 m over 9 m; the top platform is 4.7 m deep and then goes down in steps of 0.3 and 0.5 m, made as small slopes. Its ramps go up to about 35 degrees. `[measured]`
- Vanilla low wall, destroyed: the 8 m wall becomes a mound of about 6 m with slopes of 25 to 35 degrees; the earth ramp starts at 6.06 m at z 7.35 and reaches -1.84 m at 12.9 m in front; the small grass ramp on the city side stays in the destroyed state (y 5.5 to 4, z 7.3 to 11.6). `[measured]`
- Vanilla stairs: `stairs` has no platform at all, it is decor laid on the terrain and units follow the ground under it. `stairs_30m`, `stairs_doubleheight_30m` and `platform_staircase` have real walkable platforms. `[measured]`
- `stairs_30m`: 4 ground platforms, 2 side strips of outline, db category `ground_platform`, slope 26.7 degrees. `[measured]`
- Vanilla bridges without platform: `bridge_stone_1` has no platform and no outline (relief only); `bridge_wood_1`, `bridge_wood_1_end` and `bridge_wood_2_end` have no platform and a hard outline `hard01`: they are obstacles, decor jetties, not walked. `[measured]`
- `bridge_wood_complete`: 3 normal platforms and 2 ground platforms, `hard01` with 8 corners, no EF line; its ground platforms dip under the terrain beyond the feet (3.6 m over 6 m, no mesh; end ramps of 1 m over 2 m). `[measured]`
- `pontoon` and `road_planks`: ground platforms laid flat on the terrain. `[measured]`
- The stone bridge, the wooden jetties and `bridge_wood_complete` are in the db category `bridge`. `[measured]`

## 14. The author's standing decisions on the kit and the citadel

- Kit walls are used inside the citadel where they fit, "sans devoir encore créer un model custom"; the neighbours' dirt adapts to the kit wall. `[author's decision]`
- Citadel layout of 19 Dec 2026: m7 is straight, 28 m long (`half` 14), on the grid with the arcaded kit wall; the corner blocks `coin_m7_sud` and `coin_m7_nord` and their db rows are removed (66 buildings left). `[author's decision]`
- The single custom piece (wall, elbow and walked stair) replaces the door wall only on the side of the city next to the citadel. The door-wall models stay in the kit and on the rest of the map. `[author's decision]`
- Nothing replaces the old gate there, no solid wall: the passage stays open. `[author's decision]`
- A gap left in the enclosure between two outlines that must not touch (0.69 m between the gateway and t6) is closed by the author in TEd with a no-go zone and decor, not by a model. `[author's decision]`
- The gateway next to the citadel stands at TEd (482 ; 230 ; 1075), rotation 135, with the passage of its leaves 11.7 m from the face of the returning wall (9.7 m of free ground beyond the 2 m base). The room a ram needs to pivot is not known. `[author's decision]`
