# Facts about Total War: Attila measured in the files (MK1212 work, December 2026)

Everything here was read in game or Assembly Kit files, or in the game's code as documented by the authors of WCE (`warscape_community_editor/docs/re/`). A line marked **[in game]** was seen by the author in a battle (21 to 23 December 2026); the rest is not tested in game. Tags where given: `[measured]` read in files, `[code]` the game's code, `[doc]` a guide or a tool's documentation, not tried by us, `[hypothesis]`, `[open]`. Use these values before guessing; re-measure if a file says otherwise.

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
- **A rigid animated model** has one bone per moving group: every bone has parent -1 and frames in `parts[0].dynamic_frames`. Its `.anim` file must sit next to it with the same stem. 20 frames per second; our clips run 201 frames (10 s). Vanilla clips do not all have the same length: 201, 201, 199 and 101 frames on `eastern_fort_straight` `[measured]`.
- **The animated format has no dirt UV.** Dirt reads UV (0, 0), so that texel of every mask must be white.

## Textures
- **The compiled stone diffuse is DXT1 WITH a 1-bit alpha, and a transparent texel always decodes as black** `[measured]` (blocks read on 24 Dec 2026: 15 982 blocks of band P9 are in 3-colour mode with index 3, 1 244 of them mixing stone colours and transparent texels; 14 801 texels that are transparent and bright in the source `.tga` come out black and transparent in the `.dds`; see `fort-asset/references/findings-december-2026.md`, section 16). This replaces the earlier statement "compiled WITHOUT its alpha, transparent texels come out with their stored colour": the colour stored under a transparent texel of the `.tga` is discarded. What was seen on 18 December (black gaps between chain blocks) is what an opaque material shows on such texels: the stone material does not test the alpha `[hypothesis]`. The author's corner atlas is DXT1 with 59.7 % of transparent pixels and works in game on its own material (see `alpha-overlays-and-bob-files.md`). Dirt masks are DXT5, with the same grey in RGB and in alpha.
- **Vanilla textures** live in `data/models2.pack`. A mod may reference them without shipping them, for example `temp_barbarian_fort_grass_*`, `greek_fort_test_dirtmap`, `test_white`.
- **BOB also writes `<key>.agf`, `<key>_tech.agf` and `.model_statistics`** (plain text). The vanilla packs `models`, `models2` and `models3` contain none `[measured]`; the pack should therefore not need them `[hypothesis]`.

## Tech file (`_tech.cs2.parsed`, read and written by `tech/cs2rw.py`)
- **Pieces:** `piece01` is the wall; `piece02` and `piece03` are the 2 m end pieces, children of `piece01` (`parent = 0`). Each piece has its own states.
- **Platforms:** polygons with a normal and flags.
  - Walkway of `eastern_fort_straight`: `[0,0,0]`.
  - Every platform of the low wall, and the rubble of a destroyed wall: `[0,1,0]`.
- **Lines:**
  - hard outline: `hard01`, type 5, the same rectangle as the nogo;
  - `ground_ad`: type 26;
  - teleport pipes: type 30, in groups of three per door.
- **Docking lines and EF lists live in the db, not only in the tech.** The tech of `eastern_fort_straight` holds no docking line, but its `models_building` row does. See 'The `models_building` row' below. (The 0.8.0 text said there were no docking lines anywhere: wrong.)
- **Every EF line carries `parent`, the index of the platform that carries it** (same piece, same state; 100 % on three vanilla tech files). A tech derived from another wall keeps the other wall's indices: recompute them (`ef_parents.py`). Wrong indices crashed the loading of the map.
- **Several outlines in one piece** are named `outline01_hard`, `outline02_hard`, never `hard02` (BOB keeps only `hard01`).
- **Destroyed state of a wall:** it calls its two bridging columns through file references, the right one at x -10 with no turn and the left one at x +10 turned half a turn. On the small wall: x 0 and x 20.
- **Towers:** 6 type-30 pipes in 2 groups of 3. The vanilla destroyed tower (2 states) removes the pipes and keeps the base up to the walkway.
- **Gate leaves:** vanilla has 8 `.meta` files for `piece02`. Six hold sounds only (1 to 3 `SOUND_BUILDING`, at 0.01 to 0.27 s); `gate_closed` has 14 fire points, `gate_open` has 10. Ours are written from them by `meta_vantaux.py`, the fire points moved in front of our thicker leaves (`gate_closed`: the 7 on the city side moved back 0.28 m; `gate_open`: 0.25 m in front of each leaf face) `[measured]`. In the `.meta` of a normal, standing piece the game keeps only `SOUND_BUILDING` and drops `EFFECT`, `VOLUMETRIC_EFFECT` and `SOUND_TRIGGER` `[code]`: fire points placed there probably do not burn `[hypothesis]`. Format: `fort-asset/references/findings-22-30-november-2026.md`, section 5.
- **Category:** the massif with an open tunnel is `unbreachable_fort_wall`; its tunnel is walked **[in game]**. p1 (leafless) is `gate`. The category sets the ground tolerance of platform feet: 1.0 m for `fort_wall`, `unbreachable_fort_wall` and `bridge`, 0.1 m otherwise [code].

## Placement and pack
- **Walls and gates are placed by hand in TEd** (snapping rules of WCE, distance between centres and what is not known of TEd: `fort-asset/references/findings-22-30-november-2026.md`, section 11). Neighbours must meet exactly: same walkway height, crenels in phase (1 m crenels every 4 m, centred on x = 2 + 4k), no walkway break.
- **The author's pack is `crusader_models`.** He compiles with BOB, builds the packs, and types the db lines himself from files that say what to put in each field.
- **Our cities are custom, unique cities.** They never replace a vanilla city.

## Platform links (read in the game's code by the authors of WCE, `docs/re/platforms_and_bridges.md`)

- **Platform to platform (two buildings):** the two edges must have the same two corners, within 0.0141 m in plan and 0.1 m in height, run in opposite directions. Two aligned edges that overlap without the same corners are NOT linked, even with no visible gap. WCE draws a linked pair in blue and a gap in orange (Problems > Check platforms). **Symptom of a bad joint: ladders and siege towers dock, but nobody passes from them onto the wall, nor from one piece to the next** (seen in game by the authors of WCE with shifts of 0.2 to 1.2 units or a turn of about 1 degree) `[doc]`.
- **Platform to ground:** an edge links to the ground only if it runs between two CONSECUTIVE corners of a plain hard outline (0.0141 m in plan), with the ground within the category tolerance at both corners.
- The height of each corner is recomputed from the plane (vertex 0 + normal): the normal must be exact.
- A ground platform `[0,1,0]` has no region of its own in the navigation graph. **A ground platform inside a hard outline cannot be reached.**
- Kit joint: on the edge x = +-10 a kit wall has its corners at z 0.5 / 3 / 9, like `eastern_fort_straight` and `eastern_fort_gateway_e`. Any building that joins a kit wall has exactly these corners, no more, no fewer (the gatehouse had 0.5 / 2 / 3 / 7 and was linked to nothing).

## The `models_building` row (table version 3)

- Two lists per row: `EFLines` (name, action, start xyz, end xyz, unit direction) and `DockingLines` (six floats: x1, z1, x2, z2, direction x, direction z; the field names of the schema are misleading).
- `eastern_fort_straight`: 125 EF lines (63 intact + 62 damaged, the same as its tech; other readings give 55 for the intact state: on `piece01` alone, plus 4 on each end piece, in November, and 55 for the tech on 19 December; not re-measured) and 1 docking line (10 ; 0) -> (-10 ; 0), direction (0 ; -1). 153 vanilla rows have EF lines, 121 a docking line. Towers dock only on their wall ends. The 10 vanilla gateways each have TWO docking lines, `DockingLine_piece01_destruct01_line01` and `DockingLine_piece01_destruct02_line01`, both (0.126 ; 0.5) -> (-0.126 ; 0.5), direction (0 ; -1), 0.252 m long, 1 m in front of the leaves; two cinematic gateways have none `[measured, 24 Dec]`. Our four gates (`gateway`, `gatehouse`, `gate_damascus`, `citadelle_p1`) have ONE, `piece01_destruct01`, same values, and their `piece01` has one state; `gate_elbow` has one long line `[measured, 24 Dec]`. On `eastern_fort_gateway_e` every piece has two states (`destruct01`, `destruct02`): the row carries one docking line per state of `piece01`, two in vanilla, one for our gates `[measured, 24 Dec]`. The map loads and a ram breaks our gate with one line **[in game]**.
- **A gate without a docking line crashes the loading** (`Empire.Retail.dll+0x265a18`: the game reads the first docking line of the current state of a fort wall piece). Ours got the vanilla values: (0.126 ; 0.5) -> (-0.126 ; 0.5), direction (0 ; -1). After that the map loaded **[in game]**.
- Rebuild both lists from the tech whenever the tech changes. A docking line covers only the part of the face with nothing standing 3 to 12 m in front of it (measure on the assembled plan).
- A decorative wall (our `straight_narrow`) has no EF line and no docking line, in the db and in the tech.

## db tables and packs

- **A db table of a mod has a file name of its own.** Two packs with the same db path: only one table is read (in WCE the first mod listed wins). A map pack that carried an old copy of our tables hid all 69 keys of the kit.
- **Category of a tower decides what a capture does.** Attila destroys a `fort_tower` whose capture point is taken (official manual; vanilla towers have two states, 8 arrow emitters in the first, 0 in the second). A tower with one state only cannot collapse: it changes owner and keeps firing at its first enemy [in game, 31 Dec]. The MK1212 base pack (`1212compbuild_v2.pack`, 20 Dec 2026) moves the 30 vanilla towers from `fort_tower` to `gate` with 30 000 hit points and the same `gun_type`; our 9 armed towers set the same way fire for whoever holds them [in game, 31 Dec]. Not found anywhere else: no field for the firing side in `_kv_key_buildings`, in `capture_point_types` (key, name, icon), in the compiled capture locations (10 attributes), nor in the battle script interface (a building exposes `alliance_owner_id` read only; names read in `empire.retail.dll`).
- **Hit points in the MK1212 base pack** (vanilla 1 250 for nearly all): straight wall, internal corner, joiners and bridging columns 6 500; external corner 12 000; external grid-to-angled joiner and wall with doors 10 000; small walls and gates 3 750; square bastions 3 750 (eastern) or 6 500 (other families); towers 30 000; bridges unchanged. `ignition_threshold` and `destruct_thresholds` unchanged. Other mods rewrite the vanilla rows again (Bran AI, Realistic missile overhaul), never ours.
- A map pack holds the map only (`terrain\...`). Buildings and their rows live in the models pack.
- A key with db rows but no files in any loaded pack crashes the loading.
- Attila is a 32-bit process: a map that loads 1.6 GB of building textures is close to the limit. Textures above 2048 px were halved by dropping the top mip (no recompression). It was not the cause of the crashes met.

## Map frames (compiled tile and TEd)

See the `fort-siege-map` skill, section 1: TEd X = 2 x tile x, TEd Y = 2 x (1024 - tile z), tile z reversed against the model frame.
- **Bones of vanilla wall falls** (`.anim` files of `models2.pack`, read on 25 Dec 2026): first fall 8 on `eastern_fort_angled_joiner`, 16 on `eastern_fort_straight`, 29 to 34 on the six other angled and corner walls; second fall 30 on `angled_joiner`, 53 on the straight, 63 to 74 on the four joiners, 67 on the external corner, 100 on the internal corner. No larger count was read; whether the engine has a limit is `[open]`. Ours after 25 Dec: 24 then 74 on the kit straight, 14 then 53 on `angled_joiner`, 47 then 88 on every two-pan piece. `[measured]`
