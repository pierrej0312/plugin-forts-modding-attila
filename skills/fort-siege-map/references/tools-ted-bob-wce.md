# TEd, BOB, WCE, packs, db tables and crash reports

This file describes how the three tools behave on the author's PC (what each reads and writes, where, how they fail and the workarounds found), how the packs and db tables are laid out, and how the crashes were read. It comes from the re-reading of the working session of 15 to 24 December 2026 on the MK1212 Jerusalem map. Every statement ends with its evidence: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in the editor (TEd or WCE) or on a render; `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself, read in its source; `[measured]` read in files; `[hypothesis]` deduction, not tested; `[author's decision]`; `[working rule]` a rule of method kept during the session, not a fact about the game; `[open]` not known.

## 1. TEd

### What TEd reads

- TEd displays and places a building from `assembly_kit\working_data\RigidModels\Buildings\<key>`; the game reads only packs. [measured]
- A building can be fully usable in TEd and have none of its files in any pack: `crusader_jerusalem_arcade-big-2` had its db rows, and its 5 files only in `working_data`. The game then crashed at loading while looking for its tech. Of the 400 building keys of the BOB-compiled map it was the only one without a tech in the loaded packs. So "it shows in TEd" proves nothing about the packs. [measured]
- After the files of that building were added to the packs, the crash moved on to a later step. [in game]
- A new building key shows in TEd only after the packs are rebuilt and TEd is closed and reopened; the game must be restarted too before a test. This is a working instruction, not isolated by a test. [hypothesis]
- A building with no tech file cannot be placed nor walked in TEd; this is the reason given for keeping the 9 unfinished buildings (7 angled walls, 2 stepped bastions) out of `final_mod`. Asserted, not tested. [hypothesis]
- In TEd the camera collides with the terrain only. [code]

### The map file `tile.ted`

- The raw map is `raw_data\terrain\tiles\battle\assembly_kit\<map>\<size>\tile.ted`. Each building is a `BUILDING_INSTANCE` with `key`, `position="vector(x, height, z)"` and `orientation="euler(...)"` in radians (4.712389 = 270 degrees). [measured]
- What the TEd panel calls "Y" is the z of the file, and what it calls "Z" is the height. [measured]
- Placement tables are given in the order x, z, y, r. [author's decision]
- Quick check of a rotation: on the author's map a vanilla wall at 90 degrees has its outer face to the west, a wall at 270 degrees has it to the east. Deduced on 16-18 December from his placed walls, not tested in TEd at that date. [hypothesis]
- The yaw turns a model point (x, z) into (x cos + z sin, -x sin + z cos) ("also the usual Direct3D convention"). First deduced with the reading above, then measured later in the session on 51 pairs of kit buildings joined by their platforms (27 without it); the tile frame has z reversed (see SKILL.md, section 1). [measured]
- A wall instance in TEd carries the settings `dockable`, `ai_breachable` and `weak_wall`. [measured]

### Layers

- A layer set to "Don't Export" disappears from the compiled building list: in WCE's export (checked in `wce_tiles.pack`) and in BOB's pack when it is set in TEd (checked in `jerusalem.pack`: the kit walls were gone). This makes "Don't Export" a bisection tool. [measured]
- Before using it, list every layer that holds the pieces: the kit and citadel pieces sat in 3 layers (`walls`, `walls > citadelle`, `Buildings > citadelle`), but the `straight_narrow` instances sat in another layer and stayed in the export. [measured]
- A layer hidden in TEd but set to "Export" is still checked by WCE (see section 3). Whether TEd sends a hidden layer set to "Export" to the game is not known; leaving such a layer in "Export" under the citadel was judged risky. [open]
- A helper layer that must not count is set to "Don't Export" or deleted (case met: `walls/citadelle/helper`, the author's old template of vanilla walls under the citadel). [measured]

### "Save As Battlefield"

- TEd "Save As Battlefield" forces the tile variation `battlefield` and surrounds the tile with other tiles. [code]
- Tile counts read in the packs: the Acre battle has 239 tiles; Jerusalem compiled by BOB is the tile plus 25 desert-mountain tiles. [measured]
- The mountains seen around the playable tile at loading are those 25 desert-mountain tiles that TEd places around it; this is normal, not a defect of the map. The look was seen in game; the explanation was stated without a measurement. [hypothesis]
- A TEd save can rewrite the building list and the outlines without rewriting the height map, the terrain mesh nor the pack (case of 22 December, read on the file dates). [measured]
- An export from 3ds Max writes only the raw `.CS2`; until BOB has run, the files in `working_data` keep their old date. [measured]

## 2. BOB

### Files, logs, speed

- `assembly_kit\binaries` holds only the BOB executable, its libraries and three logs: `bob.log`, `bob_error.log`, `bob_warnings.log`. There is no `.xml`, `.ini` or `.cfg` for BOB; `docudemon.txt` lists game and TEd settings only. No BOB configuration file was found to edit. [measured]
- The conversions themselves are fast: in `bob.log`, 18 texture conversions took 0.16 to 0.67 s each (4.7 s in all). The slowness is at opening or before the conversions. [measured]
- Suspected cause of the slowness, without proof: BOB walks the whole `raw_data` tree (24 060 files) at each start. [hypothesis]
- BOB can stop half-way with no error and no warning: one run announced 83 actions and did 36 (the dirt masks up to `straight_stairs_door`); the log simply stops and none of the expected `.dds` was in `working_data`. The next run did 83 of 83 in 11 minutes (17:17 to 17:28). An empty `bob_error.log` does not catch this. [measured]
- Check after each compile: the number of actions done against the number announced in `bob.log`, and the presence of every expected `.dds` in `working_data\RigidModels\Buildings\Textures`. [measured]

### BOB and the Assembly Kit db: "height map mesh" buildings

- BOB reads `raw_data/db/battlefield_buildings.xml` of the Assembly Kit: a change of that file, followed by closing and reopening TEd, changed what BOB did. [measured]
- For every building whose row in that file has `height_map_mesh` = 1 (bridges, grounds, display walls, swamps), BOB reads a `.cs2` under `raw_data/art` of the Assembly Kit. [measured]
- If that `.cs2` is missing, "save as battlefield" ends with `Height map mesh file '...bridge_stone_1.cs2' is missing` then `Conversion of terrain tile failed` in `binaries/bob_error.log`. BOB stops at the FIRST missing file, so the others stay hidden behind it. [measured]
- The `custom_protection_map` message just before that error is only an info. [measured]
- On the author's kit 4 vanilla keys used on the map had no raw `.cs2`: `bridge_stone_1` (5 instances), `global_swamp_1` (4), `sassanid_fort_straight_display` (48), `sassanid_fort_corner_display` (11). `raw_data\art` holds only three sub-folders and has no `global/bridges` folder; the kit is probably incomplete. [measured]
- A vanilla building that shows in TEd and in battle has its compiled models, tech and db rows in `models2.pack`; BOB needs its SOURCE `.cs2`, which exists only in the Assembly Kit and can be missing there. Seeing a building in TEd does not mean BOB can compile the map that holds it. [measured]
- The WCE doc says the Attila kit normally ships a copy of `bridge_stone_1.cs2`. A Steam file check of the Assembly Kit could restore it but may overwrite the author's edited kit files; never tried. [open]
- Workaround of 21 December that let BOB compile: `height_map_mesh` set from 1 to 0 for the 4 keys in `raw_data/db/battlefield_buildings.xml` (original kept as `battlefield_buildings.xml.avant_21dec`), then TEd closed and reopened. BOB then generated the map with an empty error log. This was a BOB run seen by the author, not an in-game observation. [measured]
- Expected side effect of the workaround, not checked: the ground is not flattened under those 68 buildings. [hypothesis]
- Consequence for the vanilla stone bridge: since 21 December `bridge_stone_1` is no longer stamped into the relief of maps compiled with this kit. The invisible ground is not raised: units walked on the terrain under the deck (8.4 to 12.7 m under it on the three bridges), sank into the deck and could not reach a high end. The gaps are measured in files; the sinking and the failure to cross near the citadel were seen in game. [in game]
- The causal chain (value at 0, no stamping, nobody walks on the bridge) is a deduction from three facts that fit together: the kit xml, the vanilla tech without platform, and what was seen. [hypothesis]
- The value cannot go back to 1 while the raw `.cs2` is missing, or BOB fails again. [hypothesis]
- Ways out named for the vanilla stone bridge: have Steam verify the Assembly Kit files (risk of overwriting the author's changes), sculpt the terrain under the bridge, or build our own bridge. [hypothesis]
- Untested hypothesis taken from the WCE doc: BOB takes height-map-mesh buildings from ALL layers, so "Don't Export" would probably not avoid the missing-`.cs2` error. [hypothesis]
- BOB applies the rotation of the building when it stamps the relief (stated, then "not verified"). [hypothesis]

### Where BOB writes the map pack

- BOB writes a mod-type pack in `assembly_kit\retail\data\<name>.pack`, where `<name>` is the name under which TEd saved the battlefield (first `8x8.pack`, 29.8 MB, then `jerusalem.pack`). The battle shows as "Jerusalem" in custom battles, siege, 1 v 1. [measured]
- The test pack is a plain copy of that pack into the game's `data`. A previous test pack still ticked in the launcher, or `wce_tiles.pack`, must be unticked so that two versions of the map are not mixed. [measured]

### BOB and hard outlines

- BOB produces the no-go ring from the hard object: after the author removed `piece01_destruct01_hard01` in 3ds Max and recompiled, the compiled tech of the two market domes had neither hard line nor no-go ring, only the collision and the model. When a tech is patched by hand instead, both the hard line and the no-go ring must be removed. [measured]
- A raw `.CS2` exported from Max with objects `piece01_destruct01_hard01` and `piece01_destruct01_hard02` compiles to a tech with `hard01` only. Observed on two files; why BOB drops `hard02` was not read in BOB's code. [measured]
- The Max object names proposed for several outlines are `piece01_destruct01_outline01_hard` and `piece01_destruct01_outline02_hard` (this replaced a first, wrong advice to name them `hard01` and `hard02`). It is NOT verified that BOB accepts them at compile, nor what attribute value they need: the author's kit has no raw `.CS2` of a vanilla gate or aqueduct to compare. [open]
- A second outline added by hand in a compiled tech also needs its own no-go polygon, and is lost at each recompile. [measured]

### BOB and textures (what BOB itself does)

- BOB merges `_smoothness.tga` and `_metalness.tga` into one `<atlas>_material_map.dds` (line "Convert material map" in `bob.log`; names read in `BOB_Texture.AssemblyKit.dll`); no `.dds` named `_smoothness` or `_metalness` comes out. It also writes `_roughness.dds`: 6 `.dds` per atlas. [measured]
- No compiled model calls `material_map` or `roughness`, neither ours nor the author's house compiled by BOB: they call diffuse, normal, gloss_map and specular only. These two maps are therefore needed for BOB and are not copied to the pack (`final_mod`). This replaced an earlier statement that smoothness "serves nothing". [measured]
- In the sets that work (the author's stone, floor, wood, doors, breaks and rubble atlases, and the Christian atlases `walls`, `floors`, `foundation`, `details` used by his working house), `_smoothness` is pixel for pixel the same file as `_roughness`, not its inverse. Both follow the gloss_map (correlation 0.90 to 1.00) but much darker (mean 10 to 31 against 84 to 145). [measured]
- What BOB expects exactly in smoothness and roughness is not known; since no model calls the material_map, the effect in game "should be nil". [open]
- Two `_smoothness` maps were left at 1774 x 887 and 1254 x 1254 while the five other maps of the same atlases were 2048 x 1024 and 2048 x 2048. BOB combines smoothness with metalness; what it does with two different sizes is not known. [open]
- Rule applied since: every map of a set gets the same resize and the same seam correction, so that they stay aligned. [working rule]
- On 17 December BOB compiled the dirt masks from the `.tga` (the 83 actions included them). Compared with the `.dds` made by script, BOB's had the same size (2048 x 1024), the same format (DXT5) and the same orientation (correlation 0.998 to 0.999, no flipped mask); 37 masks of `final_mod` were replaced by BOB's. [measured]
- The dirt map source must be named exactly `<name>_dirtmap.tga` for BOB and comes out as `<name>_dirtmap.dds`; the models call `jerusalem_fort_dirtmap.dds` (7 165 references) with no suffix. With `_diffuse` in the name the models do not find it. [measured]
- BOB compiled the stone diffuse in DXT1, without alpha (read in the header of the `.dds`); the transparent gaps between the corner-chain blocks came out black on 16 citadel models. Read the header of every compiled `.dds`. [measured]

## 3. WCE

### What WCE reads

- WCE reads a building's logic with rpfm at one fixed path: `rigidmodels/buildings/<key>/<key>_tech.cs2.parsed`. It finds the platforms of a building only if it finds that file. [WCE]
- The platforms WCE uses are those of the displayed state, and a `[0,1,0]` (ground) platform is kept by the wall check. [WCE]
- rpfm, the library WCE reads tech files with, accepts only pipe types 1, 2, 3, 8, 9, 10, 11, 13, 14, 30, 32 to 35 and 38, and EF line types 0 to 27. A tech outside these values cannot be read by WCE. Read in the rpfm source on the author's PC, nothing executed. [WCE]
- All the kit and citadel tech files passed those limits. [measured]
- WCE reads the category of a building from the Assembly Kit `raw_data/db/battlefield_buildings.xml` (and `TWaD_battlefield_buildings.xml`, read before the packs), and otherwise from the packs, for which it needs the rpfm schema of Attila. Keys of a mod are not in the Assembly Kit XML, so their category comes from the pack table. [WCE]
- A key for which WCE finds no category is never checked and gets no line at all. [WCE]
- WCE reads the packs, and so the db tables, when it starts: after any pack change it must be closed and reopened. [WCE]
- The mod order of WCE is in `%LOCALAPPDATA%\wce\config\settings.toml`; the first mod listed wins (`wce_vfs/src/lib.rs`). [WCE]
- The WCE log is `%LOCALAPPDATA%\wce\data\last_run.log`; it lists which buildings the platform check talked about. [WCE]
- Use of the log as a diagnosis: the author's log of 18:40 named only the vanilla walls of the map (`sassanid_fort`, `persian_fort`), never the kit's buildings, which showed that WCE was not checking them. [measured]
- The WCE project (`wce\data\projects\...\tile.wce`) and TEd's `tile.ted` are two separate copies of the map: a building deleted in WCE is still in the map BOB compiles (two arcades deleted in WCE the evening before were still in the TEd version). [measured]

### The platform check ("Problems")

- WCE runs the platform check by itself when a map opens and counts the problems in the status bar. The "Problems" section of the map panel has a "Check" button to run it again and a box "show platform edges", ticked by default and shown only when there are edges to draw. The list gives, for each orange gap, the two buildings and the distance. [WCE]
- WCE draws an orange `WallGap` when two edges face each other within 0.75 m in plan and 1 m in height, over at least 0.5 m, with no joint. [WCE]
- WCE does not report a gap under 3 cm (`WALL_FINE`), because some working vanilla maps have 1 to 2 cm. [WCE]
- Consequence: two aligned edges at 0 cm that do not have the same two corners get neither a blue line nor an orange one, and are still not linked. "No orange" does not prove a joint; only a blue line does. [WCE]
- Case seen by the author in WCE: no line of either colour at the gatehouse against the kit walls; `p1`-`t2` was not reported either. [seen in TEd]
- "No line on the gatehouse" was first judged normal (the model is slightly larger than the walls); this was withdrawn on 20 December: it is not normal, it means "not linked". [WCE]
- WCE also checks hidden layers: 63 of the 70 platform problems came from the layer `walls/citadelle/helper`, hidden in TEd but set to "Export". [measured]
- First sighting, 19 December (one day before the gatehouse case): the vanilla walls showed a blue line, the kit walls none at all, the citadel models blue lines and also orange ones. [seen in TEd]
- The first answer given that day (blue = docking lines or passages, orange = arrow emitter directions, to be cured by filling the empty db lists) was a guess and is contradicted by the meaning read in WCE: blue = two platform edges linked, orange = a gap. Whether blue lines appeared on the kit walls after the lists were filled is not reported. [hypothesis]

### The WCE export

- The WCE export took the tile variation `medium` and made a one-tile battle with nothing around. Its pack is `data\wce_tiles.pack`, the custom battle is `wce_jerusalem`. [measured]
- The WCE doc says single-tile exports worked on other tiles. [WCE]
- WCE compiles even when a height-map-mesh `.cs2` is missing: it notes the key and keeps the terrain as it is under the building. [WCE]
- Every export of the night of 20 to 21 December (WCE "Launch in game", WCE "Export > To mod pack", even with the terrain only, and the first BOB pack) contained the same malformed `deployment_areas.xml`, and the crash reports show the game reading that file. This explains why nothing that was removed changed anything. [measured]
- The WCE export was not retested after the zones were fixed, so "the WCE export crashes on this map" is not established. [hypothesis]
- WCE refused one launch because a movie-type pack and a mod-type pack with the same content were both loaded (see section 4). [WCE]
- When the game dies on a C++ `std::bad_alloc`, WCE logs "exit code 3". [measured]
- WCE has "Tile > Generate SiegeAI"; its value on this map and how to bring its result back into TEd are unknown. [open]

## 4. Packs

- The author's two packs are `PFH4`. The index is one record per file (size, then the name ended by a zero byte), and the names are sorted without regard to case. [measured]
- A movie-type pack in `data` is loaded whatever the mod list: `crusader_models.pack` (movie) and `crusader_models_mod.pack` (mod, same content) were loaded together. [code]
- The WCE doc describes a crash at the end of loading caused by a movie pack of buildings left in `data` ("known signature"). [code]
- On this map the movie pack was NOT the cause: Acre loads with the same mods and the movie pack present. [in game]
- The game reads from a pack only the files the battle needs (vanilla `tiles4.pack` is 3.5 GB in a process limited to 4 GB). Splitting a mod into several packs therefore changes nothing; only smaller textures, fewer different buildings on the map or shared textures lower the load. The pack sizes are measured; the loading claim is a deduction. [hypothesis]
- `used_mods.txt` in the game folder tells which mods the last launch really loaded (one launch had not loaded `wce_tiles.pack` at all). [measured]
- With two packs holding a file at the same path only one is read; in WCE the first listed mod wins. [WCE]
- In game the same conflict may hide the db rows (categories, hit points, EF and docking lists) depending on which pack wins: not verified. Which copy of a duplicated model file the game loads was not known either. [open]
- Standing rule written on 19-20 December (the assistant's, recorded in the project doc): before each pack, search the other packs of `data` for the same db path. [working rule]
- `test_white.dds` is a real file in `models2.pack` (`rigidmodels\buildings\textures\`). `test_mask.dds` and `test_gray.dds` are in none of the base packs (`models`, `models2`, `models3`, `data`, `boot`, `charlemagne`, `slavs`, `blood`) at that path; on the author's PC they were found only in the packs of other mods (only ship versions exist in his `crusader_models.pack`). [measured]
- Vanilla building models still reference them 31 645 times (`test_mask`) and 7 466 times (`test_gray`) in `models2.pack`; the author's pack references them 472 and 95 times and his house `hezekiah_house01` works in game. The game does without the two files; no custom version is needed. [measured]
- They were nevertheless written into both packs (16 x 16, grey 128 in DXT1 for `test_gray`, red with alpha 1/255 in DXT5 for `test_mask`, "the same values as in those mods"), although leaving them out had been recommended. What the game expects inside them, and how it would use a custom file, is not known. [open]

## 5. db tables

- `crusader_battlefield_buildings` is table version 19, with 20 fields, the same format as the game's `battlefield_buildings`; `crusader_models_building` is version 3 (RPFM schema `schema_att.ron`). Re-read with the RPFM schema of Attila, the tables give the right numbers of rows. [measured]
- The author's 194 existing rows of `models_building` all had empty EF and docking lists (read on 16-18 December). [measured]
- In vanilla, 764 tech files of 766 have the same EF lines as their `models_building` row: either the same lines on both sides, or none on either. [measured]
- A real fort wall has its EF lines in the db: 125 for `eastern_fort_straight`. [measured]
- Docking lines by category, among the vanilla rows that have EF lines: rows WITHOUT a docking line are 0 of 10 gates, 4 of 87 fort walls, 9 of 22 unbreachable fort walls, 10 of 24 towers. Unbreachable walls and towers can do without in vanilla; gates cannot. [measured]
- In the kit (rows read on 21 December): every straight wall has a docking line over its whole length (20 m); the ground-level wall had it at the foot of the talus (z -2.1) at that date, and since 22 December it is on the wall face (z 0; x -20 on the corner), 0.5 m from the walk; the corner has one per face; the decorative narrow wall has none; towers and the unbreachable citadel walls have none; `citadelle_m10b` (`fort_wall`, destructible) has none. [measured]
- The map loaded with these rows as they are, after a docking line was added to the 4 gates only (the author judged that the others did not specifically need one). [in game]
- The crash report did not name the faulty piece: that it was a gate is a deduction from the vanilla table, confirmed afterwards by the loading. The exact condition that makes a piece pass through the code that reads the first docking line is unknown. [open]
- When an EF line is moved in a tech, its coordinates must be updated in the db list too. Case: on `citadelle_m10b` two EF lines of the end piece (0.5 m long) overhang the edge of their platform by 0.4 m on the joint side; their start is on the right platform and the rest lies over the neighbour's. This is not "a line without a platform". [measured]
- For that case, no platform is added on a shared edge (it would overlap the neighbour's and break the shared edge): the line is corrected, not the platform. [author's decision]
- Check pitfall: `ef_parents.py` tests the MIDDLE of the line, which falls 8 to 15 cm beyond the edge, and reported these `m10b` lines wrongly. [measured]
- The db category `bridge` alone makes a building a bridge for the game; it gives the 1.0 m tolerance between the ground and the platform (also given to `fort_wall` and `unbreachable_fort_wall`; 0.1 m for the other categories, see engine-facts.md) and a reduced path cost. [code]
- Vanilla `stairs_30m` is in db category `ground_platform`. [measured]
- The 9 kit towers have `gun_type` `att_tower_stone` and category `fort_tower`, like the 28 vanilla stone towers. [measured]
- A key with db rows but no files crashes the loading (see section 1): on 15-18 December the rows of the 9 unfinished buildings were taken out for that reason. [measured]

## 6. Crashes and crash reports

### How to read a report

- File names found by scanning the stack memory of a dump are noise: the same last file (`..._gateway_display_piece03_destruct01_gate_open.meta`) appeared in five reports and that building was innocent. Five suspects were accused that way. [measured]
- What worked: take the registers of the EXCEPTION thread context of the `.mdmp` and read what they point to. In order of the crashes met, they pointed to the text of `deployment_areas.xml`, then to `..._arcade-big-2_tech.cs2.parsed`, then to two `EFline_piece01_destruct01_line0x` names, then to an address inside the garrison-placement function documented by WCE. [measured]
- A name counts as evidence only if it comes from the exact context of the crash. [working rule]
- Causes hide one another: a fix can only be judged once the earlier crash is gone. [measured]
- Method kept: first the control test on a map that works (Acre) with the same mods, then bisect. [working rule]
- A crash in the middle of a battle may leave no crash report: when the game crashed as the ram broke the gate (23 December), it left no crash file that could be read; the cause had to be found by comparing with what worked before. [measured]

### Memory and "runtime error"

- `Attila.exe` has the large-address flag: 4 GB at most. [measured]
- The "runtime error" the author sees is a C++ `std::bad_alloc`. [measured]
- It persisted unchanged after 1.3 GB of textures were removed, so here it did not mean "memory full". [in game]
- Whether the in-game texture-quality setting reduces what is loaded was asked and never answered. [open]

### Causes met, in the order they were read

- The crashes of the night of 20 to 21 December are explained by the malformed deployment zones (see `terrain-zones-ai.md`, section 5), not by the WCE export itself. [hypothesis]
- The crash on the two `EFline_piece01_destruct01_line0x` names (01:43, 21 December) was not explained when it was read. Later on 21 December EF lines whose `parent` index was not the platform that carries them were found on three pieces and corrected (see SKILL.md, section 6, cause 3). That this was the cause of that very crash is not stated in the re-read material. [hypothesis]
- With a fort perimeter, 0 siege-AI nodes and 6 orphan links, the map loaded fully and the game crashed in the function WCE describes as the placement of the defender's garrison in the city; after the author added nodes (17 nodes, 31 links) the map still crashed, and that remaining cause was not found at that point (see `terrain-zones-ai.md`, section 7). The map loaded later on 21 December, once the EF `parent` indices were corrected and a docking line was added to the 4 gates (section 5). [measured]

### How much can a map hold (29 Dec 2026)

- No count limit of BOB is known: its only refusals met came from a missing height-map `.cs2`. Beyond the vanilla maxima nothing is verified. [measured on the 1 291 vanilla tiles of `tiles*.pack`: at most 31 997 prop markers, 1.93 MB of building list, 6.0 MB of tree lists, 52.6 MB per tile folder]
- The known limit of the game is memory (4 GB process). What costs is each DIFFERENT model with its own textures; copies of a model already on the map, cliffs, rocks, decals and vegetation cost almost nothing. Reusable house modules on shared atlases are the cheap way to fill quarters.
- Frame rate was never measured.
- `checks/map_budget.py` reads only textures it finds by name in the packs of `data`; a texture referenced under another path is not counted.
