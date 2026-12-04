# Texture sets: what was measured

## Vanilla, `eastern_fort_straight` (2026-12-04)

Texture files referenced by the materials of the wall models:

| Material | Files referenced |
|---|---|
| Stone wall | `eastern_fort_stonewall_atlas_diffuse`, `_normal`, `_specular`, `_gloss_map`; plus `greek_fort_test_dirtmap`, `greek_forts_together_large_dirtmask`, `test_mask` |
| Rubble (destroyed state) | `eastern_wall_rubble_diffuse`, `_normal`, `_specular`, `_gloss_map` |

Also referenced by our own exported walls: `fort_eastern_walkway_diffuse` (walkway) and `eastern_damage_bricks_all_diffuse` (break surface).

So the set per material is **diffuse, normal, specular, gloss_map**. A dirt map, a dirt mask and a mask are referenced by the stone material. Roughness and metalness maps were not found in these materials.

Not verified: the role of the `mask` file, how the shader combines dirt map and dirt mask, which DDS compression each map expects, whether the gloss map is read from one channel or all. Measure on vanilla files or test in game before stating any of these.

## MK1212 Jerusalem kit, state of the sets

Only diffuse maps exist so far, all provisional or to be finished by the author:

| Atlas | Present | Missing |
|---|---|---|
| `jerusalem_citadel_pierre_atlas` (stone, 2048 x 4096, 100 px/m) | diffuse | normal, specular, gloss_map |
| `jerusalem_citadel_chemin_atlas` (walkway) | diffuse | normal, specular, gloss_map |
| `jerusalem_citadel_bois_atlas` (wood, 1024 x 1024, 200 px/m) | diffuse | normal, specular, gloss_map |
| `jerusalem_citadel_vantaux_atlas` (door leaves, 2048 x 1024, 113.8 px/m) | diffuse | normal, specular, gloss_map |
| `jerusalem_citadel_cassure` (break, 2048 x 1024) | diffuse | normal, specular, gloss_map |
| `jerusalem_citadel_gravats` (rubble, 2048 x 2048) | diffuse | normal, specular, gloss_map |
| `jerusalem_citadel_calques` (overlays: corner chains) | diffuse with alpha | normal, specular, gloss_map |
| `jerusalem_citadel_dirtmap` | diffuse | too close to the stone tint; needs to be darker |

The exported test models still point at the vanilla texture paths. Repointing them at the kit's own textures is part of the pack-folder work.

## When a model needs something new

Recorded cases:

- The roofed guardhouse of the corner tower uses the wood atlas for its plank roof. A tiled or lead roof would need a new zone or atlas.
- The Damascus gate lacks alternating jamb courses (ablaq) and round medallions: both need new stone zones before they can be modelled.
- Door walls have no door leaves yet; the leaves atlas covers 4.5 x 8.5 m gate leaves, not 2 m doors.
