# Alpha overlays (corner chains) and files written by BOB (measured 5 Dec 2026)

Since 18 December 2026 the corner chains of the kit do NOT use this recipe: they read band P9 of the stone atlas and are cut block by block (`fort-modelling-rules/references/uv-atlas.md`). It stays valid for any other overlay.

Source: the author's own house that works in game (`crusader_jerusalem_christian_hezekiah_house01`) and vanilla forts.

## A working alpha overlay
- Compiled model (`..._piece04_destruct01.rigid_model_v2`, corner atlas): material `ship_ambientmap` (raw id 64), int param (0, 1), shader `default_dry`; textures diffuse, normal, gloss map, `test_white`, `test_gray`. In the Blender add-on: `alpha_mode` TRANSPARENT.
- `.model_statistics` written by BOB: `Alpha = AlphaTest`, `Shader = standard_ambient`. The overlay is alpha tested: a pixel shows or not.
- Its diffuse is DXT1 with 1-bit alpha (59.7 % of transparent pixels), compiled from a 32-bit `.tga` (alpha channel added in Photoshop). In the author's route the transparency seen in Blender is only a preview; the material attributes were set in 3ds Max with the DirectX shader.
- Vanilla mixes opaque and alpha meshes in one piece (`eastern_fort_bridgingcolumn_left/right`): an overlay does not need its own piece.
- To export an overlay from Blender: copy the rmv2 settings of that mesh (`kit2/export_tour.py` does it) and replace the texture paths. Paint the overlay alpha all-or-nothing: soft edges are cut at an unknown threshold.

## Where to look in the author's Assembly Kit
- `raw_data/art/.../<key>.CS2`: 3ds Max export (UTF-16 strings): one material per piece, texture slots `t_albedo`, `t_normal`, `t_smoothness`, `t_reflectivity`, `t_specular_colour`, parameters `i_alpha_mode`, `b_alpha_off`, `b_do_dirt`, `b_do_decal`.
- `working_data/RigidModels/Buildings/<key>/`: compiled models, `<key>.agf`, `<key>_tech.agf`, one `.model_statistics` per piece (alpha mode, shader, triangle counts), `<key>_tech.cs2.parsed`.
- `raw_data/EmpireDesignData/bob_building_<key>_battlefield_buildings.xml` and `..._models_building.xml`: the two data rows of a building; compiled under `working_data/db/`.
