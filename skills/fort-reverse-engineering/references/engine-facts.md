# Facts about Total War: Attila measured in the files (MK1212 work, December 2026)

Everything here was read in game or Assembly Kit files. Nothing was tested in game unless stated. Use these values before guessing; re-measure if a file says otherwise.

## Frames and units
- Game axes: x east, y up, z north. Blender: X = -x, Y = -z, Z = y (a half turn about the vertical: left stays left).
- UVs: file v = 1 - Blender v.
- **Vanilla meshes store positions relative to the material `pivot`.** Ours store them in building space with pivot 0. Add the pivot before comparing positions.
- **TEd rotation of a building = 360 - its angle in the building frame.** Example: p2 at 280.224 degrees is rot 79.78 in TEd. Placement tables for the author give x, z, y, rotation, with a decimal comma.

## rigid_model_v2
- **Pure-python access:** the format layer of the rmv2 add-on (`rmv2_format.py`; `kit2/fmt_stub.py` loads it without Blender). Load then save is byte-identical; re-encoding a mesh with `raw_block = None` is identical too. After changing a mesh, reset its `bbox_min` / `bbox_max`.
- **Material ids met:** 68 default, 63 tiled_dirtmap, 86 terrain_blend (vanilla ground of the low walls, int_params `[(0,0)]`).
- **Texture slots:** 0 diffuse, 1 normal, 3 mask (`test_mask.dds`), 7 dirtmap, 8 dirt mask, 11 specular, 12 gloss map.
- **Paths** are written in zero-padded fields. A path can be renamed in place only if the padding is long enough (`install/reorg.py`).
- **The exporter computes tangents on triangles and quads only.** Triangulate n-gons at export.
- **LODs:** 5, at 100, 200, 400, 500 and 1000 m. An `_anim` model has one LOD.
- **A rigid animated model** has one bone per moving group: every bone has parent -1 and frames in `parts[0].dynamic_frames`. Its `.anim` file must sit next to it with the same stem. 20 frames per second; our clips run 201 frames (10 s). Whether the game needs that length is not known.
- **The animated format has no dirt UV.** Dirt reads UV (0, 0), so that texel of every mask must be white.

## Textures
- **BOB writes the stone diffuse in DXT1, which has no alpha.** Transparent texels come out with their stored colour, black in our atlas. Dirt masks are DXT5, with the same grey in RGB and in alpha.
- **Vanilla textures** live in `data/models2.pack`. A mod may reference them without shipping them, for example `temp_barbarian_fort_grass_*`, `greek_fort_test_dirtmap`, `test_white`.
- **BOB also writes `<key>.agf`, `<key>_tech.agf` and `.model_statistics`.** Whether the pack needs them is not verified.

## Tech file (`_tech.cs2.parsed`, read and written by `tech/cs2rw.py`)
- **Pieces:** `piece01` is the wall; `piece02` and `piece03` are the 2 m end pieces, children of `piece01` (`parent = 0`). Each piece has its own states.
- **Platforms:** polygons with a normal and flags.
  - Walkway of `eastern_fort_straight`: `[0,0,0]`.
  - Every platform of the low wall, and the rubble of a destroyed wall: `[0,1,0]`.
- **Lines:**
  - hard outline: `hard01`, type 5, the same rectangle as the nogo;
  - `ground_ad`: type 26;
  - teleport pipes: type 30, in groups of three per door.
- **Docking lines:** none in any vanilla `eastern_fort_*` wall or tower, nor in ours. Siege engines stop at the hard outline.
- **Destroyed state of a wall:** it calls its two bridging columns through file references, the right one at x -10 with no turn and the left one at x +10 turned half a turn. On the small wall: x 0 and x 20.
- **Towers:** 6 type-30 pipes in 2 groups of 3. The vanilla destroyed tower (2 states) removes the pipes and keeps the base up to the walkway.
- **Gate leaves:** clips with `.meta` files (sound, dust). We had no vanilla meta for leaves; we did not invent one.
- **Category:** the massif with an open tunnel kept the proposed db category `unbreachable_fort_wall`, and p1 is proposed as `gate`. Not tested in game.

## Placement and pack
- **Walls and gates are placed by hand in TEd.** Neighbours must meet exactly: same walkway height, crenels in phase (1 m crenels every 4 m, centred on x = 2 + 4k), no walkway break.
- **The author's pack is `crusader_models`.** He compiles with BOB, builds the packs, and types the db lines himself from files that say what to put in each field.
- **Our cities are custom, unique cities.** They never replace a vanilla city.
