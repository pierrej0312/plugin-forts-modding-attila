# Terrain, zones, AI and placement on the map

This file covers the map side of a siege: terrain and heights, go / no-go / Lite Building zones, wall zones, the fort perimeter, deployment zones, team size, capture points, siege AI and AI deployment, the placement of gates and their neighbours, hard outlines on the map, and what needs a map regeneration. It comes from the re-reading of the working session of 15 to 24 December 2026 on the MK1212 Jerusalem map. Every statement ends with its evidence: `[in game]` seen by the author in a battle; `[seen in TEd]` seen by the author in the editor or on a render; `[code]` the game's code as documented by the authors of WCE; `[WCE]` behaviour of the WCE tool itself, read in its source; `[measured]` read in files; `[hypothesis]` deduction, not tested; `[author's decision]`; `[open]` not known.

## 1. Terrain and heights

### Height of a tile

- The height of a whole tile is set by two values in its tile sheet (`_tile_database/TILES/*.xml`): `min_height` and `scale`. Jerusalem has 0.14 m and 330 m. [measured]
- Lowering the minimum shifts the whole relief without flattening it, but every placed object has an absolute height and must be shifted by the same value; no TEd command is known that does both. [measured]
- Among the 962 vanilla tile variants, mountain tiles reach 940 m, and 31 tiles without sea or river go below 0, down to -69 m, and stay dry. [measured]
- The sea is drawn only if the battle has a sea surface; a negative height alone does not make water. [code]
- A city at 130 to 260 m of altitude is not a problem. Altitude was suspected (Jerusalem 130 to 260 m against -43 to 30 m on Acre) when walls and stairs were ignored; the cause was the Lite Building zone, and the map worked at that altitude once the zone was removed. [in game]

### Height and outline files of a tile

- Raw heights: `raw_data/terrain/tiles/battle/assembly_kit/<map>/battlefield/final_heights.dds` is a 128-byte header followed by 1025 x 1025 little-endian float32 heights; row = 1024 - tile z, column = tile x. [measured]
- Compiled heights: `hf_height_map.data` (magic `CHMF`, 16 x 16 blocks, each stored as palette, base + bits, or raw u16 between a min and a max; WCE `docs/formats/tile_binary.md`) decodes to the same grid with the rows reversed. [measured]
- `hf_height_map.data` is the file that shows a stamped bridge: at the bridge of tile (525 ; 519) it holds a flat band at 10.2 m across a ravine at -12 to -30 m, for a model deck at 10.23 m. [measured]
- The compiled tile holds three outline files: `terrain_outlines.xml` (slope no-go traced by BOB), `non_terrain_outlines.xml` (the author's NOGO regions) and `go_outlines.xml`. [measured]

### Ground under the pieces

- The placement table puts the 22 citadel buildings at one height (230). The terrain must therefore be flat under the whole footprint (about X 480 to 582, Y 905 to 1070), and the vanilla walls already placed there will overlap the new models. Written before any test in TEd. [hypothesis]
- Ground-level (terre-plein) wall, court side: since its v4 the ground and the court ramp are top faces only, with nothing underneath. The TEd terrain must fill under the ramp, up to about 10.7 m at its end (z 18.3; the ramp ended at 11 m before v2); if the terrain is lower, the court face of the wall shows below the ramp. Not tested in TEd. [hypothesis]
- Ground-level wall, outer side: the destroyed scree and its platforms are fitted to a ground that goes down to -6 m at 15 m in front of the wall. On another slope in TEd the scree floats or is buried a little, and its platforms with it; platforms that go down to -6 m are buried under a higher terrain. Nothing tested in game. [hypothesis]
- At the foot of a stair the game compares the terrain with the edge of the platform, within 1 m. [code]
- The author suggested that stairs continue below z 0 in case the ground is not perfectly flat against them. This is right for the look (no void on uneven ground) but does not decide whether units pass. It was a suggestion, not recorded as a decision. [hypothesis]
- On the map the foot of the stone-stair wall at TEd (265 ; 654) was buried by 1.2 to 2.9 m (corrected measure). [measured]

### Vanilla stairs: which ones can be walked

- Vanilla `stairs` has no platform at all: it is decor laid on the terrain, and units follow the ground under it. [measured]
- `stairs_30m`, `stairs_doubleheight_30m` and `platform_staircase` have real walkable platforms. `stairs_30m` has 4 ground platforms, 2 side strips of outline, db category `ground_platform` and a slope of 26.7 degrees. [measured]
- Vanilla stairs in ground platforms (`stairs_30m`) are only known on terrain that already rises. Remark made in the session, with no measurement shown. [hypothesis]

### Relief stamped by BOB (bridges on the map)

- The stamped height-map mesh is added under the model, it does not replace it: the deck of the model stays visible with its paving, BOB raises the terrain to 5 cm under it, and units walk on that terrain. [hypothesis]
- The raised terrain may show on the sides and under the arch, where the model does not hide it. The vanilla mesh could not be compared (its `.cs2` is missing), so the shape CA uses at the edges and under the arches is unknown. [open]
- The stamped relief is frozen when the map is compiled: the relief recipe cannot serve anything that changes during the battle, such as the rubble ramp of a destroyed state. [hypothesis]
- Stamping a stair into the relief is doubtful and was never tried: the relief mesh is 2 m, BOB's slope contours ate about 4 m on each side of a 16 m deck so nothing may remain of a 4.7 m stair, and BOB blocks slopes above 30 degrees while every stair of the kit is steeper: 30.2 and 33.8 degrees for the two flights of `stairs_stone` and `stairs_wood`, 34.8 for `stairs_door` and `stairs_door_toit`, 36.0 for `e1`, 39.5 for `e2`, 38.9 for `gate_elbow` (platform geometry of the installed tech files, 24 Dec 2026 `[measured]`; the "37 to 38" written on 22-23 Dec were the court stairs, not the kit flights). [hypothesis]
- A relief bridge on a map that was not recompiled (bridge converted to the relief recipe, no platform in its tech, map pack compiled before the conversion) is impassable, or units cross it walking on the old terrain and sink into the deck. Seen on the sloped Al-Aqsa bridge. [in game]
- Tilting a building in TEd: a flat bridge kept a 15 degree tilt in TEd and a ramp was about 5 degrees off. "In principle the game follows the tilt", and BOB applies the rotation of the building when it stamps the relief, but this was never verified; a bridge module given an extra tilt or rotation in TEd on top of its own slope was never tried with BOB. [open]
- Standing advice meanwhile: use a fixed-ramp module posed flat rather than a flat bridge tilted in TEd; a ramp rises towards local +z, turn the bridge 180 degrees for the other direction. [hypothesis]
- On 22 December only the flat bridge had been tested in game; by 23 December the sloped Al-Aqsa bridge was also reported working. [in game]
- The vanilla `bridge_stone_1` no longer stamps its relief on maps compiled with the author's Assembly Kit (see `tools-ted-bob-wce.md`, section 2). [measured]

## 2. Go, no-go and Lite Building zones

### GO regions and slope no-go

- A GO region drawn only around the city is not enough when the city is ringed by slopes above 30 degrees: it must cover the whole area where units must walk, up to the edges of the map. [measured]
- Inside a GO region the cliffs become walkable too, except where NOGO regions are drawn. [measured]
- After the author enlarged the GO region, the slope no-go was reduced to a frame along the map edges (measured on the compiled tile). [measured]
- Movement then improved in game. [in game]
- That BOB traces only the outer contour of a no-go area and ignores the holes inside it (so that a ringed city counts as no-go as a whole) is a reading of the WCE doc, explicitly not a test. [code]
- What was seen in game is only that units could walk in the valley alone. [in game]
- In the 37 fortified vanilla cities the walls are very often inside a GO region (100 % at Rome and several others, median 90 %): a GO region over the walls is not what makes walls passable or unmannable. [measured]
- A go zone acts on the terrain of the map (slopes too steep); nothing read indicates that it cancels the hard outline of a building. [hypothesis]

### Go zone on a relief bridge

- Measured on the compiled test tile without go zone: BOB's slope contour goes round the ravine in one piece and runs in a straight line in front of both feet of the bridge. This is a file measurement (`terrain_outlines.xml`); a bridge without go zone was never seen in game. [measured]
- With the author's go zone on that test bridge the contour is cut in two and leaves a corridor of about 8 m on a 16 m deck (the contours bite about 4 m on each side). [measured]
- On the map with the go zone, units cross the bridge. [in game]
- Widening the go zone by a few metres on each side "should" push the contours back; to verify at the next generation. [hypothesis]
- On the two citadel bridges (relief recipe, go zone), the compiled tile of 23 December shows the terrain moulded 5 cm from the deck, a free corridor 16.5 m wide and no slope contour cutting it; the only obstacle there was the rock outlines. Whether this 16.5 m and the 8 m above measure the same thing was not established. [measured]

### NOGO regions

- The author's NOGO regions compile to `non_terrain_outlines.xml`. [measured]
- A NOGO region that runs along a rampart and covers the foot of the walls may stop units from reaching them; to check in TEd if the problem persists there. Never confirmed. [hypothesis]
- The bridges were checked against both outline files: none lies inside a no-go. [measured]
- The author closes a gap in the enclosure (for example between tower `t6` and the gateway) himself, with a no-go zone and decor in TEd. [author's decision]

### Lite Building zone

- A lite building is a lightened decor. On Acre 12 596 buildings are lite and 6 196 normal; the lite zone covers the countryside and repeated decor (vines, fences), and the fortified city is outside it. [measured]
- A building whose position falls in the zone is marked lite at export. [code]
- The flag is the attribute `lite` of each building in the compiled `building_list.xml`. [measured]
- With 0 lite building of 8 155, the map works. [in game]
- That a lite building loses its logic was NOT read in the game's code: it is the sense of the setting and it fits the three symptoms seen. [hypothesis]
- Why towers and gates still accepted troops when lite is not explained. [open]
- Normal buildings cost the game more. If the map becomes slow, put pure decor (stalls, vines, low walls) back in lite, never the walls. [hypothesis]
- The Lite Building zone of Jerusalem (482 ha) was probably inherited from the Acre map (214 ha) and enlarged. [hypothesis]
- A Lite Building zone would free the passage under a building, but it removes all its logic (units would also walk through the posts), and it takes every building whose origin point is inside, so it would need one small zone per building. [hypothesis]

## 3. Walls on the map and wall zones

- The wall-instance settings `dockable`, `ai_breachable` and `weak_wall` were, on Jerusalem, as in a vanilla city: they were cleared as a cause of walls being crossed. [measured]
- Read by disassembly during the session (not in the WCE doc): a fort wall blocks passage only if it carries a certain internal marker; towers always block. What sets the marker was not found. The symptom that started this search (walls crossed) was explained later the same day by the Lite Building zone (section 2); the link between "lite" and this marker was never established. [open]
- Overlapping `EFP_HIGH_WALL` zones: it is not known whether the game disables a whole zone as soon as it overlaps another, or only the common part. [open]
- Fact pointing to "more than the common part": the elbow piece lay in ONE zone (the diagonal row), yet the author counted it among the walls that lost their firing lines. Only the gateway, `t6`, `t4`, two straight ground-level walls and their corner lay in the overlaps (498 m2 and 255 m2; a third overlap of 16 m2 held no building). [measured]
- The loss of firing lines was the same for the defender and for the attacker. [in game]
- After the zones were redrawn, five buildings had part of their walkway outside every zone: `straight_terreplein` at TEd (470 ; 1030), `citadelle_m6a`, `citadelle_t4_minaret`, `citadelle_t1`, `citadelle_t2`. [measured]
- The author then reported that firing lines work in battle, without singling these five out; partial coverage was not checked building by building. [in game]
- Ground-level walls: firing lines are missing during deployment and units can be placed on them once the battle starts (the author's message of 23-24 December, as it was read). [in game]
- The ground-level wall at (470 ; 1030) straddles an empty gap between two zones. This is the only measured fact near that deployment defect, and it is explicitly not given as its cause: it does not explain why the lines come back in battle. [hypothesis]

## 4. Fort perimeter

- `AIH_FORT_PERIMETER` in `tile.ted` is a generated polygon (203 points on this map) that keeps the old layout when a building moves; it does not update by itself. [measured]
- After the gate moved it stood 12.8 m outside the perimeter, while the 56 other kit walls, towers and gates were inside, at a median 2 m from the line. After regeneration the gate is inside, 5.9 m from the line. [measured]
- The game uses this perimeter for each unit during the battle. [code]
- Whether the perimeter is what cut the firing lines cannot be asserted; its effect on firing lines is not isolated. [open]
- The perimeter did not explain the defect of the ground-level walls, which were inside it. [measured]
- A city map WITHOUT `AIH_FORT_PERIMETER` is the crash known to WCE (see section 7). [code]

## 5. Deployment zones and team size

### Structure of the zones

- In the map file there can be two distinct groups both called "Deployment Zone" with the same zone id and alliance (0, 0); in TEd they look like one. [measured]
- BOB turns each GROUP into its own zone: the attacker got zones 0 and 1, the second holding only the subtractive polygon, i.e. empty. The defender (id 1, alliance 1) had only a subtractive polygon: empty too. [measured]
- Check in the compiled `deployment_areas.xml`: each alliance has at least one additive polygon, and no zone holds only subtractive polygons. Acre is built that way. [measured]
- Quick fix used: delete the extra group and set the defender polygon to additive (`deployment_polygon_type`). After it the crash moved to a later step. [in game]
- The group has an `add_polygon` property, presumably the TEd button that adds a polygon to an existing zone. Not verified. [hypothesis]
- The same malformed `deployment_areas.xml` was in every export of the night of 20 to 21 December, even the one with the terrain only, and the crash reports show the game reading that file. [measured]

### Where the zone lies

- With the defender's deployment zone entirely on terrain that BOB classed as no-go, the defender's units appeared in the valley (the only walkable place) instead of in the city. The symptom was seen in game; the causal link is a deduction. [hypothesis]

### Several armies and team size

- "Team size" for team 1 and team 2 in Battlefield info ends in `map_info.xml` of the pack as `team_size_1` / `team_size_2`. Acre has 4 and 4. Jerusalem was first exported with 1 and 1, which did not prevent loading, then re-exported with 4 / 4. [measured]
- Its meaning (the maximum number of armies per side offered in custom battle) is a deduction from the field name and these values, not checked in code nor in the WCE doc. [hypothesis]
- Deployment zones set to `EDZT_4V4` are meant for several armies; with a single zone per side the armies share it. Stated without a test. [hypothesis]
- Each attacking army takes a different approach line among those placed (16 on this map). [code]

## 6. Capture points

- A tower is linked to a capture point in TEd, on the building: its property `capture_location` must hold the name of the capture point (WCE `formats/tile_compile.md`). The vanilla key for a tower alone is `capture_point_tower_only`, minor type. To do in TEd: one capture point per tower. [measured]
- Vanilla counts on 75 `capture_location_list.xml`: 341 of 341 `capture_point_tower_only`, 129 of 129 `capture_point_gate_and_towers` and 8 of 9 `capture_point_towers` are linked to a building; plaza and victory points are linked to nothing. [measured]
- On Jerusalem the map had 3 capture points and a single linked building (the Damascus gate); the 19 towers were linked to nothing. [measured]
- The author saw that the towers did not seem to fire, at a time when they had no capture point. [in game]
- The towers themselves are complete, so the db and the tech were cleared as a cause: gun `att_tower_stone` and category `fort_tower` in the db like the 28 vanilla stone towers, and 11 to 14 arrow emitters each in the tech (8 on the vanilla end tower compared). [measured]
- The link between a missing capture point and towers that do not fire is not proven: the code that decides the firing was not read. [hypothesis]

## 7. Siege AI and AI deployment

### Siege AI network

- The game has no check and no message on the street / plaza network (WCE `docs/re/siege_ai.md`). [code]
- The crash known to WCE is a city map WITHOUT `AIH_FORT_PERIMETER`; the WCE author also noted a crash from siege AI placed on terrain that is too steep. [code]
- With a fort perimeter, 0 nodes and 6 orphan links (links that connect no node), the map loaded fully and the game crashed in the function WCE describes as the placement of the defender's garrison in the city. Reference: Acre has 56 nodes, 70 links, 276 polygons. [measured]
- The precise link between the absence of nodes and that crash remains a deduction. A first answer, "a missing network fails silently, probably not the cause", was withdrawn. [hypothesis]
- After the author added nodes (17 nodes, 31 links) the map still crashed; the remaining cause was not found at that point of the session. [in game]
- WCE has "Tile > Generate SiegeAI"; its value on this map and how to bring the result back into TEd are unknown. [open]

### How the battle AI deploys an army

- Each AI army receives ONE deployment position and never spreads over several. Its land units are split into two groups, each gets a formation, and the second is placed in front of the first (WCE `docs/re/battle_ai.md`). [code]
- In a siege the first attacking army takes the first approach line, the second the next, and so on. [code]
- Without approach lines (`AIH_FORT_APPROACH`) or a deployment line (`AIH_DEFAULT_DEPLOYMENT_LINE`) the game picks one point per attacking army: the deepest place of its deployment zone. [code]
- An approach line is ignored unless its middle lies inside the deployment zone; the army faces the perpendicular of the line. [code]
- Approach lines set the place and the facing only, not the width: the only lever on the width is to split the units into several armies. This is why 120 units of one AI army make lines across the map (the author saw the AI always in 3 lines with 120 units). [code]
- The reading of the map's own hint file (one polyline only, the perimeter; no approach or deployment line) is partial and to be confirmed in TEd. [hypothesis]
- How the game chooses the number of ranks (why three) was not read, and the placement of the defending garrison was not decoded. [open]

### What makes a wall a target for the AI

- For the game a unit can stand wherever there is a platform and EF lines; the width does not decide. A wall is used because of its tech and its db row. Stated by the assistant; only the tech of `straight_narrow` (next line) was measured. [hypothesis]
- `straight_narrow` had a platform 16 x 2.5 m at 15 m, 40 EF lines at the intact state, no stair, no pipe and no joint, category `fort_wall`, and a docking line: the AI could pick it for ladders or a siege tower and land attackers on a dead end. Not verified in game. [hypothesis]
- Turning it into pure decor completely means category `generic` (as the houses) with no platform and no EF line, at the price of the fort-wall destruction settings (`weak_wall`, `ai_breachable`). Stated without a measure. [hypothesis]
- What vanilla does: `sassanid_fort_straight_display` has 0 EF line in the db and 0 in its tech, and a category different from `fort_wall`. [measured]
- State of `straight_narrow` on 21 December: category `fort_wall`, an empty db list and 56 EF lines in its tech. With 6 of them on the map the game got past the wall-preparation step (the crash came only later, at the garrison), so that mismatch did not crash; this is a deduction. [hypothesis]
- The 56 lines were then removed from its tech in the three states; its platforms, its collision and the category `fort_wall` were kept. It is therefore neither a vanilla display wall nor a real fort wall. [author's decision]

## 8. Placement on the map

### Gates

- Decimal coordinates alone do not crash a destructible wall: `m6b`, at TEd (493.383 ; 230 ; 939.683) and exactly 90 degrees, was breached in game without a crash. It is not a gate, so it proves nothing for gate leaves. [in game]
- Smallest gap seen working between two hard outlines: 0.69 m. With the gateway at TEd (482 ; 230 ; 1075), r 135, its outline stands 0.69 m from the outline of tower `t6`, without contact (measured); the gate then broke under the ram without a crash and its firing lines work. With the outlines coincident within 1 mm over 12.5 m it had crashed. [in game]
- Suspected mechanism: the game recomputes paths around a gate when it breaks, and two hard outlines coincident within 1 mm are a degenerate geometry for that computation. Not proven. [hypothesis]
- The gate broke under the ram without a crash at 0 degrees earlier and at 135 degrees on 23 December. [in game]
- A gate module with its own wall stubs cannot be joined to a straight wall: the author saw in TEd that the gatehouse, which had wall stubs on its sides, could not be connected to the straights. [seen in TEd]
- Decision that followed: the gatehouse has no wall at all, the tower alone on the 20 m module, connectable to the straights. Built model: 22.7 m wide (x +-11.35), so the tower overlaps each neighbour by 1.35 m; hard outlines = the tower alone (+-11.6). These built values replaced the planned 22.4 m and 1.2 m. Not tested in game at that date. [author's decision]
- A gate module placed on a diagonal must leave room for the joiner: the author saw in TEd that the Damascus gate, rotated by 45 degrees, could not be connected to the straight wall and that there was no room for an inclined joiner. [seen in TEd]
- Decision that followed: the 2 m wall ends of the Damascus gate are removed; it stops at the faces of its towers (x +-28; brattices and batter reach +-28.6, hard outlines at +-28.6). [author's decision]

### Room for the ram

- Failing case: a ram stopped and could not move again in front of a gateway that opens on a closed pocket. [in game]
- That pocket measured 17 to 22 m wide, with the axis hitting another building 25 m in front of the gate and the terrain dropping 6 m. [measured]
- For a new gate position the ground must be flat at the gate level under the gate and on the approach; a 12 m difference needs a ramp of about 50 m for the ram. [hypothesis]
- The author feared the gateway was too close to the returning wall for the ram to pivot; the gate was pushed so that the passage of the leaves starts 11.7 m from the wall face (6.0 m before), i.e. 9.7 m of free ground beyond the 2 m base (4.0 m before). [author's decision]
- The room the ram really needs to pivot is not known, and the author gave no feedback on the pivoting after the test (only "no crash"). [open]

### Walls and neighbours

- A kit wall is placed straight, on a grid line; the neighbouring custom blocks are trimmed to meet it. No oblique kit wall joined by filler corner blocks. Decided on 19 December after the author saw in TEd the citadel wall `m7` and the arcaded kit wall on a line 10 degrees off the grid, joined by two filler corner blocks (`coin_m7_sud`, `coin_m7_nord`): inclination "not great", corners "not clean", junction between arcades and plain wall broken by the oblique line. The two corner blocks and their db rows were removed (66 buildings left). This replaced the filling blocks at an angled joint adopted on 18 December. [author's decision]
- Why the filling blocks had appeared: a straight wall re-aimed between two fixed neighbours leaves a wedge at one end (an empty corner of 3 to 4 m between `m7` and `m6c`) and an overlap at the other (`m7` entering the kit wall by 20 m2). [seen in TEd]
- The single custom piece (wall + elbow + walked stair) replaces the door wall only on the side of the city next to the citadel; the door-wall models stay in the kit and on the rest of the map. Nothing (no solid wall) replaces the old gate there: the passage stays open. [author's decision]
- A docking line does not help if the foot of the wall falls into a ditch or onto a slope: a siege tower will not get there, with or without the line. For `m7` and `m6b` the docking line, the free ground 3 to 12 m in front and the 15 m walkway are right on paper, but the terrain of the map in front of them was not known on 19 Dec 2026: check it in TEd. [hypothesis]

### Hard outlines, collision, rocks and decor

- A whole house compiled without hard outline nor no-go ring (`rich_house16`, collision from the ground to 11.4 m on 12 x 7 m) will be walked through by units. Removing the outline is right only for something troops pass under (collision starting several metres up). The question was put to the author and left unanswered. [hypothesis]
- The collision is what projectiles hit; the hard outline is what blocks units. A hole in the collision (2 x 2 m at the foot of the outer corner of the ground-level corner) is therefore not a hole for units when the outline covers it. Stated without a measure or a source. [hypothesis]
- Whether arrows pass through or under a building depends on its 3D collision, not on its hard outline: with a collision limited to the upper part, low shots pass under; to let arrows through a dome the collision must be removed, not the outline. Asserted from the tech files, with no in-game observation. [hypothesis]
- After the author's own Max export the two market domes kept only a collision block of about 2 m at 11.3 m, so arrows should cross the whole dome. [measured]
- Rocks under a bridge: vanilla rocks with hard outlines under the deck blocked the bridges; under the Al-Aqsa bridge, which worked, there was no rock. [in game]
- If vanilla rocks (`attila_rock_01/03/04/05/06`) must stay under a deck for the look, the alternative to removing them is to pose copies of these models without a hard outline. Offered; the author chose to remove the rocks himself, so it was neither built nor tested. [hypothesis]

## 9. What needs a map regeneration

- A relief bridge: the map must be regenerated (full "save as battlefield" + BOB) every time such a bridge is placed or moved, because BOB stamps the relief. [hypothesis]
- A change of a building's hard outline requires regenerating the map (case: the outlines of six buildings had changed). Stated, not proven by a test. [hypothesis]
- The fort perimeter does not follow a moved building; it is regenerated after the move (section 4). [measured]
- A change of the other logic of a tech (EF lines, platforms, a removed `ground_ad` line): the working assumption of 21-22 December was that no regeneration is needed, only the packs rebuilt and TEd and the game restarted, because the logic is read from the models pack at battle time. It fits one in-game result (the massif tunnel worked after a pack-only change), but it is not strictly proven: the author's save of that evening had rewritten the building list. [hypothesis]
- On 23 December this was restated as not known: whether a new version of a building (changed tech / platforms) in the models pack takes effect on a map that was not recompiled. In that part of the session the map was re-exported after every change of the piece. [open]
- How to recognise a stale map: an impassable relief bridge or units sinking into its deck (section 1), and file dates showing that the save rewrote the building list and the outlines but not the height map, the terrain mesh nor the pack. [measured]
