---
name: fort-siege-map
description: Rules for placing fortification assets on a Total War Attila siege map in TEd and getting the map to load and play - coordinates, grid and rotation of gates, wall zones, fort perimeter, Lite Building zones, go zones and slopes, deployment zones, hard outlines of neighbours and decor, crashes at loading, and the checks to run on the compiled tile before a test in game. Use when the user says "the map crashes", "units cannot be placed on the walls", "firing lines disappear", "units do not cross the bridge", "give me the TEd coordinates", "the map is regenerated", or before any in-game test of a kit.
---

# Siege map: placing the kit and making it playable

An asset that passes every check of `fort-qa` can still fail in game because of the map around it. Every rule below cost at least one failed test on the MK1212 Jerusalem map (19 to 23 December 2026). Each rule carries its evidence: **[in game]** seen by the author in a battle, **[code]** read in the game's code by the authors of WCE (`warscape_community_editor/docs/re/`), **[measured]** read in files, **[hypothesis]** not proven.

The map belongs to the author: he edits it in TEd and compiles it with "save as battlefield" and BOB. Read the map and the compiled tile; never edit them, never modify WCE.

## 1. Coordinates: always answer in TEd values

- TEd shows metres. The compiled tile (`working_data/terrain/tiles/.../building_list.xml`) is in tile units, with z reversed.
- **TEd X = 2 x tile x. TEd Y = 2 x (1024 - tile z). Height and rotation are the same.** [measured on two buildings the author placed by hand]
- A model point (x, y, z) of a building posed at tile (px, pz) with angle a lands at tile x = px + rx / 2, z = pz - rz / 2, where (rx, rz) = (x cos a + z sin a, -x sin a + z cos a). [measured: 51 pairs of kit buildings joined by their platforms with this convention, 27 without]
- The outline files of the compiled tile (`terrain_outlines.xml`, `go_outlines.xml`, `zones.xml`) use x = tile x, y = tile z.
- `tile.ted` of this map is in metres. Check the unit on one building whose place the author knows before using any position.
- Giving tile values as TEd values happened twice. Before sending a position, convert a building the author has already placed and compare.

## 2. Placing gates and custom pieces

- **A gate stands on whole-number coordinates and on a multiple of 45 degrees.** A gateway at 121.17 degrees with decimal coordinates crashed the game when the ram broke the leaves, and units could not use its firing lines. The same gate at 0 or 135 degrees on whole coordinates works. [in game; which of angle, decimals or the contact below caused it is not isolated]
- **Two hard outlines never "almost" touch.** Either they share their corners exactly (kit neighbours) or they stand apart. The crashing gate had its end face on a tower face within 1 mm over 12.5 m. Check every pose against the outlines of ALL neighbours, including plain 8-point body outlines.
- Vanilla walls never turn at a joint, only inside a piece. A change of direction is one custom piece that contains the elbow (`cit_coude.py` is the reference), with kit ends (platform corners at z 0.5 / 3 / 9) on both sides.
- **Room for the ram in front of a gate: no threshold is known.** Failing case [in game]: a gateway opening on a closed pocket 17 to 22 m wide, its axis hitting a building 25 m ahead, the terrain dropping 6 m; the ram stopped and never moved again. Working case [in game, no crash; the author did not report on the pivoting]: the passage of the leaves starts 11.7 m from the face of the wall that returns beside it, i.e. 9.7 m of free ground beyond the 2 m base. The ground is flat at gate level under the gate and on the approach.
- **0.69 m is the smallest gap between two hard outlines seen working** (gateway / tower); the author closes such a gap with a no-go zone and decor in TEd. Decimal coordinates alone did not crash a wall (m6b has them, at exactly 90 degrees).
- A custom piece takes every detail of the kit wall from its first version (copings, slits, string course, cornices, gargoyles, 0.2 m kerb). A plain-volume first version of a piece is refused (a whole layout may be studied in plain volumes first).

## 3. Hard outlines act in plan

- A hard outline is 2D: it blocks whatever is above or below it. **Twelve vanilla rocks with hard outlines under two bridge decks made the bridges impassable**; removed, the bridges work. [in game]
- Before a test, list every outline of any building that crosses a bridge axis, a stair foot or a gate passage.
- BOB keeps only `hard01` of a `.cs2`. A piece with several outlines names them `outline01_hard`, `outline02_hard` (10 vanilla gates, the aqueducts); no vanilla piece has a `hard02`. [measured on 785 vanilla tech files]

## 4. Zones and hints that the walls need

- **Wall zones** (`EFP_HIGH_WALL` zone polygons, compiled to `zones.xml`): every wall, tower and gate lies in exactly ONE zone, and the zones do not overlap. With three overlapping zones, firing lines worked during deployment and were lost once the battle started; redrawn without overlap, they work. [in game]
- **Fort perimeter** (`AIH_FORT_PERIMETER`): regenerate it after any wall or gate moves; only the first one is read [code]. It was changed together with the zones above, so its own effect is not isolated.
- **Lite Building zone: no wall, tower, gate, stair or bridge inside it.** A building whose position falls in the zone is exported "lite" and loses its logic: walls did not block, could not be manned, stairs were ignored. On the failing map 201 of 201 fort pieces were lite. [in game]
- **Capture points**: in the 75 vanilla maps every tower-only capture point is linked to a building (341 of 341). Towers without a linked capture point did not fire. [measured; hypothesis, not retested]
- **A captured tower that keeps shooting at the side that took it: read its `category` in `battlefield_buildings` before looking at the capture points.** With `fort_tower` and no destroyed state, our towers turned to the capturer's colour and went on firing at him only; with `gate` (30 000 hit points) they fire at the other side. The category is read from the pack: no new compile was needed. [in game, 31 Dec]
- **Deployment zones**: the defender needs an additive polygon, and a subtractive polygon stays in the same group as its additive one. Malformed zones crashed the loading. [in game]
- **Siege AI**: street / plaza area nodes and their links are needed for the garrison placement. [the map crashed there before they existed; not isolated]

## 5. Terrain

- BOB marks every slope above 30 degrees as no-go (`terrain_outlines.xml`) [WCE doc on BOB]. It traces only the outer contour of a no-go area, so a city ringed by slopes counts as no-go as a whole [reading of the WCE doc, not tested]. A go zone erases these contours inside itself only; it does NOT lift the hard outline of a building. The go zone covers the whole walkable area, up to the edges of the map (vanilla walls stand inside go regions: median 90 % over 37 fortified cities [measured]). On the failing map 24 % of the playable tile was above 30 degrees, units could only walk in the valley and the defender, whose deployment zone lay entirely on no-go terrain, spawned elsewhere [in game].
- Bridges: see `fort-modelling-rules/references/bridges.md` (relief recipe, go zone on the deck).
- **A go zone opens a passage for infantry, not for siege engines** [in game, 28 Dec]: the terrain outlines stay in the compiled file inside a go zone (measured), and a ram obeys them. See section 10.
- The terrain under a ground platform's foot must be within the tolerance of the category (1.0 m for `fort_wall`, `unbreachable_fort_wall`, `bridge`; 0.1 m otherwise). [code]

## 6. When the map crashes at loading

Read the newest report in `%APPDATA%\The Creative Assembly\Attila\crash_report` (read only). Causes met, in the order they were removed:

1. malformed deployment zones;
2. a building with db rows but no files in any loaded pack;
3. EF lines whose `parent` index is not the platform that carries them (a tech derived from another wall keeps the other wall's indices);
4. **a gate without a docking line** in `models_building` (crash at `Empire.Retail.dll+0x265a18`, the game reads the first docking line of the piece). After this one the map loaded.

Not a cause, although first blamed: texture memory. Reducing 139 textures changed nothing.

The WCE exports ("Launch in game", "Export to mod pack") of the night of 20 December all crashed, but every export of that night, WCE or BOB, carried the same malformed deployment zones and the crash dumps show the game reading them: **whether the WCE export works on this map is not known**, it was never retried after the zones were fixed. TEd "save as battlefield" + BOB is the path in use. A crash in mid-battle (the gate broken by the ram) left no crash report: compare with what last worked. BOB opening once or twice does not tell whether the map was regenerated: compare the dates of `hf_height_map.data`, `building_list.xml` and the pack.

## 7. Checks on the compiled tile before telling the author to launch

Run them on `working_data/.../battlefield/` after each regeneration and give the numbers:

| Check | Expected |
|---|---|
| Dates of heights, building list, zones and pack; `bob_error.log` | all after the author's save; log empty |
| Fort pieces exported lite | 0 |
| Overlap between wall zones | 0 m2 with a building in it |
| Fort pieces with part of their walkway outside every zone | 0, or name them |
| Fort pieces outside the fort perimeter | 0 |
| Outlines crossing a bridge axis or a gate passage | 0 |
| Terrain at each stair foot and gate passage against the platform | within the category tolerance |
| Every building key of the map | db rows AND files in a loaded pack |
| AI hints of the compiled tile (`checks/aihints.py`) | one `AIH_FORT_PERIMETER` polygon: **without it the map crashes at the deployment screen when the player defends** [in game, 26 Dec]; compare the counts by type with the previous compile, a hint deleted by accident leaves no other trace |
| Poses of the fort pieces (`checks/poses.py <building_list.xml> <prefix> <skips>`) | TEd position in whole numbers and rotation an exact multiple of 45 degrees for every kit piece: **a rotation of 89.972 degrees cut a walkway (no unit placement on two walls) [in game, 28 Dec]**; a piece 4 cm off does the same. Tell the author which piece to retype in TEd |
| Armed towers of the map (rows with a `gun_type` in our `battlefield_buildings` table) | category `gate`, none left in `fort_tower` |
| Capture points (`capture_location_list.xml`) | at most one MAJOR, a circle with no linked building (the 75 vanilla maps read with `pack_map/capvan.py` have 0 or 1, always so); towers and citadel as MINOR with their buildings. A MAJOR linked to buildings showed no capture zone in game [28 Dec] |
| Bridges (`checks/bridge_widths.py <battlefield folder>`) | per bridge, at five stations across the deck: width of flat relief at deck level and gap between the terrain outlines. For engines: 12 m of gap or more (10 m refused in game); a 24 m bridge prints 20 to 25 m of relief depending on its pose on the 2 m grid |
| Load of the map (`checks/map_budget.py <battlefield folder>`) | buildings, distinct keys, prop markers (largest vanilla map: 31 997), building list (vanilla max 1.93 MB), tree lists (vanilla max 6.0 MB), model files and textures the map makes the game load, heaviest keys. Give it to the author at each compile. Jerusalem on 29 Dec: 8 533 buildings, 391 keys, 9 940 prop markers, 798 MB of textures |
| Fire lists of every tech of the map (`vfxcheck.py`) | 0 number beyond the collision mesh: one such building on the map crashes every assault |
| WCE, Problems > Check platforms | **count the blue joints: one per pair of walkways that must meet.** "No orange" proves nothing: WCE reports a gap only between 3 cm and 0.75 m, so two aligned edges at 0 cm with different corners get neither colour and are not linked (the gatehouse). It checks only categories containing fort, wall, gate or tower, and it also checks hidden layers set to "Export" (63 of 70 problems came from a hidden helper layer). WCE re-reads the packs only when it starts |
| Compiled `deployment_areas.xml` | each alliance has at least one additive polygon; no zone holds only subtractive polygons (two TEd groups with the same name look like one, BOB makes one zone per group) |
| Other packs of `data` | no db table at the same path as ours |
| Every building key placed in TEd | its files are in a PACK: TEd reads `assembly_kit/working_data`, the game reads only packs, so "it shows in TEd" proves nothing |

Then copy the BOB pack (`assembly_kit/retail/data/<name of the saved battlefield>.pack`) to `data` under a new test name, move the previous test pack away and untick it in the launcher.

**What needs a regeneration (TEd save + BOB):** anything placed or moved, a relief bridge, a changed hard outline. Other logic of a building (EF lines, platforms, pipes) is read from the models pack; this is the working assumption of the tests of 21 to 23 December, never tested in isolation. A stale map shows as an impassable bridge or units sinking into the deck.

## References (re-reading of the session of 15 to 24 December 2026, every statement with its evidence)

- `references/campaign-tile.md` : how a custom tile becomes a campaign siege map (`tile_upgrades.xml`, `main_attila_map`, tile edges, horizon, target cities, the author's decisions on tiles). Nothing in it was tried in game.
- `references/tools-ted-bob-wce.md` : what TEd, BOB and WCE read and write, their failures and workarounds, layers, packs and db tables, reading a crash report.
- `references/terrain-zones-ai.md` : tile heights, go / no-go / lite zones, wall zones, fort perimeter, deployment, capture points, siege AI and AI deployment, placing gates, room for the ram, what needs a regeneration.
- `references/open-questions.md` : every open question and untested hypothesis, map side and asset side, with the test that would settle it. **Read it before presenting anything as known.**
- `fort-qa/references/defects-seen-by-the-author.md` : every defect the author reported in TEd, on a render or in game, with cause, fix, rule and status, and the list of what to look for in TEd. TEd, WCE, the game and the launcher must be closed before a pack is replaced.

## 7 bis. When a map that loaded stops loading

Compare the compiled files of the last good test pack with the bad one, file by file, before naming a cause: buildings added or removed, AI hints by type, tree lists, zones, deployment areas. On 26 Dec this showed in minutes what a day of hypotheses had not (the fort perimeter had gone). Ask for a full dump (`procdump -e -ma -w attila.exe <folder>`) and read it with `pack_map/mdmp2.py`.

**Vegetation outside the city**: paint the ground textures `forest_0` to `forest_3`; BOB then generates the trees, per climate. Hint polygons `AIH_AMBUSH_FOREST` generate none.

## 8. Reporting a test

Change one thing per test when possible. When several things changed together, write that the cause is not isolated. Keep a table: what the author saw, what changed, result.

## 9. What needs a new compile of the map, what does not (28 Dec 2026)

- **New packs only** (close game, launcher, TEd and WCE first, or Windows refuses the swap): any change of a tech file (platforms, hard outlines, no-go, pipes, EF, collision), of a model, of a db row.
- **New compile**: anything changed in TEd (pieces moved, replaced or retyped, zones, hints, capture points, terrain, decals).
- **Decals shifted after the compile** [seen by the author, 27 Dec]: projected decals inside a grouped instance come out displaced; ungroup the instance in TEd (Ctrl + U) before compiling. Reader of the compiled `prop_marker.markers`: `pack_map/propmarkers.py`.

## 10. Room for siege engines: measure the relief, not the go zone (28 Dec 2026, in game)

For a ram, a siege tower or any engine, the free width of a passage is the distance between the outlines of the compiled `terrain_outlines.xml`. Go zones and no-go zones do not change it. 10 m: the ram goes round; 12 m (on the wide kit bridge), 14 m and 20 m: it crosses. On a causeway or under a bridge deck, give at least 22 m of flat relief (14 m between outlines), and report the outline-to-outline width of every crossing after each compile. Table of the four tests: `fort-tech-file/references/tech-elements.md`, last section.
