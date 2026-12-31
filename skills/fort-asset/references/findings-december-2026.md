# Asset-side findings of December 2026

This file holds the facts about the assets themselves (models, textures and what BOB does to them, dirt, LODs, corner chains, foundations, doors, bridging columns, junctions, destruction, tech files and db rows, ground-level walls, stairs and breaches, bridges, vanilla references) and the author's standing decisions on the kit and the citadel, that were stated during the work and not yet written in the plugin. The defects the author saw, with cause, fix and status, are in `skills/fort-qa/references/defects-seen-by-the-author.md` and are not repeated here. It comes from the re-reading of the working session of 15-24 December 2026. Evidence tags, at the end of each statement: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in the editor or on a render; `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself, read in its source; `[measured]` read in files; `[hypothesis]` deduction not proven; `[author's decision]`; `[web]` historical or web research; `[working rule]` a choice of the assistant that the author did not state; `[open]` not settled.

## 1. Textures and BOB

- The compiled models call four maps per material: diffuse, normal, gloss_map, specular. No compiled model calls `material_map` or `roughness`, neither ours nor the author's house compiled by BOB. `[measured]`
- BOB merges `_smoothness.tga` and `_metalness.tga` into `<atlas>_material_map.dds` (read in `bob.log` and in BOB's DLL, 15 Dec 2026); BOB also writes `_roughness.dds`. These maps are therefore needed for BOB, not for the pack: `_material_map.dds` and `_roughness.dds` are not copied to `final_mod`. This replaces the earlier statement that smoothness "serves nothing". `[measured]`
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
- The floor gloss without stains was sent to the PC on 18 Dec 2026 as `jerusalem_fort_floor_atlas_gloss_map_sans_taches.tga`, in `working_models\Textures\a_traiter\`. It is a source for BOB and its suffix `_sans_taches` means that it does not replace the real gloss source by itself: it has to be renamed. Whether it was compiled is not reported. `[measured]`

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
- The edges of a leaf (its 0.5 m thickness, zone V3) stay wood: no iron rim there. `[author's decision]` (That this line concerns the thickness only is a reading `[hypothesis]`.) The two FACES (zones V1 and V2) do carry a painted forged-iron frame of about 15 cm on their four sides. `[author's decision]`
- A diagonal brace works in compression: it starts at the bottom on the hinge (pivot) side and rises to the top on the joint side, mirrored on the two leaves. `[author's decision]`
- The generator `gh2_porte.py` lays the braces in the same sense on both leaves, so those of the left leaf were upside down on the three gates. `kit2/miroir_echarpes.py` mirrors them in the three `*_sale.blend`; it must be run again after any regeneration of the leaves, then the 12 `piece02` files of each gate are rebuilt. `[measured]`
- An image generator given the four-zone door template produced four material swatches, not a door (the author saw it on the generated image). Method kept: ask for four separate images and assemble the 2048 x 1024 atlas by script, with the joints at x = 512 and x = 1536. `[hypothesis]`
- The gate animations concern the leaves only: their debris stay within |x| ≤ 6.14 m of the axis. When the gatehouse lost its side walls (removed parts start at 8 m) and the Damascus gate was cut at its towers (removed parts start at 26 m), nothing had to be re-animated. Before changing a gate, check whether the change reaches the debris zone of the leaves. `[measured]`
- Our gate leaves carry exactly the file names of the vanilla gate (`..._piece02_destruct01_gate_closed_destruct_anim`, `..._piece02_destruct02_gate_closed`), the leaf block of the tech has the vanilla structure for the intact and the broken state, and the animation has the same format as the breach animation of m6b. `[measured]`
- The gate breaks under the ram without a crash, at 0 degrees before and at 135 degrees on 23 Dec 2026. `[in game]`
- Outer face of each leaf (zone V1): a painted forged-iron frame about 15 cm wide (about 17 px) on the FOUR edges (top, bottom, outer edge, and along the central joint: two bands side by side with the joint visible between them), with reinforced corner plates, horizontal bands of about 20 cm that reach the frame, and large domed nails. The same frame is painted on the city face (zone V2), whose horizontals are the 4 cross rails. "je trouve que ça manque d'armature en métal sur les contours de la porte pour faire vraies portes du moyen age" (16 Dec 2026; accepted on the render, not seen in game). `[author's decision]`
- The leaves of the three gates (gateway, gatehouse, Damascus) are identical rectangles of 4.5 x 8.5 m with a straight top (measured in the `.blend` files): no arch is painted, and a four-sided frame is cut nowhere. The first texture template wrongly drew an arch. Zone V1 (1024 x 968 px) is the closed door of 9.0 x 8.5 m, about 114 px per metre, with the joint at x = 512 (511 to 513 on the delivered images). `[measured]`
- The 4 cross rails painted in V2 are each about 28 px (25 cm) high, over the whole width of each leaf and cut at the joint, centred at y = 76, 349, 621, 889; each 3D brace runs from one rail to the next. On the delivered image the nail rows are at y = 76, 348, 621, 888: measure them on every new V2 image, because without the rails the braces hang in the void. `[measured]`
- Zones V3 and V4 are strips of 1024 x 56 px that repeat along their length: they must join left to right. The source did not and was made tileable (gap at the seam 12 down to 4.5, about the gap between two neighbouring pixels). `[measured]`
- V3 was cut from the author's plank image; V4 from the most detailed band of the splintered-wood quarter of his first trial image. As long as V3 held the trial plank, the 3D braces and the bar were clearly lighter than the leaves. `[measured]`
- When the diffuse of the door atlas changes, its normal, gloss and specular are redone from the new diffuse. After the new diffuse of 16 Dec 2026 the three maps were still the trial ones, with the old drawing (painted braces, planks at other places): in game that would give a relief that does not match the colour. `[hypothesis]`
- An image generator asked for a new door "covered with nailed iron plates" returned a plain rusty metal sheet with no plates, nails, joint or leaves. What worked, for V1 then V2: send the author's nearly-right image back and ask to MODIFY it, keeping framing, size, planks, colour and the joint at x = 512. `[hypothesis]`
- History of the leaves: Mamluk doors are a wooden support with nailed metal plates or bands covering all or part of the surface, the simplest type being bands fixed by horizontal rows of nails (a Leiden study, which sees the tradition already under Fatimids, Zengids and Ayyubids). The leaves of the present Jaffa gate are iron-plated wood but Ottoman (1538): no direct proof for the 13th century. `[web]`
- Strap hinges ending in a flower are a European look that these sources do not describe: none is painted on the faces. Pivots in the threshold instead of hinges were not confirmed by any source found. `[web]`
- Not modelled on the leaves: the rounded pivot post (the leaves already turn on their outer edge) and a small wicket door cut in one leaf (extra geometry and one more destruction state for a detail the player hardly sees). `[working rule]`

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
- The kit wall `crusader_jerusalem_fort_straight_arches` (20 m module, 3 states, with its bridging columns) replaces the custom gate `p2` between `massif`, which is not destructible, and `m7`, which is (3 states and 4 `.anim` files, read on the installed files on 24 Dec 2026 `[measured]`). Whether its columns and its destroyed states fit against those neighbours was not checked. `[author's decision]`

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
- A block with an open tunnel could be declared category `gate` with no leaves piece, as `citadelle_p1` already is; there is no in-game result on a leafless gate. A `gate` category makes the block stop being an indestructible wall for the game, and a real gate with leaves can be rammed and is treated by the AI as an entrance to take. `[hypothesis]` According to the author (28 Nov) this does not hold for a gate INSIDE the enclosure, which the AI does not know how to break: the inner gates p1 and p2 have no leaves for that reason (his knowledge, not a test). `[author's decision]`
- The kit gatehouse, a building of category `gate`, has both teleport doors and platforms `[measured]`; that they can therefore stay on a tunnel block declared `gate` is a deduction, not tested. `[hypothesis]`
- The kit towers are complete: the 9 kit towers have `gun_type` `att_tower_stone` and category `fort_tower` like the 28 vanilla stone towers, and 11 to 14 arrow emitters in their tech (8 on the vanilla end tower). `[measured]`
- On a custom piece whose foot is bitten by the front buttress of the neighbouring gateway (3.1 m deep, 0.65 m from the end of the gateway), the docking line stops 2 m before that buttress. Not tested in game separately. `[measured]`
- The line generator emits firing lines on a branch of walkway only above 3 m of length: a stub of 0.5 m carries none, and no line is placed past the end of the parapet. Once the branch of the elbow piece was lengthened it got its crenel and its lines (66 instead of 48). `[measured]`
- rpfm, the library WCE reads tech files with, accepts only the pipe types 1, 2, 3, 8, 9, 10, 11, 13, 14, 30, 32 to 35 and 38, and the EF line types 0 to 27. A tech outside these values cannot be read by WCE. All kit and citadel tech files passed. `[WCE]`
- A building with no tech file cannot be placed nor walked in TEd: this is the reason given for keeping the 9 unfinished buildings (7 angled walls, 2 stepped bastions) out of `final_mod`. Asserted, not tested. `[hypothesis]`
- A change of a building's hard outline requires regenerating the map (TEd "save as battlefield", then BOB); a change of other logic of the tech does not, because that logic is read from the models pack at battle time: the packs are rebuilt and TEd and the game restarted. Consistent with the massif tunnel working after a pack-only change, but never tested in isolation, and on 23 Dec 2026 it was stated as not known; the map was re-exported after every change of the elbow piece. `[hypothesis]`
- A new key takes the db rows of its kit sibling, which also decides where it shows in TEd: the ground-level wall and its two bridging columns got 3 rows in each of the two tables, copied from the kit straight wall and its columns, and so appear under `Crusader/Jerusalem/fort`. `[measured]`
- Before installing a wall derived from another, read two things in the files: its tech names its OWN two columns (`bridgingcolumn_terreplein_left` / `_right`, not those of the kit), and every model of the wall and of its columns calls the dirt mask of that wall only. `[measured]`
- On 19 Dec 2026 the tech of the kit `fort_straight` was identical to that of vanilla `eastern_fort_straight` (EF lines, platforms, hard outline, no-go zone), and neither holds a docking line. The difference with vanilla was in the `models_building` row only: both lists were empty on our 69 keys at that date. `[measured]`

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
- Stamping a stair into the relief, as the bridge decks, is doubtful and was never tried: the relief mesh is 2 m, the slope contours of BOB ate about 4 m on each side of a 16 m deck so nothing may remain of a 4.7 m stair, and BOB blocks slopes above 30 degrees while the kit flights are at 37 to 38 degrees (30 and 34 degrees measured on `stairs_stone` and `stairs_wood` on 4 Dec; not re-measured). `[hypothesis]`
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

## 15. States of the installed buildings and docking lines of the gates, measured on 24 December 2026

Read on the installed files (`working_models/final_mod/RigidModels/Buildings`, tech files read with `scripts/tech/cs2rw.py`), on the vanilla `models_building` table extracted on 19 December, on the author's reference copy of the vanilla gateway tech, and on the json lists used to build the packs.

### States
- Destructible walls (piece01 with 3 states, piece02 and piece03 with 2, 4 `.anim` files): kit `straight`, `straight_arches`, `straight_hourds`, `straight_narrow`, `straight_stairs_door`, `straight_stairs_door_toit`, `straight_stairs_stone`, `straight_stairs_wood`, `straight_terreplein`, `straight_toit`, `external_corner_terreplein`; citadel `citadelle_straight`, `citadelle_m4`, `citadelle_m6b`, `citadelle_m7`, `citadelle_m10`; `citadelle_m10b` has the same states but 3 `.anim` files instead of 4. `[measured]`
- One state on every piece, no `.anim`: citadel `m1`, `m3a`, `m3b`, `m6a`, `m6c`, `m12`, `bastion`, `e1`, `e2`, `massif`, `p1`, `t1`, `t2`, `t3`, `t4_minaret`, `t6`; kit `tower`, `tower_b_corner_with_extension`, `tower_end_left`, `tower_end_right`, `gate_elbow`, the six bridges. `[measured]`
- Gates: `gateway` (pieces 01, 04, 03, 05 one state; piece02 = leaves, 2 states, 4 `.anim`), `gatehouse` and `gate_damascus` (pieces 01, 04, 03 one state; piece02 2 states, 4 `.anim`), `citadelle_p1` (pieces 01, 04, 03, 05, one state each, no piece02: no leaves). `[measured]`
- Every bridging column (kit and citadel): one piece, 2 states, 1 `.anim`. `[measured]`
So `m7` IS destructible; `m1` and `m3b` are not.

### Docking lines of the gates
- The 10 vanilla gateways (`<culture>_fort_gateway_e`, `barbarian_fort_gateway_a`, the three `*_fort_small_wall_gateway_a`) each have TWO docking lines: `DockingLine_piece01_destruct01_line01` and `DockingLine_piece01_destruct02_line01`, both (0.126 ; 0.5) -> (-0.126 ; 0.5), direction (0 ; -1), 0.252 m long. Two cinematic gateways have none. `[measured]`
- Our gates (`gateway`, `gatehouse`, `gate_damascus`, `citadelle_p1`) have ONE, `DockingLine_piece01_destruct01_line01`, same values; their piece01 has one state. `gate_elbow` has one long line. `[measured]`
- Vanilla `eastern_fort_gateway_e` tech (reference copy `attila modding/reference/eastern_fort_gateway_e/game_files`): every piece (01, 04, 03, 05, 02) has TWO states, `destruct01` and `destruct02`. So the table carries one docking line per state of piece01: two in vanilla, one for our gates whose piece01 has one state. `[measured]` The map loads and a ram breaks our gate with one line `[in game]`.
- `eastern_fort_straight`: 1 docking line (destruct01 only) although its piece01 has several states; `eastern_fort_tower_c_straight_with_extension`: 2 lines, both named `piece01_destruct01` (line01, line02), on its two wall ends. `[measured]`

## 16. Four conflicts settled by measurement on 24 December 2026

The re-reading of the conversation left four values in conflict. They were read the same day on the installed files (`working_models/final_mod`, the author's `reference` copies of vanilla files, the compiled textures), with `scripts/tech/cs2rw.py` for the tech files and the readers of the add-on `io_scene_rmv2` 1.22.4 (`rmv2_format`, `anim_format`) for models and clips. Nothing was modified and nothing was tested in game.

### Slope of the stairs
- Computed from the geometry of the sloped platforms (rise / run): `straight_stairs_stone` and `straight_stairs_wood` 30.2 degrees (0 to 7.5 m over 12.9 m, 4.0 m wide) then 33.8 degrees (7.5 to 15 m over 11.2 m, 4.3 m wide); `straight_stairs_door` and `straight_stairs_door_toit` 34.8 degrees (0 to 7.5 m over 10.8 m, 4.0 m wide); `citadelle_e1` 36.0 degrees (0 to 15 m over 20.65 m, 8.4 m wide); `citadelle_e2` 39.5 degrees (0 to 15 m over 18.22 m, 6.0 m wide); `gate_elbow` 38.9 degrees (0 to 15 m over 18.6 m, 5.0 m wide); `citadelle_t6` one platform at 38.4 degrees between 15 and 20 m. `[measured]`
- So the figures of 4 December (30 and 34) and of 5-15 December (34.8) were right, and "37 to 38 degrees for the kit flights" (22-23 December) described the court stairs. Every stair is above the 30 degrees that BOB blocks on the relief. `[measured]`
- **Stored normals.** A platform polygon stores a normal. On 54 of the 946 platform polygons of the installed tech files it differs from the geometry by more than 1 degree: the stair flights of the four `straight_stairs_*` walls in the intact and damaged states (28.7 and 30.6 degrees stored against 30.2, 33.8 and 34.8), one platform of `citadelle_t6` (stored flat, geometry 38.4 degrees), and 11 to 16 polygons of the destroyed state of `citadelle_m4`, `m7` and `m10b`. The three vanilla tech files read (`eastern_fort_straight`, `eastern_fort_gateway_e`, `eastern_fort_tower_c_straight_with_extension`, 75 polygons) have none. `[measured]` Whether the game uses the stored normal or recomputes it is not known, and no observed defect is tied to it: `e1`, `e2` and `gate_elbow`, which units do not climb willingly either, have exact normals. `[open]`
- Counted with a finer threshold: 113 polygons differ by more than 0.05 degree (the 54 above, plus 59 between 0.05 and 1 degree in the rubble of `citadelle_m4`, `m7`, `m10`, `m10b` and `m6b`); the vanilla files stay within 0.004 degree, and their stored normal is the unit Newell normal of the polygon with y >= 0. The stale values repeat from one wall to the next (the same stored slopes on `m4`, `m7` and `m10b`, 28.7 degrees on the four stair walls): they look like normals kept from a source geometry that was then resized. `[measured]` for the figures, `[hypothesis]` for the cause.
- Test copies with exact normals, nothing else changed (same size, every other field identical on re-reading), are in `working_models/_TEST_normales_plateformes_24dec` for the ten buildings; they were put in the two crusader packs of `data` on 24 December (10 h 40) and, on the author's yes, installed in `final_mod` the same day (14 h 15; former files in `working_models/_to_delete/final_mod_remplaces_24dec_normales_chaines`). The copies in `<key>/compiles` still hold the former normals. What the author saw in game on the stairs, the `t6` ramp and the rubble was not described: no effect in game is recorded. `[open]` Tool: `scripts/checks/platform_normals.py` (report, or `--fix <folder>` to write a corrected copy; it refuses to write over its input). `[measured]`

### Top of `t3`
- Platforms: 6 polygons, all at 15.00 m, 162 m² in all; no pipe, no EF line, 14 arrow emitters. Model: 225 m² of horizontal faces at 15.0 m, 150 m² at 24.0 m (undersides included, no platform there), then a block with horizontal faces at 28.5 m (62 m²) and a top at 30.0 m. `[measured]`
- So both descriptions of 6 December hold together: a full flat terrace at 24 m with a higher corner block, as decor, and a playable floor at walkway level (15 m).

### What the arrow slits read as black
- The back faces of every slit recess are folded onto one UV point, (U 0.4844 ; V 0.9473) as stored in the model file, V counted from the top of the image, that is in band P9 (the bottom sixteenth of the image): 142 triangles on the kit `tower`, 153 on `tower_b_corner_with_extension`, 157 on `citadelle_t3`, 154 on `citadelle_t1`, 299 on `gate_damascus`, each about 18 to 36 m². `[measured]`
- That texel is black and transparent, (0, 0, 0, 0), in the three compiled diffuse files: the pack source in `final_mod` (1024 x 2048, 20 Dec), its backup before reduction (2048 x 4096, 14 Dec) and the file in `working_data` that TEd reads (17 Dec, byte for byte the same as the backup). In all three, 47.3 % of band P9 is transparent and black, and nothing is transparent outside P9. `[measured]`
- **The compiled stone atlas carries a 1-bit alpha.** Read block by block in the `working_data` file: 15 982 blocks of band P9 are in 3-colour mode and use index 3 (the transparent value); 1 244 of them also hold stone colours, which an encoder without alpha would not produce; and the 14 801 texels that are transparent AND bright in the source `.tga` come out black and transparent. A transparent texel of the `.tga` therefore comes out black whatever colour was painted under it. `[measured]` This contradicts the statement kept since 18 December that the atlas was compiled "without its alpha, transparent texels keep their stored colour". What was seen that day (black between the chain blocks) fits an opaque stone material that does not test the alpha. `[hypothesis]`
- The `.tga` of 18 December that fills the transparent texels of P9 with masonry (`working_models/Textures/a_traiter/corrige_pour_bob`: colour (187, 160, 134) under the slit point, alpha still 0) was never compiled: no compiled file holds that colour. `[measured]` Compiled the same way it would give black again at those texels, since their alpha is 0. `[hypothesis]`
- Share of the LOD 0 surface that reads a transparent texel: chain meshes 0 % (`tower`, `citadelle_t3`); stone mesh 110 m² of 3 969 m² on `tower` (2.8 %), 22 m² of 4 573 m² on `citadelle_t3` (0.5 %), 0 on `straight`. `[measured]` On the tower only 18 m² of those 110 m² are slit recesses within 1.6 m of an emitter; what the other 92 m² are (door and tunnel recesses were meant to be dark) was not looked at. `[open]`

### Pieces of the first vanilla fall
- `eastern_fort_straight_piece01_destruct01_anim`: clip version 5, 20 images per second, 201 frames, 10.0 s; 16 bones, of which 15 move (the root stays still); the model has 36 meshes (3 764 triangles), 31 on moving bones (2 246 triangles) and 5 on the still bone. "15 blocks", "16 pieces" and "31 moving meshes" are three counts of the same clip. `[measured]`
- Moving bones, first to last frame: median horizontal travel 5.9 m (5.85 m outwards along -z), maximum 10.0 m; median drop 12.0 m. `[measured]`
- Second fall (`piece01_destruct02_anim`): 201 frames, 53 bones, all moving, 98 meshes (9 376 triangles). Some bones end far below the ground (lowest at -292 m) and up to 83 m away: pieces sent out of view rather than left on the ground. `[measured]`
- End pieces: `piece02_destruct01_anim` 199 frames, 3 bones of which 2 move, 7 meshes (523 triangles); `piece03_destruct01_anim` 101 frames, 3 bones of which 2 move, 7 meshes (478 triangles). `[measured]`

## 17. Corner-chain plates and the stone behind them, measured on 24 December 2026

Rule of the author the same day: chain plates stand a little off the wall and are never embedded in it. `[author's decision]` The installed models (`final_mod`, intact state of `piece01`) were read with `scripts/checks/chain_offset.py`: each chain triangle is looked at from 6 cm in front, and the first other surface of the piece is located. 16 pieces carry a chain mesh. Nothing was modified.

- **Precision of stored positions.** Plain half floats: smallest step between distinct coordinates 0.98 mm for 1 to 2 m from the model origin, 1.95 mm for 2 to 4 m, 3.91 mm for 4 to 8 m, 7.81 mm for 8 to 16 m, 15.62 mm for 16 to 32 m (read on `citadelle_t1`, `tower`, `gate_damascus`). `[measured]` Every gap found is a multiple of 3.9 mm.
- **LOD 0 to 2, share of the chain area by gap:**

| Piece | coplanar (0 mm) | 7.8 mm | 11.7 mm | 15.6 mm | over 18 mm |
|---|---|---|---|---|---|
| `citadelle_t1` | **50.1 %** | 0 | 0 | 49.9 % | 0 |
| `citadelle_t2`, `gate_elbow` | 0 | 50 % | 0 | 50 % | 0 |
| `gatehouse` | 0 | 25 % | 25 % | 50 % | 0 |
| `tower`, `tower_end_left`, `tower_end_right` | 0 | 0 | 75 % | 25 % | 0 |
| `tower_b_corner_with_extension` | 0 | 0 | 50 % | 50 % | 0 |
| `citadelle_t3` | 0 | 0 | 33 % | 67 % | 0 |
| `citadelle_t4_minaret` | 0 | 0 | 25 % | 75 % | 0 |
| `citadelle_m12` | 0 | 0 | 31 % | 56 % | 13 % |
| `external_corner_terreplein` | 0 | 0 | 56 % | 13 % | 31 % |
| `citadelle_t6` | 0 | 0 | 0 | 100 % | 0 |
| `citadelle_p1`, `gateway` | 0 | 0 | 0 | 50 % | 50 % |
| `gate_damascus` | 0 | 0 | 0 | 40 % | 60 % |

- **`citadelle_t1`:** the coplanar plates are all those of the faces at x = +16.906 m (15.9 m²) and x = -18.906 m (22.5 m²), beyond 16 m from the origin; the faces at z = +15.766 and -15.766 m (38.4 m²) keep 15.6 mm. `[measured]` So the 12 mm asked by the generator was lost in the 15.6 mm grid.
- **LOD 3 and 4 (same figures on both):** the simplified stone passes in front of the plates on `citadelle_t3` (17.9 % of the chain area, plus 0.3 % coplanar), `citadelle_p1` (14.7 %, plus 1.7 %), `citadelle_t1` (9.7 %, plus 29.6 % coplanar), `gatehouse` (6.9 %), `gate_damascus` (2.8 %, plus 1.9 %). On the eleven other pieces no plate is coplanar with the stone or behind it at any LOD. `[measured]`
- What the author saw before stating the rule was not described; whether the coplanar faces of `t1` flicker in game was not observed by us. `[open]`
- **Test copies** of the five models (`working_models/_TEST_chaines_decollees_24dec`, made with `scripts/checks/chain_push.py`; put in the two crusader packs of `data` on 24 December at 13 h 20 and, on the author's yes, installed in `final_mod` at 14 h 15, former files in `working_models/_to_delete/final_mod_remplaces_24dec_normales_chaines`; what the author saw in game near and far was not described, so no result in game is recorded `[open]`): LOD 0 to 2, no plate in the plane of the stone or behind it, smallest gap 15.6 mm; moves: `t1` two faces by 31.2 mm, `gate_damascus` two faces by 15.6 mm, `gatehouse` 3.9 and 7.8 mm, `t3` one face by 3.9 mm, `p1` none. LOD 3 and 4: plates moved by 7.8 to 78.1 mm; `t1` and `gate_damascus` clean; simplified stone still in front on about 1.5 % of the chain area of `gatehouse`, 0.4 % of `t3`, 0.3 % of `p1`; string courses and corbels that cross the chains at LOD 0 (1 to 2 % of their area) still do. Chain area stretched at the corners by 7 to 10 % at LOD 3 and 4, 2.5 % at LOD 0 on `t1`, under 1 % elsewhere. File sizes unchanged; every other mesh byte for byte identical; UV, normals, colours and faces of the chain meshes identical. `[measured]`
- Sills, lintels and shutters are asked 2 mm in front of the stone by the generators; that is below the grid beyond 2 m from the origin. Their compiled gap was not measured. `[open]`

## 18. Stepped bastions: vanilla read again and ours finished, 24 December 2026

Decisions of the author that day: the seven angled walls destructible as vanilla; the two stepped bastions with **two states, as vanilla**; bastions first; shape, tower stone above 15 m, battered base at 0 m, smooth high flank and a bite open to the sky for the damaged state all accepted. `[author's decision]`

### Vanilla `eastern_fort_straight_stepped_up_10m_square_bastion_a` (tech and models)

- 3 pieces, 2 states each. `piece01`: 9 platform polygons at the intact state (terrace at 25 m on x -5 .. 8, z -5 .. 4.5; high walkway x 6.2 .. 10; stair, one tilted polygon x -5.78 .. 6.2, z 5 .. 9, normal (-0.641, 0.768, 0); low walkway x -10 .. -5.78), 9 at the damaged state: the terrace loses a notch at its front edge (x -1.16 .. 5.97, z -5 .. -2.8) and a corner at the back on the low side. `[measured]`
- Hard outline and no-go ring identical in both states; one line only (`hard01`, at y = 5), no `ground_ad`. No pipe, no docking line, no file reference, no arrow emitter. EF lines: 57 then 45 on `piece01`, 4 on the low end piece. `[measured]`
- `piece02` is the low end (platform x -10 .. -8, z 0.5 .. 3 at 15 m), `piece03` the high end (x 8 .. 10 at 25 m); both lose their platform and their parapet at their second state (top of the box at 15.0 and 25.0). `[measured]`
- The `stepped_down` tech is not the plain mirror of `stepped_up`: 7 platform polygons at the intact state and 56 EF lines, and the 4 EF lines of the end pieces are on the high end. Use each building's own vanilla tech as the base. `[measured]`
- Files: 20 plus a `zone_tech.xml`; no `piece01_destruct02.meta` (a two-state building has no fall after its last state). Fall of `piece01`: 21 bones, 167 frames at 20 per second, 48 meshes, 7 106 triangles. Damaged model: 5 953 triangles at LOD 0, a hole blown in the upper front and low-flank corner of a hollow shell, a few blocks at the foot on the low side. `[measured]`
- Foot: the model goes down to -2.5 m; between 0.6 and 3 m it has vertices only on the low side (base mouldings there, plain faces on the high side). `[measured]`

### Ours

- Intact rebuilt with the chain plates at 15.6 mm (`EPS=0.015625` in `kit_marche.py`): 1 206 and 1 208 triangles, 5 LODs, -18 m. Chains: 15.6 mm at LOD 0 to 2, smallest 11.0 and 7.6 mm at LOD 3 and 4, nothing coplanar or behind. `[measured]`
- Damaged state and falls with the wall chain run at `levels = 2` (`marche_destr.py`): the bite is the vanilla notch pulled 0.6 m inside on its three inner sides, its floor a chute of 58 degrees towards the front face; 6 blocks fall. 2 408 and 2 357 triangles. Fall: 18 meshes, 7 bones, 201 frames, no jump, every mesh within 0.10 m of the next state on the last frame, frame 0 identical to the intact state (0 of 3 300 rays on each side). `[measured]`
- Tech (`tech_marche.py`): vanilla platforms, EF lines and smoke kept unchanged; our hard outline (front foot at z -8.9, city side at 10.5 as the kit straight wall), collision prisms, boxes. Every platform point is on a floor at both states except the stair (risers of 0.25 m under a tilted platform, 0.08 to 0.13 m) and the 10 cm of platform under the parapet (z 0.5 to 0.6), as on the kit walls (`scripts/checks/platform_points_on_floor.py`). `[measured]`
- Category `unbreachable_fort_wall`, as vanilla; 106 and 105 EF lines in the `models_building` rows, no docking line. Installed in `final_mod` and in the two crusader packs on the author's yes (24 Dec, 19 h). **Not seen in TEd, not tested in game.**
- Known differences: the EF lines of the terrace front are the vanilla ones, so soldiers stand about 1.3 m further from our thinner parapet; our damaged model keeps its floor where vanilla removes the back corner of the terrace (no platform there at that state); the far LODs of the damaged state stay heavy (2 161 and 2 345 triangles); 1.2 % of one texture set of the intact model has no LOD 3 / 4 surface within 0.3 m, not located; fallen blocks rest at y = 0, so they are partly buried where the terrain rises. `[open]`

## 19. The two 90 degree corners of the kit, destructible as vanilla, 24 December 2026

Decision of the author: the seven angled walls destructible as vanilla, the two 90 degree corners first. Both are installed in `final_mod` and in the two crusader packs on his yes (24 Dec, 21 h 40). **Not seen in TEd, not tested in game.** Both corners were redone on 25 December with the composer of the 45 degree pieces and replaced in `final_mod` and the packs: section 20 gives what changed; the figures below are those of the first version.

### Vanilla, the seven angled walls (tech files read)

- 3 states on `piece01`, 2 on each end piece, for all seven. Intact state: `hard01` and a `ground_ad` line (type 26). No docking line, no pipe. `[measured]`
- The destroyed state calls `roman_fort_bridgingcolumn_right` and `roman_fort_bridgingcolumn_left` (not `eastern_`), one at each end, with a full matrix. External corner: left at (0 ; 0), right at (-20 ; 20); internal corner the same. This settles the conflict noted on 14 December. `[measured]`
- EF lines: 100 to 122 at the intact state (19 on `angled_joiner`), 5 to 70 at the damaged state, none at the destroyed state. Platforms of the destroyed state: 34 to 69 (4 on `angled_joiner`). `[measured]`
- Ends: `external_corner` piece03 at x -2 .. 0, piece02 at z 18 .. 20; `internal_corner` piece02 at x -20 .. -18, piece03 at z 0 .. 2. `ground_ad` of the internal corner: (-20 ; 25), (5 ; 25), (5 ; 0). `[measured]`

### Method (`scripts/kit2/coin_etats.py`, `tech_coin.py`, `refait_biais.sh`)

The broken states are composed from the compiled files of the kit straight wall, as for the terre-plein corner (20 Dec): one arm is the straight moved, the other the straight turned a quarter, both cut on the diagonal z = x + 20. The intact state is the corner's own model (`kit_biais.py`).

- **Salient corner** (`COIN_KIND=ext`): arm 1 = straight moved by -10 in x; arm 2 = (x, z) -> (-20 + z, 10 - x). Fill of scree in the outer quadrant.
- **Re-entrant corner** (`COIN_KIND=int`): arm 1 = straight moved to x -20 .. 0 with its face line at z = 20; arm 2 = (x, z) -> (z, 10 - x). Only the battered feet cross. The square behind the corner (x 0 .. 9.3, z 20 .. 29.3) belongs to neither arm: it is cut out of the corner's intact model, closed by two faces of broken masonry, and stands at every state; at the destroyed state the two column stumps of the kit stand against it (the corner becomes a pillar).
- Four things measured on the way, which the terre-plein corner of 20 Dec very probably has too (not checked on its files):
  1. A group that only translates (the mound that rises, the base that sinks) was kept whole by one arm and crossed the diagonal. It is now cut on the diagonal: rubble at its final place, the rest at its start place.
  2. The second fall of a straight wall keeps the two column stumps as fixed meshes, because the column buildings replace them. At the corner end of each arm no column is called: the stumps vanished at the change of state. On the salient corner they now sink under the scree during the fall, with the fallen block of the end piece that rests on them.
  3. The two mounds do not have the same height on the diagonal (same mound, another place along the wall), and the fill does not taper as the mound does: dark slits. Curtains of rubble close the cut edges.
  4. The column model already holds the broken end piece: adding the straight's `piece02` / `piece03` `_destruct02` beside it doubles every face (black patches in a Cycles render).
- Column placement, read in the straight's tech: `right` is the identity at x = -10, `left` a half turn at x = +10; the matrix is written for row vectors (p M + t). `[measured]`

### Figures

| | Salient | Re-entrant | Vanilla (ext / int) |
|---|---|---|---|
| Triangles, intact | 642 | 642 | 3 339 / 3 281 |
| Triangles, damaged / destroyed | 7 988 / 5 843 | 7 874 / 9 079 | not read |
| Platforms intact / damaged / destroyed | 9 / 15 / 41 | 11 / 16 / 47 | 4 / 3 / 34 and 7 / 4 / 69 |
| EF lines intact / damaged | 106 / 97 | 118 / 132 | 100 / 12 and 122 / 12 |
| First fall: meshes / bones | 114 / 47 | 118 / 47 | not read |
| Second fall: meshes / bones / triangles | 266 / 132 / 24 365 | 312 / 150 / 28 862 | not read |

- No jump in any fall. Last frame of the first fall: 2 meshes 0.7 and 0.9 m from the damaged state (salient), 10 meshes between 0.4 and 1.1 m (re-entrant: fallen blocks cut on the diagonal in the static model, whole in the fall). Last frame of the second fall: only stumps left. `[measured]`
- Start of the falls against the state before (3 300 rays on each side): 9 rays differ for the first fall of the salient corner (the corner merlons of the intact model), 29 depth and 39 texture for its second; 5, then 3 and 35, for the re-entrant corner. `[measured]`
- Columns called at (0 ; 0) and (-20 ; 20), `ground_ad` on the vanilla line, for both.
- `models_building` rows: 211 and 258 EF lines (every EF line of the tech, all pieces and states); two docking lines each. Format of a docking line in the row: name, start x, start z, end x, end z, direction x, direction z (the straight: (10 ; 0) to (-10 ; 0), direction (0 ; -1)). Salient: one per arm up to the tip, as the terre-plein corner. Re-entrant: one per arm stopped 8 m before the corner `[working rule]`. **Corrected on 25 Dec:** "vanilla has no docking line on its corners" was read in the tech, where docking lines never are; the vanilla `models_building` rows do have them, and they are not these (section 20).

### Known gaps

- LODs of the broken states are those of the straight wall: identical or nearly (7 988 at every LOD on the salient corner; 7 833 and 9 125 at the farthest on the re-entrant one).
- `.meta` files (dust, sounds) are the straight's: their volumes are not moved onto the corner.
- Re-entrant corner: not checked by measurement that the fixed stumps of the second fall coincide with the column models of the destroyed state; the fallen block of each corner-end piece vanishes at the change of state.
- The platforms of the broken states are planes over irregular rubble, as on the straight wall: the gap to the surface is often more than 6 cm (`platform_points_on_floor.py` is only meaningful on the intact state there).
- No film of the falls, no textured render.

## 20. The five 45 degree pieces, and the two corners redone, 24 and 25 December 2026

Author: "Les 45deg" (24 Dec, 22 h 03). The five pieces are installed in `final_mod` and in the two crusader packs on his yes (25 Dec, 1 h 13); the two 90 degree corners, redone the same way, replaced the first version on his yes (25 Dec, 2 h 22). **Nothing seen in TEd, nothing tested in game.**

### Vanilla read for this work

- Tech of the five pieces (`models2.pack`): the destroyed state calls the `roman_` columns **at the two free ends only**, nothing at the bend; 44 to 59 scree platforms (4 on `angled_joiner`); no hard line at the destroyed state (two short ones at the ends of `external_angled_to_grid_joiner`); the hard line of the damaged state is wider outwards than the intact one. `[measured]`
- Column frames: `right` sits at the end that is local x -10 of a straight wall laid on the pan, in the wall's frame; `left` at local x +10, half a turn. The pan at 45 degrees always has its local x along (0.7071 ; -0.7071) and its city side along (0.7071 ; 0.7071). `[measured]`
- The direction of the `ground_ad` line is not tied to the columns: it runs from the left column's end to the right one's on three pieces, the other way on the straight and two pieces. `[measured]`
- **Docking lines are in the `models_building` row** (`data.pack`), never in the tech. The straight has its whole face line; `angled_joiner` its whole pan less 0.17 m at each end. **Every two-pan piece has ONE segment of 0.25 m per pan, near the middle of the pan** (the four joiners, the external corner). The internal corner has the whole line of its pan on z = 20 and one 0.25 m segment on the other; why is not known `[open]`. `[measured]`
- **Bones of the vanilla second falls:** `angled_joiner` 30, straight 53, joiners 63 to 74, external corner 67, internal corner 100 (the largest read). First falls: 8 (`angled_joiner`), 16 (straight), 29 to 34 (the six others). Whether the engine has a limit is not known `[open]`. `[measured]`
- Vanilla destroyed `angled_joiner`: its 4 platforms are a ridge 0.28 m wide across the wall, between the two columns. The kit columns have a hard quad of 4.02 m each: on our 8.28 m piece they leave 0.24 m. A destroyed `angled_joiner` is passable only once its columns have fallen, in vanilla and in the kit. `[measured]`

### Method (`scripts/kit2/b45/`)

All five are composed from the compiled kit straight, like the corners: a real run of the destruction chain on a short wall would not leave, fixed in the second fall, the stumps that the kit columns then replace.

- `biais_cfg.py`: each piece as two ARMS of the straight (angle, free end, which end of the straight is the free end) and a cut plane through the bend, normal to the sum of the two travel directions. `angled_joiner` is two windows of the straight (its x -10 .. -5.858 and 5.858 .. 10) on a seam in the middle. The two corners are in the same table since 25 Dec.
- `biais_lib.py`, `biais_etats.py`: what is new against `coin_etats.py`:
  1. **A falling block that crosses the cut is clipped at its start pose and its cut closed** with a fan of break faces. The corners kept such a block whole or dropped it by its centre: holes in the first frame.
  2. **The fallen blocks of the damaged state are the blocks of the first fall, baked at its last frame**, not the straight's static blocks cut again. End of the first fall against the damaged state: 0.2 to 0.6 % of cells differ (first corners: 1.1 and 1.2 %; the kit straight itself: 0.8 %).
  3. A riser of break faces on the cut plane between the top envelopes of the two arms' standing masonry, inside the depth of the wall.
  4. **The rubble of the two arms is brought to the same height on the cut** (their mean, fading over 3 m; normals turned to the vertical on the cut). Before: a step of 0.4 to 2.5 m hidden by a curtain.
  5. At a bend, what neither arm covers comes from the intact pilot: a wedge per arm (beyond the arm's end plane, on its side of the mitre), standing at the intact and damaged states. In the second fall the wedges, the two stumps at the bend and the blocks of the bend's end pieces sink under the scree. **Nothing stands at a bend at the destroyed state**, as vanilla. The re-entrant corner of 24 Dec kept a pillar and two columns there: gone in its second version.
  6. The scree is continued past the end of an arm with the profile it has where the scree platforms end (x 8 or -10), with a relief, then mitred.
  7. **The second fall of a two-pan piece is brought from about 150 bones to 88**: the groups that only sink become one per arm, the smallest turning blocks are attached to their nearest neighbour until 40 remain per arm (`merge_moving`).
- `tech_biais.py`: platforms of each arm cut on the mitre, continued to it by a quad past every platform edge on the arm's end; EF lines cut on the mitre, each attached to the platform under its middle; hard line and no-go as the mitred footprint; `ground_ad` on the axis; columns at the free ends; docking lines copied from the vanilla row of the same piece.
- Intact model of `angled_joiner` changed (`kit_biais.py`, `cuts_of`): a crenel astride each joint and one crenel of 1.284 m in the middle, the layout the two windows of the straight give.
- `.meta` files: every dust volume and sound moved to its arm (never seen or heard in game).

### Checks without Blender, and the kit straight as the reference

- `cmp45.py`: any frame of a fall against static files, five parallel projections on a 0.5 m grid; `plat45.py`: platform points against the highest surface, three states; `controle45.sh`, `assemble45.sh`. **Each check was first run on the kit straight itself**, which gives the figure to compare with.

| | Kit straight | angled_joiner | Re-entrant joiners | Salient joiners | Corners v2 (ext / int) |
|---|---|---|---|---|---|
| Triangles intact / damaged / destroyed | 354 / 3 999 / 2 460 | 194 / 2 454 / 2 191 | 642 / 8 490 to 8 528 / 6 454 to 6 530 | 642 / 8 355 to 8 477 / 5 707 to 5 723 | 642 / 8 396 / 6 078 and 642 / 8 452 / 7 827 |
| Bones, first / second fall | 24 / 74 | 14 / 53 | 47 / 88 | 47 / 88 | 47 / 88 |
| Platforms per state | 4 / 7 / 23 | 7 / 5 / 15 | 13 / 19 / 51 or 52 | 9 or 10 / 15 or 16 / 47 or 50 | 9 / 15 / 45 and 14 / 19 / 52 |
| EF lines of piece01, intact / damaged | 55 / 62 | 22 / 29 | 116 / 130 | 107 / 110 | 106 / 97 and 118 / 132 |
| Platform points on a floor, intact, at 0.12 m | 97.8 % | 98.0 % | 98.0 % | 97.6 % | 97.1 / 98.1 % |
| Same, damaged, at 0.6 m | 89.1 % | 98.8 % | 89.3 to 89.6 % | 87.5 to 87.6 % | 85.9 / 92.1 % |
| Same, destroyed, at 0.6 m | 74.9 % | 69.5 % | 75.3 to 77.3 % | 74.7 to 74.8 % | 75.7 / 77.0 % |
| First fall, start against intact (cells that differ) | 3.7 % | 2.6 % | 3.4 to 3.6 % | 3.3 to 3.6 % | 3.6 / 3.6 % |
| First fall, end against damaged | 0.8 % | 0.2 % | 0.4 to 0.5 % | 0.6 % | 0.9 / 0.4 % |
| Second fall, start against damaged | 10.1 % | 8.7 % | 10.7 to 11.3 % | 11.4 to 11.5 % | 11.8 / 11.2 % |

- Hard line corners, `ground_ad` and column places fall on the vanilla points for all seven pieces (`angled_joiner`: the four hard corners are vanilla's to the centimetre). `[measured]`

### Found on the kit straight by these checks (installed, not changed)

- **At the first frame of its second fall the walkway floor is missing on about 17 of its 20 m**: 19.5 m2 of floor instead of about 120; the top blocks have no top face. 355 cells of 4 905 differ, all seen from above. Every composed piece inherits it. `[measured]`
- Its scree platforms (6 m triangles) are within 0.6 m of the rubble for 75 % of their points only, and stop at x = 8 (nothing on the last 2 m, under the left column). `[measured]`

### Known gaps

- LODs of the broken states nearly identical from one level to the next, as on the straight.
- Near a bend the top of the broken wall is the straight's (a 0.5 m crenel at the end of the 20 m pan), not the pilot's: a small change of shape at the impact.
- EF lines near a bend follow the crenels of the straight, not the pilot's.
- The scree added at the bend is smoother than the mound (seen on the city side of the destroyed re-entrant corner).
- The terre-plein corner (20 Dec) is still on the first method.
- Films exist for `angled_joiner` and `internal_angled_to_grid_joiner` only; no textured render.

## 21. First battle with the new pieces: crash on fire lists, rams and gate passages, 26 December 2026

- Map regenerated with the kit pieces in place of the vanilla ones (5 `angled_joiner`, 3 `external_grid_to_angled_joiner`, 2 `internal_angled_to_grid_joiner`, 1 `internal_corner`, 6 + 4 stepped bastions, 5 `straight_stairs_door`): same position, rotation and height as the vanilla piece each replaced; walkway edges shared with both neighbours (8.5 m) except at the ends of sections. [measured on the compiled tile]
- Crash a few seconds after the assault order: see `fort-tech-file/references/tech-elements.md`, "Fire emitters and their face lists". Three tech files corrected, installed in `final_mod` and both packs; no crash since. [in game]
- Rams not moving towards `gatehouse` and `gate_damascus`: see the same file, "Passage in front of the gate leaves". Corrected; every gate destroyed by rams. [in game]
- Checked and found sound that day: db rows of the 223 kit keys of the map, files of every replaced piece in the pack, docking lines (equal to the roman vanilla rows), 796 collision meshes.
- `gate_damascus` is 56 m long on its diagonal. On the 10 m grid, an `angled_joiner` at TEd (780 ; 1480) and an `external_grid_to_angled_joiner` at (860 ; 1540) end 24.14 m from its centre: each overlaps the gate by 3.86 m, and the gate shares no walkway edge with anything (before them: a 4.43 m hole to the straight at 780 ; 1480). Not corrected; shortened variants proposed, not built.
- The author reported crashes as attacker before these pieces were on the map; no dump of those exists, their cause is not known.
- Not reported yet: siege towers on the 45 degree pieces, corners and bastions; destruction of the new pieces.

## 22. Crash at deployment without a fort perimeter, walked stairs, vegetation, 26 and 27 December 2026

**Crash as defender at the deployment screen** [in game, cured]. Full dump (`procdump -e -ma -w attila.exe <folder>`), game 1.6.0: access violation at `Empire.Retail.dll` + 0x2BEE01 reading address 0x60. The function loops over 0x58-byte records of a battle AI object (the functions of its vtables carry the label "Current focus"), then takes `[[[obj+4]+0x38]+0xc4]+0x1d4` and reads a position and an orientation in it without testing it. That pointer is null on the bad map; 34 other places of the code test it, and the function of the "settlement strength" tooltip reads the same pointer. Between the last pack that loaded and the first that crashed, `ai_hint_polyline_marker.markers` lost its group of type 35: the `AIH_FORT_PERIMETER` polygon (204 points around the city) was no longer in `tile.ted`. The author drew it again (211 points): the map loads. That the null object is the fort built from the perimeter is deduced from these two facts, not read in the code. Not the cause: the forest textures and the narrow stairs, both introduced in the same pack.

**Compiled AI hints**: layout and type ids in `scripts/checks/aihints.py`.

**Stairs that units climb** [in game]. A test piece, one flight of 15 m at 45 degrees along the city face, five NORMAL platform polygons, a landing of 4.7 m, no pipe, everything inside a closed hard outline, is climbed at 7.5 m, 5 m and 4 m of width. The stairs that were never used (door walls 4 m / 35 degrees, stone and wood stair walls, elbow piece 5 m / 39 degrees) had GROUND-flag platforms on the stair and an open hard polyline leaving it outside. Which of the two differences matters is not isolated. Stairs of another mod read in its pack (9 m / 18 degrees / 9 polygons; 7 to 7.9 m / 29 to 31 degrees / 5 polygons; 20 m / 27 degrees) are all normal platforms inside the hard outline from y 0, without pipes.

**The four kit stair walls redone with the 4 m stair** (27 Dec, installed on the author's yes, not seen in game): `straight_stairs_door`, `_door_toit`, `_stone` (stone, same model for door and stone; `_door_toit` keeps the shelter of the walkway, its city post in front of the landing replaced by two posts at the sides of the opening) and `_wood` (flight and landing in timber). Three states as before: the stair is whole in states 1 and 2 (measured in the models), state 3 is the mound of 1 to 3 m with the 23 ground platforms re-seated on the new model. Tech = the installed tech of the straight wall (or `straight_toit`) plus the stair; the landing-side column of the stone variants has its outline extended over the stump of the landing. Approximations: collision of the timber stair solid like the stone one; collision of the shelter unchanged.

**Teleports from a landing: not known.** In the 786 vanilla tech files of `models2.pack`, the 110 type-30 pipes (wall doors, tower extensions; 15 buildings) all have their lowest point at y 0.00 and their exits at 15.0 to 15.3; none starts on a platform. Pipes starting high exist only in siege towers and ladders, with other types (32, 33, 34, 35, 14, 11). A test piece (`crusader_jerusalem_fort_straight_stairs_door_test`: the old door wall, stair platforms made normal, closed outline, the six pipes still entering on the landing at 7.5 m) is installed; result not reported yet.

**Vegetation generated at compile time** (measured on the compiled tree lists). Painting the ground textures `forest_0` to `forest_3` makes BOB add trees, a different number per climate (5 877 hand-placed -> 5 899 default, 6 074 Med, 6 083 Desert; after more painting 6 128 / 6 915 / 9 165). `AIH_AMBUSH_FOREST` polygons alone add none. `ground_type_map.png` is nearly black on vanilla tiles and does not drive it. `tree_list.bin`: `FASTBIN0`, u16 version, u32 species, then per species u16 length, name, u32 count, count x (3 floats + 2 bytes); reader `pack_map/treelist.py`.

**Defence engines.** One EF line of action 22, 4.17 m long, exists only on the vanilla solid square bastion (y 15.03, z -6.49), the curved bastions (y 8) and the siege towers (0.83 m): read as the place of the engine, not seen in game. Kit piece `jerusalem_fort_straight_with_solid_squared_bastion` built to the vanilla dimensions (platform x -6..6, z -7.5..0.5 at 15 m, two states, category `unbreachable_fort_wall`), installed; engine placement not reported yet.

**Rams** (vanilla tables `battle_entities`, `battlefield_siege_vehicles`). `att_vehicle_battering_ram`: capsule of radius 4.5 m (ratio 0.5), turn speed 5, walk 1.5; siege tower 3.5 m and 30; ladder 2.8 m and 30. Docking clearance: ram 1, tower of 15 m 2.5, of 8 m 2, ladder of 15 m 1.6. Consistent with the passage rule (9 m: no move; 10.5 m: works). Kit bridges have no hard outline and 16.2 m of deck; on the map of 27 Dec the free width is at least 15.2 m on the seven kit bridges and 10.5 m up to 20 m beyond their ends. The author still saw rams struggle on the flat kit bridges: cause not known.

**Single-sided cloth.** The six street cloths of the author (`cloth_large`, `cloth_tiny`, `urb_velum_01` to `_04`, one LOD each) had no face looking down for 96 to 100 % of their faces and were invisible from below; vanilla `tent_top_01` models both sides (40 triangles up, 32 down, no coincident pairs). `kit2/envers_rmv2.py` adds a reversed copy of each face 1 cm against its normal (triangles doubled: `urb_velum_01` 13 109 -> 25 766). Installed on the author's yes, not seen in game.

**Decisions of the author on other cities** (27 Dec): Aleppo = walled city whose gates have leaves, citadel without leaves like Jerusalem; Krak des Chevaliers and Rhodes = he wants a ram to cross a bridge and attack a gate with leaves, which needs the bridge question answered first; the Krak comes after Jerusalem.

## 23. Stair foot, gate ends, exact poses, capture points, 27 and 28 December 2026

**Exact poses** [in game]. Stair wall at TEd (1000;1570) and the internal joiner beside it: red placement, no firing line. Measured on the compiled tile: the external joiner next to them stood at yaw 89.972 degrees, so its walkway corners were 2 to 3 cm from the neighbours' (tolerance 1.4 cm). Retyped at 90 by the author: both walls take units. A stair wall at X 1190.0391 (3.9 cm off) had two joints not joined in the same way. Check: `scripts/checks/poses.py`.

**Elbow stair** [in game, cured], **Damascus gate and its two links** [in game, cured]: see `fort-tech-file/references/tech-elements.md`, "Stair foot and gate ends". Scripts in `scripts/tech/fixes_28dec/`. The two links replace `external_grid_to_angled_joiner` at (860;1540) and `angled_joiner` at (780;1480), rotation 90; pans 3.858 m and 4.426 m shorter than the vanilla-sized pieces; 96 and 15 EF lines, one docking line on the grid link.

**Door test piece** [in game]: stair climbed, landing teleports not used; removed from the map by the author.

**Capture points.** A MAJOR point linked to the citadel towers showed no zone twice. The 75 maps of `tiles.pack` and `tiles4.pack` (`pack_map/capvan.py`): 0 or 1 MAJOR per map, each a circle (`radius`) with no `building_list`; tower points are MINOR with buildings; the exe knows only MAJOR and MINOR. In `capture_location_list.xml`, for radius types `capture_point_list` is the centre and `position` the flag. Author's final setup: MAJOR `victory_point_temple` as a circle, citadel as MINOR `capture_point_towers` with 7 buildings.

**Outlines at runtime.** The elbow cure changed a hard outline and worked on a map compiled before it; the compiled `non_terrain_outlines.xml` holds only drawn no-go zones.

**Bridge** [in game, not solved]: see the same reference and `open-questions.md` A14. Bridge collision as built: deck top 0.05 m above the terrain, parapets at x +-8.1 to 8.7; db category `bridge`, `height_map_mesh` 1.

**Decals** (27 Dec): compiled `prop_marker.markers` = header, at byte 124 a u32 9 and a u32 count, records of 96 bytes from 132 (16 floats, translation in tile coordinates), then the key table. 7 505 decals in `tile.ted`, 7 214 compiled; those placed directly are at their stored position; those inside grouped instances are displaced. Ungroup with Ctrl + U.

**Averaged normals** (27 Dec, installed, seen by the author as an X on the bastion front before the fix): big faces of the damaged states carried vertex normals 45 degrees off the face normal on every LOD (solid bastion 19 faces / 293 m2 in state 1; the four stair walls; the two stepped bastions). `kit2/aplat_rmv2.py` sets the corner normals of faces above 0.5 m2 deviating more than 20 degrees to the face normal; 8 files replaced. Also applied to `link_grid` LODs 3 and 4 (15 faces).

**Houses of the Christian quarter** (28 Dec, reading only). The author's Hezekiah models follow one recipe per house: a walls object of 20 to 114 faces, a corner object, a details object carrying about 95 % of the triangles (11 000 to 37 000), foundations down to -14 or -15 m, plant planes, roof; one UV map; exported in place. He is building reusable modules ("tour d'habitation") from his concept boards; nothing built by the plugin yet. `pack_map/blendcols.py` lists the collections of a .blend without opening Blender (needs `blender-asset-tracer`).

## 24. Rams and relief, evening of 28 December 2026

The author removed the bridge from the test map and ran four compiles (strip of 16 m; strip of 30 m; no-go zones narrowed; go zone and no-go zones narrowed). Result and table: `fort-tech-file/references/tech-elements.md`, "Siege engines look at the relief only". The bridge building, its collision, its db row (`collision_3d`), docking, go zones and no-go zones are all cleared. `collision_3d` is still false on `crusader_jerusalem_fort_bridge_stone` from the morning test.

Side findings: BOB packs every file of the tile's `battlefield` folder, including leftovers of an older compile under the same tile name (the pack of `test_bridge` carried eight tree lists of 26 Dec, 7 296 trees mostly 150 to 250 m up); two tiles saved under near-identical names (`test-bridge`, `test_bridge`) do not share a height scale (ground at 10.0 on one, 10.7 on the other for buildings at 10.0).

**29 Dec, fifth causeway test** [in game]: flat 22 m (TEd X 1038 to 1060), terrain outlines 14 m apart, go zone 17 m, no-go zones 16 m apart: the ram crosses. An intermediate compile with 20 m of flat gave outlines 10 m apart and was not played.

## 25. Wide flat bridge, 29 December 2026

Built, detailed with the author over five rounds (voussoirs, less proud and under the parapet, details, recessed face arches, soffit in chain stone), installed at 09:10 (`final_mod`, both packs at 2 811 entries, Assembly Kit `.cs2` and one row in each raw db file), placed by the author on `test-bridge` at TEd (1048.01; 1008.16), height -4.549, rotation 0. Compile of 13:26: relief printed at 9.95 on 22 m, terrain outlines 12 m apart at both ends of the deck, wider at mid span. **In game (15:42): the ram crosses.** Author's decision (15:44): no other wide module. `collision_3d` set back to true on the 16 m flat bridge (15:55); the seven bridge rows are true. Recipe and rules: `fort-modelling-rules/references/bridges.md`. Not tested: siege tower on the wide bridge; the wide bridge on Jerusalem.

**29 Dec, 18:31** [in game]: wide bridge glued to the gateway on the test map, the ram crosses and breaks the gate. Pose and rule in `bridges.md`. Same evening on Jerusalem (compile of 17:55, not played): four bridges replaced by the wide one by the author; `checks/bridge_widths.py` gives 20 to 25 m of relief and 32 m or more between terrain outlines on them, 12 to 14 m on the 16 m bridges left. First load report of the map with `checks/map_budget.py` (figures in `fort-siege-map/SKILL.md`); heaviest key by its own textures: `new_dome_of_the_rock`, 84 MB.

## 26. Captured towers and hit points, 31 December 2026

- Seen by the author on compile 26: every tower turns to his colour when captured and keeps shooting at his units only (checked with an enemy unit in range).
- Measured: all towers and gates linked to one of the 17 capture points; our tower row equal to a vanilla stone tower but for the model; vanilla tower tech 2 states (8 emitters, then 0), ours 1 state (13 or 14 emitters).
- Tycherious (Discord, 1 Dec): destruction removed from gates and towers, attackers take them and they fire at the defenders. In their pack: the 30 vanilla towers in category `gate`, 30 000 hit points.
- Done: 9 rows, `category` `fort_tower` to `gate`, `hit_points` 1250 to 30000; both packs rebuilt with `packbuild6_db.py` (2 811 entries, 0 different block outside the table, 9 rows changed). Author, 03:11: the towers fire at the other side. The map was not recompiled.
- Then 78 rows, `hit_points` only: 65 to 6 500, 7 to 3 750, 4 to 10 000, 2 to 12 000 (walls felt weak at 1 250). Towers and the 7 bridges unchanged. Table of correspondence: `final_mod/db/battlefield_buildings_tables/proposition_points_de_vie_31dec.csv`.
- Old packs moved to `Total War Attila/_to_delete` (`*_avant_tours_gate_31dec.pack`, `*_avant_points_de_vie_31dec.pack`).

## 27. Terre-plein ramp wound upside down, 31 December 2026

- Video of the author: soldiers in the falling pose on the ramp of the terre-plein.
- 109 techs of `final_mod` read, 1 600 platform polygons: 56 wound against their stored normal on the two terre-plein pieces (ramp, states 0 and 1), 48 more on 6 corners and joiners (destroyed state, and a few normal platforms at 0 degree). Vanilla towers, gates, walls and the small wall: 0.
- Fixed on the two terre-plein techs only (`_TEST_terreplein_rampe_sens_31dec`, then `final_mod` and both packs; old techs in `working_models/_to_delete/remplaces_31dec_terreplein_rampe_sens`, old packs `*_avant_terreplein_sens_31dec.pack`). Not yet seen in game.
