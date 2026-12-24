---
name: fort-textures
description: Checks that every texture and atlas used by a fortification asset has its complete set of maps (diffuse, normal, specular, gloss map, plus dirt map and masks), lists what is missing, and prepares a textures_to_work folder with a brief, the atlas layout and a UV template for the artist; also decides when a model needs a new atlas or texture. Use when asked "are the textures complete", "what is left to paint", "do we need a new atlas", "prepare the textures to work on", or before any export of an asset.
---

# Texture sets

The modelling rules live in this plugin; the textures are painted by hand by the author. This skill makes sure nothing is missing and that the artist receives exactly what is needed to paint it.

Never invent a map type or a shader setting. The set below is what vanilla materials reference; read `references/texture-sets.md` before telling anyone which maps the game needs.

## The set to check, per material

Measured on vanilla `eastern_fort_straight` (stone and rubble materials): **diffuse, normal, specular, gloss_map**. The stone material also references a **dirt map**, a per-building **dirt mask** and a **mask**. No roughness or metalness map appears in the vanilla fort materials measured so far; do not ask for them unless a vanilla material is found that uses them.

## Workflow

1. **Inventory.** Run `scripts/atlas/texture_inventory.py <work_dir> <texture_dirs...>`. It groups files by name, reports complete and incomplete sets, and fills `<work_dir>/textures_to_work/<name>/` for each incomplete one with a `TO_PAINT.md` brief and the diffuse to start from.
2. **Cross-check with the models.** List the texture paths each exported model references and verify that every one exists in the pack folder with its whole set. A model that still points at vanilla textures is reported, not silently accepted.
3. **Does the asset need a new texture or atlas?** Yes when it has a material no existing atlas zone covers (a new stone, a tiled roof, plaster, metal fittings), when a zone would be stretched or repeated visibly, or when texel density would fall more than 15 percent under the kit scale. Prefer adding a zone to an existing atlas only if no model already delivered uses the space; otherwise create a new atlas.
4. **Prepare the brief for a new atlas** in `textures_to_work/<new_name>/`: a layout file copied from `assets/atlas_layout_template.json` and filled in (zones, size in metres, pixels per metre, tiling direction, V rule), a UV template image exported from the model (wireframe of the UVs over the zones, same size as the atlas), reference photos, and the list of maps to deliver.
5. **Provisional textures are labelled provisional.** A generated or placeholder diffuse may be used to render sheets; say so on the sheet and list it in `textures_to_work`.
6. **Report**: complete sets, sets to paint with the missing maps, new textures requested and why, models still pointing at vanilla textures.

## Rules for the artist (repeat them in every brief)

- Every map of a set has the same size and the same layout as its diffuse.
- Never move or resize a zone of an atlas once a model uses it.
- The top and the bottom of the useful height of a field zone (tower stone, curtain, foundation) are a continuous bed joint: these zones repeat in slices on high walls `[working rule]`.
- Keep the pixels-per-metre scale of the kit (MK1212: stone 100, wood 200, door leaves 113.8).
- Break and rubble atlases are used at a fixed world scale (one break image covers 20.48 x 10.24 m, one rubble image 20.48 x 20.48 m).
- Transparent pixels of the stone atlas come out BLACK in the compiled DXT1, whatever colour is painted under them, and the stone material shows that black: the arrow slits and other darkened openings use one such texel of band P9, at (U 0.4844 ; V 0.9473, V from the top). Keep it transparent. Measured on 24 Dec 2026 (`fort-asset/references/findings-december-2026.md`, section 16).
- The chain band must contrast with the tower stone, otherwise corner chains do not read from afar.
- The dirt map must be clearly darker than the stone, otherwise the dirt mask has no visible effect.

## Files

- `scripts/atlas/texture_inventory.py` : inventory and `textures_to_work` preparation (no Blender needed).
- `scripts/atlas/atlas_layout_mk1212.json` : a real, complete layout to copy from.
- `assets/atlas_layout_template.json` : empty template for a new atlas.
- `scripts/gh2/uvimg.py` : draws the UVs of a model over an image, to produce the UV template.

## When the author repaints an atlas (14 December 2026)

- The author's textures live in the Assembly Kit `Textures` folder: read them, never write there. Find the file by its date, say which file and which date you took, and compare it with the copy the renders use (size, alpha, mean colour per band) before applying it: the layout and the alpha must be identical, otherwise UVs and the transparent block of the darkened slits no longer match.
- `atlas_pierre_swap.py -- <atlas.png> <blend> ...` replaces the stone atlas packed in the base blend and in every `*_sale.blend`; no model is rebuilt (the game files name the texture, they do not contain it). Keep the previous atlas (`user_v1`, `user_v2`, ...) and a copy of the base blend.
- Then show the result: the whole citadel from the four corners and from above, and the kit pieces side by side, outside face and city face (`kit_cote_a_cote.py`). Frame so that nothing is cut: distance at least 1.08 x the width of the row with a 35 mm lens.

**Every texture is a power of two on both sides** (256, 512, 1024, 2048, 4096; author, 19 Dec 2026). A source image of another size is resized or placed into a power-of-two atlas before it is used. See `references/texture-sets.md`.

## Texture names of the Jerusalem fort kit (author's convention, 5 Dec 2026) (restored in 0.9.3 from 0.7.9)

The author keeps his source textures as 32-bit `.tga` in the Assembly Kit, `raw_data/art/battle/land/models/architecture/crusader/Textures/`, named `<set>_<map>.tga` (maps: diffuse, normal, gloss_map, specular, plus his working maps). Models point to `rigidmodels/buildings/textures/<set>_<map>.dds`.

- His atlases: `jerusalem_fort_stones_atlas` (2048 x 4096), `jerusalem_fort_floor_atlas` (2048 x 1024), `jerusalem_fort_wood_atlas` (1024 x 1024).
- By the same pattern, first proposed and now real names called by the models: `jerusalem_fort_breaks_atlas`, `jerusalem_fort_rubble_atlas`, `jerusalem_fort_doors_atlas`, `jerusalem_fort_dirtmap`, and one dirt mask per building `<key>_dirtmask` (a bridging column takes the mask of its wall; DXT5 with mipmaps, grey in RGB and in alpha, like his `jerusalem_citadel_bastion_dirtmask`). `jerusalem_fort_corners_atlas` is dropped: the chains read band P9 of the stone atlas since 16 December (`uv-atlas.md`). Building keys start with `crusader_` since 14 December (`working-models-layout.md`).
- **Look in the Assembly Kit for the author's own textures before naming anything**: the first retargeting used names of ours (`jerusalem_citadel_*`) that he never used there.
- `retarget_textures.py` writes these names on the delivery copy and `masks_dds.py` extracts the masks; read every model back afterwards and list diffuse and mask per mesh. `chaines_rmv2.py` runs after it (`check-pitfalls.md`).
