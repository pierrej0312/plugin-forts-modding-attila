# Open questions and untested hypotheses

This file lists every open question and every untested hypothesis left by the working session, on the map side and on the asset side, grouped by topic, with what would settle each one when the session said so. It comes from the re-reading of the working session of 15 to 24 December 2026 on the MK1212 Jerusalem map. Every statement ends with its evidence: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in the editor or on a render; `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself, read in its source; `[measured]` read in files; `[hypothesis]` deduction, not tested; `[author's decision]`; `[open]` not known. Here almost every line is `[open]` or `[hypothesis]`; a fact quoted inside a line keeps the level given in the two other reference files.

The questions of the first weeks of the work (22 November to 15 December 2026, asset side and campaign tile), each marked open, answered later or in conflict, are in `fort-asset/references/open-questions-22-nov-15-dec-2026.md`.

## A. Map side

### A1. TEd and layers

- Does TEd send to the game a layer that is hidden but set to "Export"? WCE does check such layers. [open]
- Rotation sense "90 degrees = outer face west, 270 = east": deduced from the author's placed walls on 16-18 December, not tested in TEd at that date. (The yaw formula deduced with it was measured later on 51 pairs of joined kit buildings: SKILL.md, section 1.) [hypothesis]
- Is the `add_polygon` property of a deployment group the TEd button that adds a polygon to an existing zone? Presumed, not verified. [hypothesis]
- A building with no tech file cannot be placed nor walked in TEd: asserted, not tested. [hypothesis]
- A new key shows in TEd only after the packs are rebuilt and TEd restarted: working instruction, not isolated. [hypothesis]
- The mountains around the tile at loading come from the 25 tiles TEd adds: stated without a measurement. [hypothesis]
- No TEd command is known that lowers the tile's `min_height` and shifts every placed object by the same value. [open]

### A2. BOB and the Assembly Kit

- Is the author's Assembly Kit incomplete? The WCE doc says the kit normally ships `bridge_stone_1.cs2`; his has no `global/bridges` folder. A Steam file check of the kit could restore it, at the risk of overwriting his edited kit files. Never tried. [open]
- Side effect of `height_map_mesh` = 0 on the 4 vanilla keys: the ground would not be flattened under those 68 buildings. Not checked. [hypothesis]
- Are the 4 `height_map_mesh` values still at 0 in `raw_data/db/battlefield_buildings.xml`? The original is kept as `battlefield_buildings.xml.avant_21dec`; no restoration was reported. [open]
- Does BOB take height-map-mesh buildings from ALL layers, so that "Don't Export" would not avoid the missing-`.cs2` error? Taken from the WCE doc, not tested. [hypothesis]
- Why is BOB slow to start? Hypothesis without proof: it walks the whole `raw_data` tree (24 060 files) at each start. [hypothesis]
- Does BOB accept the Max object names `piece01_destruct01_outline01_hard` / `..._outline02_hard`, and what attribute value do they need? Settled by: the author recompiles a piece named that way and the compiled tech is read. [open]
- Why does BOB drop `hard02`? Observed on two files, not read in BOB's code. [open]
- How does BOB handle a tile edge at about -150 m when the surrounding mountain tiles start from 0? No vanilla tile goes below -69 m. The WCE doc says that the export brings the tile's own relief back to 0 over the last 64 m of each land edge, on top of the low-frequency relief (`campaign-tile.md`, section 7) `[doc]`. [open]
- Does BOB trace only the outer contour of a no-go area and ignore its holes? Reading of the WCE doc, not a test. [hypothesis]
- Does BOB stamp correctly a height-map mesh that is tilted in TEd? "BOB applies the rotation of the building" was stated, then "not verified". [open]

### A3. WCE

- Does the WCE export ("Launch in game", "Export > To mod pack") work on this map? Every export of the night of 20 to 21 December carried the malformed deployment zones. Settled by: one WCE export retested now that the zones are fixed. [open]
- What is "Tile > Generate SiegeAI" worth on this map, and how is its result brought back into TEd? It creates the street graph, wall edges, perimeter, deployment zones, `EFP_LOW_WALL` zones on the ramparts and separators; not tested in game by its authors `[doc]`. [open]

### A4. Packs, db and loading

- With the same db path in two packs, which rows does the game read? In WCE the first listed mod wins; in game it is not verified. [open]
- Which copy of a duplicated model file (movie pack and mod pack with the same content) does the game load? [open]
- Does the in-game texture-quality setting reduce what is loaded in memory? Asked, never answered. [open]
- "The game reads from a pack only the files the battle needs, so splitting a mod into packs changes nothing": deduction from pack sizes. [hypothesis]
- Were the original (not halved) textures restored once the real cause of the crashes was found? The assistant had offered it; the author disliked the reduction. Not reported. [open]
- Two textures cited by `arcade-big-2` (`crusader_castle_gloss_map.dds`, `test_white.dds`) are absent from the crusader packs and "should not block the loading". [hypothesis]
- What exact condition makes a piece pass through the code that reads the first docking line (the crash fixed by giving a docking line to the 4 gates)? [open]
- Do siege towers and ladders use the `EFLines` / `DockingLines` of the db row in game? The WCE documentation says that ladders and siege towers hook onto the docking line `[code]`, the tutorial of Mr.Jox adds the ram `[doc]`; the db row itself was not isolated by a test. [open]
- Is removing the db lists of a wall enough for the AI to ignore it while its tech keeps its platform and EF lines? [open]
- What does the game expect inside `test_mask.dds` and `test_gray.dds`, and how would it use a custom file if it found one? Linked decision left to the author: keep the two files in the packs (they were written there) or leave them out (recommended, since the game does without them). [open]
- What do TEd and the game do with a placed instance whose building was taken out of the packs? [open]
- Does the order of the EF list in the `models_building` row matter? The list rebuilt from the tech is the same set as the vanilla one, in another order. [open]
- "55 EF lines" (tech of the straight wall, read on 19 December) against 63 for the intact state in the vanilla row: to recount per piece. [open]

### A5. Crashes

- The crash of 01:43 on 21 December, whose registers pointed to two `EFline_piece01_destruct01_line0x` names: not explained when it was read; EF lines with a wrong `parent` index were then found on three pieces and corrected (SKILL.md, section 6, cause 3). That this was the cause of that very crash is not stated in the re-read material. [hypothesis]
- The crash that remained after the author added siege-AI nodes (17 nodes, 31 links) is no longer open: the map loaded later on 21 December, once the EF `parent` indices were corrected and a docking line was added to the 4 gates. Which fix removed which crash is not stated in the re-read material. [in game]
- The link between "0 nodes, 6 orphan links" and the crash in the garrison-placement function is a deduction. [hypothesis]
- Why two hard outlines coincident within 1 mm crash when a gate breaks: "degenerate geometry for the path computation the game redoes around the gate". Not proven. [hypothesis]
- Do decimal coordinates or an angle that is not a multiple of 45 degrees crash a GATE? The only counter-example (`m6b`, decimals, exactly 90 degrees, breached without crash) is a wall, not a gate. [open]

### A6. Terrain, go / no-go, relief

- Does a NOGO region that runs along a rampart and covers the foot of the walls stop units from reaching them? Settled by: a check in TEd where the problem persists. [hypothesis]
- Did the defender's units spawn in the valley BECAUSE their deployment zone lay entirely on no-go terrain? The symptom was seen in game, the cause is a deduction. [hypothesis]
- Is the go zone mandatory on a relief bridge? The barred feet without go zone are measured in `terrain_outlines.xml`, never seen in game. Settled by: testing the same map with and without the go zone. [open]
- Does widening the go zone by a few metres on each side of a bridge give back the full width of the deck? To verify at the next generation. [hypothesis]
- Do the 16.5 m free corridor (citadel bridges, 23 December) and the 8 m corridor on a 16 m deck (test bridge, 22 December) measure the same thing? [open]
- What does the raised terrain look like on the flanks and under the arches of a relief bridge, and what shape does CA give its own mesh there? Settled by: looking at the test bridge in game. [open]
- "The stamp is added under the model; units walk on terrain raised to 5 cm under the deck": deduction. [hypothesis]
- Can a narrow or steep stair be stamped in the relief (2 m mesh, about 4 m eaten on each side, 30 degree limit against stairs measured at 30.2 to 34.8 degrees on the kit walls and 36.0 to 39.5 on `e1`, `e2` and `gate_elbow`, installed tech files, 24 December)? Probably not; never tried. [hypothesis]
- "A go zone does not lift the hard outline of a building": nothing read says it does; not tested. [hypothesis]
- A building tilted in TEd (a flat bridge at 15 degrees, a ramp 5 degrees off, a bridge module given an extra tilt or rotation): does the game follow the tilt? Never verified; a platform bridge tilted in TEd was never tested either. [open]
- The terrain must be flat under the whole citadel (one height, 230): written before any test in TEd. [hypothesis]
- The TEd terrain must be raised to about 10.7 m under the end of the court ramp of the ground-level wall: not tested in TEd. [hypothesis]
- The destroyed scree of the ground-level wall floats or is buried on an outside slope other than -6 m at 15 m: nothing tested in game. [hypothesis]
- Should the masonry of court stairs and ramps continue below z 0 (the author's suggestion, for the look on uneven ground)? Not recorded as a decision. [open]
- "The gate is in the air for the game" as the reading of units not reaching the high end of the unstamped vanilla bridge. [hypothesis]

### A7. Lite Building zone and blocking walls

- Does a lite building really lose its logic? Not read in the game's code; it fits the three symptoms. [hypothesis]
- Why did towers and gates still accept troops when lite? [open]
- What sets the internal marker without which a fort wall does not block passage (read by disassembly), and is it linked to "lite"? [open]
- Was the Lite Building zone of Jerusalem (482 ha) inherited from the Acre map (214 ha)? Probable. [hypothesis]

### A8. Wall zones, perimeter, firing lines

- Does the game disable a whole `EFP_HIGH_WALL` zone as soon as it overlaps another, or only the common part? The elbow piece, in one zone only, was counted among the walls that lost their lines. [open]
- Does a walkway partly outside every zone lose its firing lines? Five buildings were in that case while the author reported the lines working in battle, without checking them one by one. [open]
- Why do ground-level walls have no firing lines during deployment and accept units once the battle starts? Cause not looked for. The only lead, not retained as a cause: the ground-level wall at TEd (470 ; 1030) straddles an empty gap between two zones. [open]
- Two questions put to the author on that defect and left unanswered: does it touch every ground-level wall or only some; is the unit refused (red cross) or placed in free formation during deployment? [open]
- Does the fort perimeter cut firing lines of a piece left outside it? The game uses the perimeter for each unit, but its own effect is not isolated (it was changed together with the zones). [open]

### A9. Capture points and towers

- Do towers fire once each is linked to a `capture_point_tower_only` through its `capture_location` property? The code that decides the firing was not read. Settled by: linking the towers in TEd and testing. [hypothesis]

### A10. Deployment, AI, team size

- Meaning of `team_size_1` / `team_size_2` (maximum number of armies per side in custom battle): deduced from the field name. [hypothesis]
- With one `EDZT_4V4` zone per side, do several armies share it? Stated without a test. [hypothesis]
- How does the game choose the number of ranks of an AI army (why three lines)? Not read. [open]
- How is the defending garrison placed? Not decoded. [open]
- Does the map's hint file really hold one polyline only (the perimeter) and no approach or deployment line? Partial reading; to confirm in TEd. [hypothesis]
- Was the AI attacking or defending when the author saw it in 3 lines? Not answered. [open]
- Would the AI pick a narrow dead-end wall (platform, EF lines, `fort_wall`, docking line) for ladders or a siege tower? Not verified in game. [hypothesis]
- `straight_narrow` is still category `fort_wall` with platforms and collision, without EF lines: neither a vanilla display wall (other category) nor a real wall. Open point; the complete option named is category `generic`. [open]
- Do vanilla siege towers dock on a walkway at 16.8 m (`m10`) instead of 15 m? The game's assets are named `siege_tower_15m_*`. [open]

### A11. Gates, ram, tunnels

- How much room does a ram need to pivot in front of a gate? Unknown; 9.7 m of free ground (passage 11.7 m from the returning wall) was not reported on. Settled by: the author watching the ram in game. [open]
- "A 12 m difference of level needs a ramp of about 50 m for the ram": deduction. [hypothesis]
- Does the game accept a gate without a leaves piece (category `gate`, as `citadelle_p1`)? No in-game result on `p1`. Declaring a tunnel block as such a gate would make it stop being an indestructible wall for the game. [open]
- `ground_ad` across a passage: on a block of a wall category it "probably amounts to drawing a wall across the passage" (the game inserts the wall lines of wall-category buildings into the walkable ground); a vanilla GATE has such a line. The WCE doc does not say precisely what the game does with these lines. [hypothesis]
- Is the `ground_ad` of the ground-level corner right as a 3-point polyline (-19.5 ; 20) -> (-19.5 ; 0.5) -> (0 ; 0.5)? The `ground_ad` of vanilla `eastern_fort_external_corner` was not read. Settled by: reading it. [open]
- Drawbridge (author, 24 Dec 2026): does the game accept the `gate_closed` hard line and collision mesh of the leaves piece away from the leaves, for instance at the outer end of a bridge? Never tried; test described in `fort-modelling-rules/references/doors.md`. [open]
- Does a gate clip whose bones turn about a horizontal axis (a deck that lifts) play like the vanilla leaves? The format is the same; never seen in game. [open]
- Can a surface be walkable only while a gate is open? Nothing in the vanilla gateway tech allows it (no platform on the leaves piece in either state). [hypothesis]

### A12. Hard outlines, collision, camera

- What stops the battle camera (collision, outline, something else)? The WCE doc only says it for TEd. It cannot be promised that the camera enters a dome once its outline or collision is removed. [open]
- "Arrows are stopped by the 3D collision, not by the hard outline; the collision is what projectiles hit, the outline what blocks units": asserted, no in-game observation and no source. [hypothesis]
- `rich_house16` was compiled without hard outline nor no-go ring: wanted or not? Units would walk through it. Question to the author, unanswered. [open]
- Copies of the vanilla rocks without hard outline as decor under a bridge: offered, not built, not tested. [hypothesis]

### A13. What needs a regeneration

- Does a changed tech (platforms, EF lines, pipes) in the models pack take effect on a map that was not recompiled? Working assumption "yes", never tested in isolation. Settled by: one pack-only change tested without any TEd save. [open]
- "A changed hard outline requires a regeneration": stated, not proven by a test. [hypothesis]

## B. Asset side

### B1. Stairs, teleports and ground platforms

- Door walls (small ramp + teleport door): is it the ramp or the entry at 7.5 m that blocks them? Settled by: placing a `straight_stairs_stone` (same stair, no teleport door) on flat ground with a go zone. The only one on the map, at TEd (265 ; 654), has its foot buried 1.2 to 2.9 m and proves nothing. The five other door walls of the city are left as they are until then. [open]
- Can ground platforms `[0,1,0]` above flat terrain be climbed? Units stand and line up on the ground-level walls but did not climb the `m6b` rubble ramp (0 to 15 m), both seen in game; whether the two are really "the same kind" of platform is the assistant's own reading. [open]
- By what rule does the game choose a tower door (teleport) over a walked stair? The WCE notes are silent on the cost of a pipe. The "shorter path" hypothesis was refuted in game: a unit standing at the stair foot still went to a tower. [open]
- Was the 3.5 m landing link what turned units away from the stair? Not shown: at 5.05 m they still go up by the towers, and walk DOWN the stair. [open]
- Do units cross the 0.3 m kerb of the ground-level wall through its 0.4 m sloped platform (15 to 14.7 m)? Not verified. [open]

### B2. Ground-level (terre-plein) wall

- Does the ground show the terrain painted in TEd once its vertex colour is (1, 1, 1) with alpha 0? The reading "vertex alpha = weight of the mesh's own texture against the terrain paint" is a hypothesis; the corrected version is not tested in TEd or in game. Settled by: looking at it in TEd. [hypothesis]
- Do the enemies climb the ladders now that the docking line is on the wall face (z 0, x -20 on the corner), 0.5 m from the walk? Before, siege towers docked but nobody climbed the ladders (seen in game); the cause retained, the line 2.6 m in front of the platform edge together with a wrong set of EF lines, is probable, not proven, and the result after the change was not reported. [open]
- Where was the 0.1 m docking distance of the vanilla small wall read (tech or db list)? Not said. [open]
- Because the face is battered, ladder feet will visually cross the bottom of the talus (up to 2 m): expected, not seen. [hypothesis]
- No dirt on a `terrain_blend` ground (material 86) "as in vanilla": stated without a measurement. [hypothesis]

### B3. Destruction

- Redone `m6b` breach ramp (a normal platform over a hard outline in the destroyed state): an experiment, with no vanilla precedent on walls (it leans on the vanilla wooden bridge); not retested. Fallback if it fails: the vanilla low heap crossed at ground level. [hypothesis]
- The full-height scree of the destroyed ground-level wall spreads sideways at 50 degrees and passes in front of the foot of the two intact neighbours: flagged to the author, not changed. [open]
- A destructible kit wall (`crusader_jerusalem_fort_straight_arches`) between `massif` (indestructible) and `m7` (destructible, 3 states, measured on 24 December): its bridging columns and destroyed states were not checked against those neighbours. [open]
- Walkway end pieces placed inside the tunnels of the Damascus gate were never tried in game. [open]
- Cut faces of a broken door (zone V4 and flat normal): the look in game is not known; the outcome of the fix was not read. [open]

### B4. Walls, bases and siege engines

- Citadel plinths advance up to 0.7 m more than the vanilla wall foot between 4 and 9 m of height: effect on ladders and siege towers not tested in game. [open]
- Gatehouse as a tower alone overlapping each neighbour by 1.35 m: not tested in game at that date. [open]
- Is the terrain at the foot of `m7` and `m6b` flat enough for a siege tower? [open]

### B5. Textures, BOB and dirt

- What does BOB expect in `_smoothness` and `_roughness` (identical files in the sets that work)? The effect in game "should be nil" since no model calls the material_map. [open]
- What does BOB do with maps of different sizes inside one set? [open]
- Does BOB read upside down a mask `.tga` written with ImageMagick `convert`? Verified for Blender only. [open]
- How does the game really blend the dirt map with the stone? Not verified. [open]
- Black spots on all the platforms: the floor gloss_map (large blurred blobs with almost white points) is the probable cause, not verified in game. Settled by: a uniform grey gloss as a test. [hypothesis]
- Black corner chains: the corrected atlas stays untested in game until the author compiles it with BOB. [open]
- Regular dark streaks under the cornice on the court side of the citadel, seen in TEd: they come from the dirt recipe itself; breaking them up needs a re-bake of the whole citadel. Left to the author's judgement. [open]
- Stair-stepped dirt stains on the walkway of the massif: gone on the renders after the re-bake, not checked again in TEd. [open]
- Does the dirt of a bridging column join the dirt of its wall? Said, not checked. [open]
- Dirt mask of a large custom piece (elbow piece 22.6 / 6.5 px/m against 33.6 / 9.2 on `e1`): are the streaks visibly blurrier in game, and does the piece need a larger mask? Nothing seen in game; its streaks were not matched with those of its neighbours (gateway, bastion). [open]
- Corner-chain overlays lifted by 13 cm on 2 % of the chains of `t1` at LOD 3: "not visible at 400 m" is a deduction. [hypothesis]
- 7 sliver triangles (0.3 m2) measure correct in the `.blend` and stretched in the exported `rigid_model_v2`: a rounding of the UVs at export is suspected, not verified. [hypothesis]
- Door atlas zone V2 must not show the braces, the bar and the cramps, which are 3D parts (the 4 cross rails are painted in V2): deduction from the model rules, not verified on a render. [hypothesis]
- Corner chain of the ground-level corner: the pass order is settled in `refait_corner_terreplein.sh` (`retarget_textures.py`, then `chaines_rmv2.py`, then `fixlod_rmv2.py`; see findings-december-2026.md, section 3). Still open: the chain was not looked at again after that order was applied. [open]
- Were the normal, gloss and specular of the door atlas redone from the new diffuse of 16 December? [open]
- Was the floor gloss `..._gloss_map_sans_taches.tga` compiled under the real gloss name, and do the black spots go? [open]

### B6. Bridges

- "A ground platform bordering the foot of a platform bridge gives the ground height at that foot": inferred by the WCE authors from a vanilla bridge that works (`bridge_wood_complete` on `river_crossing/2x2_riv_lb_br_road_bl_tr/aa`, feet about 2.3 units above the terrain), not read in the code; the kit's platform bridge that relied on it was refused in game on 22 December. [hypothesis]

### B7. After the tech review of lot v7 (5 Dec 2026) (restored in 0.9.3 from 0.7.9)

- Questions for the author: roof of `stairs_door_toit` without collision; damaged-state lines of the door walls (20 short lines, no rear-edge lines, vanilla has 3 + 3 long ones); platform front edge 0.1 m inside the parapet on the whole kit; two vanilla lines of the gateway joints that now face nothing. `tech_common.py` has since a function for the parapet (collision face moved from 0.6 to 0.5) and one for the rear lines of the damaged state: check the delivered files before asking again. [open]

### A12. Opened on 26 and 27 December 2026

- Why do rams struggle on the flat kit bridges? The author saw it; the free width measured between outlines is 16.2 m on the deck and at least 10.5 m up to 20 m beyond the ends, against a ram of 4.5 m radius. Candidates not tested: the deck is relief and not ordinary ground, the very slow turn of the ram at the entrance, a go zone narrower than the deck. Settle with a filmed test on a test map: ram alone over a flat bridge; then a kit gate 15 m beyond the bridge; then the gate at the end of the bridge. [open]
- Can a ram turn 90 degrees in a corridor, and how wide must it be? Not measured. Needed for a gate with leaves behind a bridge or inside a bent entrance (Krak des Chevaliers, Rhodes). [open]
- Does the game accept a teleport entering on a landing at 7.5 m? No vanilla file does it; test piece `crusader_jerusalem_fort_straight_stairs_door_test` installed, result not reported. [open]
- Is the EF line of action 22 the place of the defence engine? Read from which vanilla files carry it; kit solid bastion installed; not seen in game. [hypothesis]
- Is the null battle object of the deployment crash the fort built from `AIH_FORT_PERIMETER`? Deduced (the perimeter was the only AI hint missing, the settlement strength tooltip reads the same pointer); the crash stopped when the perimeter came back. [in game for the cure, deduction for the mechanism]
- Which of the two differences made the old stairs unusable: ground-flag platforms, or the open hard outline? Not isolated. [open]
- How does the AI attack a castle without a town, with two enceintes and one narrow way up (Krak)? Never tried. [open]

### A14. State on 28 December 2026

- (Answered the same evening: engines look at the relief only, see below.) Rams and siege towers on the flat kit bridge: still refused. Closed as causes [in game]: go zone width, docking (a plain move order is refused too), `collision_3d` of the db row (left at false on `crusader_jerusalem_fort_bridge_stone`, to restore or not: author's call). Next test agreed: remove the bridge, raise a terrain strip of the same size (TEd X 1042 to 1058, Y 992 to 1028, height 10.2) with the go zone kept; then 30 m wide without go zone. If engines cross the strip, the bridge building is the cause; if not, the site is. [open]
- Teleport entering on a landing: not used by units [in game]. Closed.
- Old stairs, ground flag or open outline: still not isolated, and a third condition is now known (foot on the piece end). [open for the first two]
- Why did a MAJOR capture point linked to buildings show no zone? Vanilla never does it; mechanism not read. [open]
- Are the three sub-millimetre offsets left on Jerusalem (0.0001 to 0.0012 in TEd units) harmless? Their joints are counted as joined and worked in game on 28 Dec. [in game for these three]
- Root cause of the averaged normals on big faces of destroyed states (`kit_plein`, `destr2` outputs): not found; `kit2/normcheck.py` detects, `kit2/aplat_rmv2.py` repairs. [open]

## C. Coverage of the re-reading

- The three stretches of 16 to 19 December first left out have been re-read since: door-leaf textures, an evening of commands without prose (floor gloss, door V4), packs, WCE lines and db lists. The first views of the kit in TEd are not in them, and the streak recipe is only listed there as still open.
- Outcomes started on 18 December: the floor gloss without bright blobs was sent as `jerusalem_fort_floor_atlas_gloss_map_sans_taches.tga` in `Textures\a_traiter\` (not said to be compiled); the install of the corrected leaf models (zone V4, flat normals) was run that evening, its result is not shown; the `m10b` mask transfer has no visible outcome. (The gate animations after the cut and the dirt matching are known: nothing had to be re-animated, and the matching was redone on 19 December.) [open]

### A15. After the four causeway tests of 28 December 2026

- Threshold of relief width for a ram: bracketed on 29 Dec between 10 m (refused) and 14 m (crossed) outline to outline; rule 22 m of flat. [in game]
- Does a bridge building on a widened relief let the ram cross? Yes: wide flat bridge, 29 Dec. [in game]
- Width for a siege tower (radius 3.5 m against 4.5 m): not tested, neither on the causeway nor on the wide bridge. [open]
- Ram on the wide bridge glued to a gate: crosses and breaks the gate, 29 Dec. [in game]
- Ram on the wide bridges of Jerusalem (rotated, higher): not tested. On the 16 m bridges left there the gap is 12 to 14 m, at the threshold: unknown. [open]
- The seven Jerusalem bridges: free width to re-measure on the terrain outlines alone (the 11 to 30 m of 28 Dec mixed relief and go zones). [to do]
- Width of the kit bridges: decided on 29 Dec, one wide flat bridge of 24 m, nothing else wide. [closed]
