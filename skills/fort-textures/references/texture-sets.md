# Texture sets: what was measured

## Vanilla, `eastern_fort_straight` (2026-12-04)

Texture files referenced by the materials of the wall models:

| Material | Files referenced |
|---|---|
| Stone wall | `eastern_fort_stonewall_atlas_diffuse`, `_normal`, `_specular`, `_gloss_map`; plus `greek_fort_test_dirtmap`, `greek_forts_together_large_dirtmask`, `test_mask` |
| Rubble (destroyed state) | `eastern_wall_rubble_diffuse`, `_normal`, `_specular`, `_gloss_map` |

Also referenced by our own exported walls: `fort_eastern_walkway_diffuse` (walkway) and `eastern_damage_bricks_all_diffuse` (break surface).

So the set per material is **diffuse, normal, specular, gloss_map**. A dirt map, a dirt mask and a mask are referenced by the stone material. Roughness and metalness maps were not found in these materials.

Read in the vanilla stone files (`fort-asset/references/findings-22-30-november-2026.md`, section 8): diffuse DXT1; normal DXT5 packed R 255, G = Y, B 0, A = X, **DirectX direction**; specular and gloss DXT1, 256 x 512 for a 2048 x 4096 diffuse; gloss with two channels (R mean 105, G mean 50, B 0) `[measured]`. Not verified: the role of the `mask` file, how the shader combines dirt map and dirt mask, the role of the G channel of the gloss. Measure on vanilla files or test in game before stating any of these.

## MK1212 Jerusalem kit, state of the sets

State of 4 December 2026, kept as a record: sets with six maps exist since (`fort-asset/references/findings-december-2026.md`, section 1; check the installed files). The atlas names in this table were replaced on 5 December by the author's own names, `jerusalem_fort_*` (list in `fort-textures/SKILL.md`, "Texture names") `[author's decision]`; the corner chains read the stone atlas. Stone, floor and wood already had their normal, specular and gloss maps in the author's Assembly Kit `Textures` folder on 5 December `[measured]`. Look there before naming or listing anything as missing.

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
- The Damascus gate has its round and octagonal medallions in relief, without new texture. Its alternating jamb courses (ablaq) are 3 cm relief bands that barely read: a real contrast needs a dark stone zone in the stone atlas. `[seen in TEd]` (render)
- The two landing doors of the door walls have two plank leaves of 1.0 m each (5 Dec 2026), on the wood atlas: the leaves atlas covers 4.5 x 8.5 m gate leaves, not 2 m doors.

## Checks of 18 December 2026

- **What the compiled files hold.** The stone diffuse is **DXT1** with a 1-bit alpha: every texel that is transparent in the `.tga` comes out black and transparent, whatever colour was painted under it (blocks read on 24 Dec 2026, `fort-asset/references/findings-december-2026.md`, section 16). Painting masonry under a transparent texel therefore changes nothing in the `.dds`; make the texel opaque if its colour must show. Dirt masks must be DXT5. Read the header AND the content of every compiled `.dds` before trusting a transparency.
- **Which textures still need BOB.** Compare dates: a `.tga` in `Textures/a_traiter/corrige_pour_bob` that is newer than its `.dds` in `final_mod` is still to compile. Dirt masks are written directly (`masks_dds.py`, DXT5 with mipmaps: 12 levels at 2048 x 1024; masks first written without mipmaps on 19 Dec 2026 had to be redone). On 17 Dec 2026 BOB also compiled them with an equivalent result (DXT5, 2048 x 1024, correlation 0.998 to 0.999), so either route works.
- **Every texture a model calls must exist.** List every texture path cited by the installed models and look for it in `final_mod/RigidModels/Buildings/Textures`, then in the game packs (`packidx.py`, read only).
  - Vanilla names are fine: `models2.pack` has `greek_fort_test_dirtmap`, `greek_forts_together_large_dirtmask`, `test_white` and `temp_barbarian_fort_grass_*`.
  - `test_mask.dds` and `test_gray.dds` are shipped in our pack.
- **Ground that takes the terrain texture:** material 86 (`terrain_blend`) with the vanilla `temp_barbarian_fort_grass_*` maps, as on the vanilla low walls. Nothing to paint.

## Texture sizes are powers of two (author, 19 December 2026)

Every texture that goes to BOB or to the game is a power of two on both sides: 256, 512, 1024, 2048, 4096. Width and height may differ, as in 2048 x 4096 or 2048 x 1024. The author first said "divisible by 2", then "by four, I believe". DXT1 and DXT5 compress the image in blocks of 4 x 4 pixels, so each side must at least be a multiple of 4. A power of two from 4 upwards is always a multiple of 4, so the power-of-two rule covers both. This covers atlases, every map of a set (diffuse, normal, gloss, specular, roughness, metalness), dirt maps and dirt masks.

- **Zone strips may be any size, but they are not textures.** Zones of an atlas (for example door zone V1 at 1024 x 968, V3/V4 at 1024 x 56) are pieces of a power-of-two atlas (doors atlas 2048 x 1024).
- **Source images must be resized before use.** Images from a generator (1774 x 887, 1254 x 1254, 2172 x 724) are raw material. Resize them, or crop and place them into a power-of-two atlas at the atlas scale (100 px/m for stone), before they become a texture.
- **Check before delivery:** read the header of every `.dds`, `.tga` and `.png` meant for the pack (dds: height and width at bytes 12 to 20; tga: width and height at bytes 12 to 16). Anything that is not a power of two on both sides is blocking.
- **Measured on 19 Dec:** all `.dds` in `final_mod` and all our masks and atlases pass.

  Not power of two, all in `Textures/a_traiter`:
  - the door zone strips;
  - the previews;
  - the source images in `new textures` and `sources_chatgpt_vantaux`, among them `jerusalem_fort_breaks_atlas.png` at 1774 x 887, `jerusalem_fort_rubble_atlas.png` and `jerusalem_fort_dirtmap.png` at 1254 x 1254.

  They must not be compiled as they are.
