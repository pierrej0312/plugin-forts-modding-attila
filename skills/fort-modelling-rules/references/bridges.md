# Bridges (21 to 23 December 2026)

Units did not cross the vanilla `bridge_stone_1` on the Jerusalem map, so the kit has its own stone bridges. Two recipes were tried; **only the relief recipe works in game.**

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
- **Put a go zone on the bridge, overflowing on each bank.** Without it the slope contour BOB traces by itself bars both feet. With it, about 8 m of a 16 m deck stay open.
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
