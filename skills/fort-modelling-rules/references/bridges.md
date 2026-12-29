# Bridges (21 to 23 December 2026)

Units did not cross the vanilla `bridge_stone_1` on the Jerusalem map, so the kit has its own stone bridges. **The cause was on our side:** BOB stops "save as battlefield" at the first building with `height_map_mesh` = 1 whose raw `.cs2` is missing from the Assembly Kit, and the author's kit lacks it for `bridge_stone_1`, `global_swamp_1` and the two `sassanid_fort_*_display` walls. To let the map compile, these four values were set to 0 in `raw_data/db/battlefield_buildings.xml` on 21 Dec (original kept as `.avant_21dec`, not restored since): from then on the vanilla bridge no longer stamps the relief and units walk 8 to 13 m under its deck. Two recipes were tried; **only the relief recipe works in game.**

## What failed

A bridge with platforms: deck as a normal platform, two ground platforms on small access ramps, a hard outline, category `bridge`, built from `bridge_wood_complete` and from the rules read in the game's code (an edge links to the ground only between two consecutive outline corners, ground within 1.0 m). Units got a red cross on the deck. [in game, 22 December]

## What works: the relief recipe of `bridge_stone_1`

`bridge_stone_1` has no platform and no outline. Its kit row has `height_map_mesh` = 1: at compile time BOB stamps the mesh named `height_map_mesh01` of the building's raw `.cs2` into the height map (it keeps the higher of terrain and mesh). The deck becomes ground.

- **Logic file:** collision only. No platform, no hard outline, no no-go ring, no EF line.
- **Assembly Kit:** one `.cs2` per key in `raw_data/art/battle/land/models/architecture/<mod>/`, made from the template `global_ground_10x10.CS2` (`pont_relief_cs2.py`, `cas2py.py`): the deck and its small access ramps, 5 cm under the deck of the model. Same frame as the logic file.
- **Assembly Kit db:** one row per key in `raw_data/db/battlefield_buildings.xml` (`height_map_mesh` 1) and in `models_building.xml` (`cs2_file`).
- These are the only files written in the author's Assembly Kit, with his agreement, after a backup.
- The relief has a 2 m mesh.

In game: the flat bridge (22 December), the half module and the half ramp of 12 degrees (23 December). Not tested: the two long ramps and the half ramp of 15 degrees.

## Placing a bridge

- It need not be flush with the ground. An end sunk into the terrain is fine: the terrain wins there.
- An end must not finish in the air (a step) nor inside a wall's hard outline.
- Two bridges may overlap: the higher wins.
- **Put a go zone on the bridge, overflowing on each bank.** Without it the slope contour BOB traces by itself bars both feet [measured in the compiled tile; the map without go zone was never played]. With it, about 8 m of a 16 m deck stayed open on the test map and 16.5 m on the citadel bridges [measured].
- **A relief bridge needs a full TEd save + BOB each time it is placed or moved.** The relief is frozen at compile time, so it cannot serve a destruction state.
- **Nothing with a hard outline under the deck** (rocks, decor): an outline acts in plan.
- Not inside a Lite Building zone.

## The six modules of the kit

Passage 16.2 m. Low foot at local z = -half length, 14.55 m above the origin; high foot at +half length. Chain them foot to foot: next module moved by its length along local z and by its rise in height, same rotation.

| Key suffix | Length | Rise |
|---|---|---|
| `bridge_stone` | 29.46 m | 0 |
| `bridge_stone_ramp_12` | 29.46 m | 6.262 m |
| `bridge_stone_ramp_15` | 29.46 m | 7.894 m |
| `bridge_stone_half` | 14.73 m | 0 |
| `bridge_stone_half_ramp_12` | 14.73 m | 3.131 m |
| `bridge_stone_half_ramp_15` | 14.73 m | 3.947 m |

Model: flat deck (no hump), piers down to -36 m (the author wants tall arches, after the bridge of the Aleppo citadel), tower stone on the whole height. Because `kit2_lib` treats everything under z = 0 as buried foundation, the model is built 40.32 m higher and lowered afterwards. One state, 5 LODs, not destructible. Author's choice: modules to assemble, not one custom bridge.

Scripts: `kit_pont.py`, `tech_pont.py`, `refait_pont.sh`, `pont_relief_cs2.py`, `cas2py.py`.

## Width for siege engines (28 Dec 2026, in game)

A ram does not cross a relief whose steep-terrain outlines are 10 m apart (16 m of flat), go zone or not; it crosses at 14 m (22 m of flat) and at 20 m. The deck of 16.2 m of the kit bridges on its relief is in the refused case. Wider bridges, or a wider relief under the deck, are needed for any gate behind a bridge (Krak, Rhodes); the relief must be 22 m wide; deck of 22 m or deck of 16 m on that relief: author's decision, and a test with the bridge building standing on a 22 m relief is still to do. See `fort-tech-file/references/tech-elements.md`, last section.

## The wide flat bridge `crusader_jerusalem_fort_bridge_stone_wide` (29 Dec 2026, crossed by a ram in game)

- **The only wide module** (author's decision, 29 Dec): a flat bridge of 24 m of passage (x +-12), everything else as the flat bridge of 16 m (29.46 m long, deck at 14.55, two arches, masonry to -36 m). No wide half bridge, no wide ramp: a gate meant to be attacked by a ram stands level with the far bank. The six bridges of 16 m stay for infantry and for climbs.
- **Relief**: `.cs2` of 24 m (`pont_relief_cs2.py <template> <out> <half length> <rise> 12.0`). The relief grid is 2 m: placed at X 1048.01 the bridge printed only 22 m (the cell on the edge fell 1 cm outside), which left 12 m between the terrain outlines, and the ram crossed. Type whole even numbers for X when you can; the margin of one cell is what the 24 m are for.
- **Tech**: collision only, the installed tech of the 16 m bridge with every |x| moved out by 3.9 m (`tech_pont_large.py`). `collision_3d` true as vanilla.
- **Details asked by the author** (cfg `pont_large`: `claveaux`, `ressaut`, `details`; builder `kit_pont.py`):
  - voussoirs in relief along each arch edge: 36 per arch and per face, one stone of the corner-chain zone P9 per voussoir, 1.05 and 0.75 m deep alternately, radial joints, **3 cm proud** (10 cm was "too much"), none higher than the string course (they ran in front of the parapet);
  - recessed face arches: over 1.5 m at each face the arch keeps its size, the vault between them is 0.45 m wider and higher;
  - the soffit of each face arch in corner-chain stone **without its transparent zones**: the opaque rectangle of each stone stretched over the depth, 1 cm in front of the vault;
  - string course under the parapet, four stone spouts per face, a projecting course under the cap of the cutwater, kerbs of 12 cm (visual only: not in the collision nor in the relief).
- 2 190 / 2 172 / 2 172 / 1 046 / 1 046 triangles (the 16 m bridge: 728).
- Not possible with the present textures: a roadway cut in bands (the deck is one tiling texture), dirt streaks under the spouts (the dirt mask is computed, not painted).
- A decor made of separate quads must be returned under a name starting with `fixe_`: `kit2_lib.finish` otherwise recalculates the facing and flips some (49 of 96 voussoir fronts were black in the dirt mask on the first run).

## Wide bridge against a gate (29 Dec 2026, in game: the ram crossed and broke the gate)

- Pose validated on the test map: gateway at TEd (1048.24; 987.41) rotation 180, wide bridge at (1048.01; 1008.16), height -4.549, rotation 0. The end of the approach ramp is 0.4 m from the front face of the gate; the bridge does not enter the gate piers (9 m of passage between them, 24 m of bridge).
- Rule: centre of the bridge 20.75 m from the centre of the gateway, on its axis = 3.1 m (front half of the gate footprint) + 0.4 m of play + 2.5 m of approach ramp + 14.73 m of half deck. For another gate, read the front of its hard outline in its tech.
- Height: deck level with the ground in front of the gate (origin of the bridge 14.55 m below the deck).
- The docking of the gate works with the deck in front of it. 12 m between the terrain outlines at both ends of the deck were enough for the approach.
- Minimum for a ram: a bridge of 24 m. A bridge of 22 m would work only placed exactly on the 2 m relief grid; 16 m is refused. No width between 16 and 24 m was built.
- Not tested: a siege tower; the wide bridges of Jerusalem (rotated 68 and 116 degrees, relief 20 to 25 m, terrain outlines 32 m apart or more).
