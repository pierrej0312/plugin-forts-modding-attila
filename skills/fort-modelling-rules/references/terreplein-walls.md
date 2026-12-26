# Ground-level walls ("terre-plein" walls, 18 December 2026)

Author: a wall as high as the straight wall, with no walkway on a platform. Behind it, the ground is at rampart level, so it behaves like the low walls (ground, then wall with EF lines, siege towers and ladders). It is destructible and stands on sloping ground. The battered foundation rises up to just under the parapet cornice. It uses the textures of `fort_straight`, and its ground takes the TEd terrain texture like the low walls. Two models: straight and corner (salient corner only).

Reference: `scripts/kit2/refait_terreplein.sh`, key `terreplein` in `kit2_cfg.py`, output `lot_terreplein`. Project docs 36 and 41. **In game (22 December): units line up on these walls with the small-wall EF recipe.** The sections below describe v1; read 'Changes of 19 to 22 December' at the end first.

## What vanilla does (`eastern_fort_small_wall_straight`, measured)

- 8 m high, one piece with 3 states.
- The ground is a mesh in material 86 (`terrain_blend`, int_params `[(0,0)]`), textures `temp_barbarian_fort_grass_*`. These textures are in `data/models2.pack`, so a mod can reference them.
- All platforms have flags `[0,1,0]`: flat top, then a ramp down to the court.
- `hard01` is only a strip over the front. `ground_ad` (type 26) is 0.1 m in front of the edge of the top platform.
- 60 EF lines, actions 1 and 3.
- The **destroyed state is a modelled ramp**, not just terrain: an earth mesh (`damaged_soil`, id 86) from 6 m down to -1.8 m, 13 m in front, with rubble on it and 28 platforms on the slope. It calls the two small-wall bridging columns.

## Our straight model

- **Section:** masonry from z -2.1 (foot of the batter) to 9.3; the kit parapet and merlons; cornice at 14.75 to 15; foundation at -18 m.
- **Batter:** advances 2.0 m at ground level and runs the whole height, up to the cornice. Do not advance more: the hard outline stays at -2.0, the same as the kit straight wall.
- **Ground (court side, author: "like vanilla, scaled"):** flat at 15 m from z 0.6 to 9.3, then a ramp down to 11 m at z 18.3, i.e. 4 m over 9 m (24 degrees).
- **Materials:** stone atlas as `fort_straight`. Every floor-atlas mesh (the ground, its broken pieces, the ground of the columns) becomes material 86 with the vanilla grass textures (`sol_terrain.py`). Only the material changes; positions, UVs and the pivot are ours.

## Destruction on sloping ground

- **Ground outside (`pente` in the config):** 0 at the foot (z -2.1), then 0.4 m down per metre, -6 m at most. The author asked for "-6 m over 15 m".
  - The damaged heap, its blocks and its platforms follow this slope (`destr2.sol_pente`).
  - The physics ground is a convex hull that follows it (`physique.coques` in `phys_chute.py`).
- **Destroyed state (author: keep the full-height scree):** scree at 40.8 degrees from 14.85 m at z 9.3 down to -6 m at z -15. The earth bank stays behind it, only over the wall's own 20 m; beyond the ends the neighbour keeps its bank. The columns have the same scree.
- **Battered face over the whole height:** the face passes under the lowest blocks of the breach. With the default push (0.6 to 1.8 m/s) half of the blocks stayed on the floor of the breach and slid slowly. The author saw this as "stones held at the edge of the wall as if by an elastic". The fix:
  - push of 1.8 to 3.2 m/s;
  - block friction 0.5;
  - `friction_sol` 1.0 on the ground, slope and boxes, so that the blocks do not run far down the slope.

  Check the travel of the first fall (`PHYS blocks ... travel m min/median/max` in the `destr2` log): the median must be 12 to 15 m, as on every other wall. 2 m means the blocks are stuck.

## Tech (`tech_terreplein.py`, after `tech_cit_mur.py`)

- **Ground platforms:** flags `[0,1,0]`, plus the court ramp (three polygons, split at x -8 and 8).
- **EF lines:** ~~those of the kit straight wall~~ replaced on 22 December by the recipe of the vanilla small wall (see the end).
- **`hard01` and nogo:** from z -2.0 to 1.2, only the front strip, as on the low wall.
- **`ground_ad`:** at z 0.5.
- **Damaged state:** the kit heap platforms are lowered onto the slope.
- **Destroyed state:**
  - wall: 4 planes along the scree and the bank, x ±9.6 (as m6b);
  - columns: the same planes over their 4 m.

## Open, to test in game first

- Do ladders and siege towers dock on a 15 m wall whose platforms are ground platforms? Vanilla only has this on 8 m walls.
- Do units climb a 41 degree scree 15 m high?
- Does material 86 on our UVs show the terrain?
- **Collision:** still the kit one; not redone for the scree.
- **Terrain:** on the court side it must reach about 11 m at the end of the ramp; lower down, the end of the ramp and the cliff of the destroyed bank show.
- **Corner:** built on 20 December (see the end).

## Changes of 19 to 22 December

- **v2 (author in TEd: stretched foundation, grass instead of the painted terrain, wants a stone plateau with a kerb):** stone plateau 4 m deep at 15 m where the EF lines are, retaining wall of 0.3 m with a coping, ground 0.3 m lower. Battered face in role `courtine` (zone 0 to 15.2 m), the part under 0 in `fond` sliced every 4.96 m (`FOND_PIED=0`). Ground vertex colour alpha 0 (vanilla), in an object of its own `*_sol`.
- **v3:** dirt streaks start under the parapet and fade out over 5 m (`SAL_TALUS`, `SAL_TALUS_L`): streaks read from the foot upwards were refused. Court ramp in 4 steps on a cosine profile (14, 32, 14 degrees).
- **v4:** the ground is a surface only, faces turned upwards. **So the TEd terrain must be raised under the ramp, up to 10.7 m at its end (not the 11 m of v1): lower, the court face of the wall shows under the ramp.** No underside, no sides, no end ("un plan 2D en pente progressive, pas en bloc").
- **EF lines (22 December):** HighWall + Overflow recipe of `eastern_fort_small_wall_straight`; see `fort-tech-file/references/tech-elements.md`.
- **Corner (`external_corner_terreplein`, 20 December):** footprint of vanilla `eastern_fort_external_corner`, ends at (0 ; 0) and (-20 ; 20); mitred court ramps; corner chain on the salient edge; three states composed from the compiled files of the straight wall (branch 2 = the straight turned a quarter turn, both cut on the diagonal), scree mitred in the outer quadrant. 211 EF lines, two docking lines. Project doc 41.
- The bridging columns appear only at the destroyed state: never place them by hand in TEd.
