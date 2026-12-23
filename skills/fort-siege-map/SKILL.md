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
- A ram needs room to pivot in front of a gate: leave the passage at least 10 m clear of the wall that returns beside it. [author, on the TEd screenshot]
- A custom piece takes every detail of the kit wall from its first version (copings, slits, string course, cornices, gargoyles, 0.2 m kerb). A plain-volume first version is refused.

## 3. Hard outlines act in plan

- A hard outline is 2D: it blocks whatever is above or below it. **Twelve vanilla rocks with hard outlines under two bridge decks made the bridges impassable**; removed, the bridges work. [in game]
- Before a test, list every outline of any building that crosses a bridge axis, a stair foot or a gate passage.
- BOB keeps only `hard01` of a `.cs2`. A piece with several outlines names them `outline01_hard`, `outline02_hard` (10 vanilla gates, the aqueducts); no vanilla piece has a `hard02`. [measured on 785 vanilla tech files]

## 4. Zones and hints that the walls need

- **Wall zones** (`EFP_HIGH_WALL` zone polygons, compiled to `zones.xml`): every wall, tower and gate lies in exactly ONE zone, and the zones do not overlap. With three overlapping zones, firing lines worked during deployment and were lost once the battle started; redrawn without overlap, they work. [in game]
- **Fort perimeter** (`AIH_FORT_PERIMETER`): regenerate it after any wall or gate moves; only the first one is read [code]. It was changed together with the zones above, so its own effect is not isolated.
- **Lite Building zone: no wall, tower, gate, stair or bridge inside it.** A building whose position falls in the zone is exported "lite" and loses its logic: walls did not block, could not be manned, stairs were ignored. On the failing map 201 of 201 fort pieces were lite. [in game]
- **Capture points**: in the 75 vanilla maps every tower-only capture point is linked to a building (341 of 341). Towers without a linked capture point did not fire. [measured; hypothesis, not retested]
- **Deployment zones**: the defender needs an additive polygon, and a subtractive polygon stays in the same group as its additive one. Malformed zones crashed the loading. [in game]
- **Siege AI**: street / plaza area nodes and their links are needed for the garrison placement. [the map crashed there before they existed; not isolated]

## 5. Terrain

- BOB marks every slope above 30 degrees as no-go (`terrain_outlines.xml`) and traces only the outer contour of a no-go area: a city ringed by slopes counts as no-go as a whole. A go zone erases these contours inside itself only. On the failing map 24 % of the playable tile was above 30 degrees and units could only walk in the valley. [in game]
- Bridges: see `fort-modelling-rules/references/bridges.md` (relief recipe, go zone on the deck).
- The terrain under a ground platform's foot must be within the tolerance of the category (1.0 m for `fort_wall`, `unbreachable_fort_wall`, `bridge`; 0.1 m otherwise). [code]

## 6. When the map crashes at loading

Read the newest report in `%APPDATA%\The Creative Assembly\Attila\crash_report` (read only). Causes met, in the order they were removed:

1. malformed deployment zones;
2. a building with db rows but no files in any loaded pack;
3. EF lines whose `parent` index is not the platform that carries them (a tech derived from another wall keeps the other wall's indices);
4. **a gate without a docking line** in `models_building` (crash at `Empire.Retail.dll+0x265a18`, the game reads the first docking line of the piece). After this one the map loaded.

Not a cause, although first blamed: texture memory. Reducing 139 textures changed nothing.

The WCE export ("Launch in game", "Export to mod pack") crashed on this map; TEd "save as battlefield" + BOB is the path that works. BOB opening once or twice does not tell whether the map was regenerated: compare the dates of `hf_height_map.data`, `building_list.xml` and the pack.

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
| WCE, Problems > Check platforms | blue joints where walkways meet, no orange gap (it only checks categories containing fort, wall, gate or tower) |

Then copy the BOB pack to `data` under a new test name and move the previous test pack away. TEd, WCE, the game and the launcher must be closed before a pack is replaced.

## 8. Reporting a test

Change one thing per test when possible. When several things changed together, write that the cause is not isolated. Keep a table: what the author saw, what changed, result.
