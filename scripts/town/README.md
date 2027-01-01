# Town quarters: working scripts (29 and 30 December 2026)

Working copies of the scripts that produced the street and house sketches of the Christian quarter of Jerusalem. They ran in a cloud workspace on data copied from the author's PC. **They carry the paths of that workspace (`/tmp/rues/`, `/mnt/user-data/...`) and read intermediate files (`*.pkl`, `*.npy`) written by the previous script of the chain: none runs as is.** Nothing they produced was tested in game. Comments and printed text are in French (written before a translation pass). Read `skills/town-quarters/` for the rules; read these to see how a figure was obtained.

Data they expect, all on the author's PC in `working_models/_analyse_maisons_29dec/`: `jer_map.json` (buildings of the compiled map), `footprints.json` (real footprint of 391 models from the collision of their tech), `paint_ch5_1280.npy` (painted streets, channel 5 of the raw `blend_map.tif`), `H_jer_513.npy` (height map, row = Y / 4, column = X / 4), `carte_quartiers.jpg` (real 19th century plan, 1.76 m per pixel).

## `streets/`, in the order of the chain

| Script | What it does |
|---|---|
| `common.py` | shared loads: map, cleaned paint, thin-plate warp of the real plan |
| `extract.py` | street segments of the real plan from the image (`segs.pkl`) |
| `warp2.py` | warp real plan to the author's map from landmarks; prints the east-west and north-south scales |
| `blocs.py` | footprints of the placed buildings in map coordinates (`blocs.pkl`) |
| `decoupe.py` | how the author cuts his blocks: house sizes, overlaps, packs, alignment, passages, courts |
| `axes2.py` | first proposal of secondary axes and lanes |
| `relief2.py` | the same proposal read on the relief (sections, packs, stairs) |
| `fin.py` | thin lanes: share of ground farther than one house depth from a street |
| `mix.py`, `mix3.py`, `mix7.py` | generator of the southern playable blocks; `mix7.py` is the retained version (old painted street band released, modules on slopes up to 11 m, houses first along stairs, street arches); `mix.py` and `mix3.py` are kept because later scripts read their output |
| `nord.py`, `nord2.py`, `nord4.py`, `nord5.py` | decor north of the Sepulchre street against the display rampart; `nord5.py` is the retained version (garden belt, dead-end lane to the rampart foot) |
| `hs7.py` | dressing around the Holy Sepulchre (modules, rocks to remove or push back) |
| `ouest.py` | room left between the Sepulchre street and the north rampart, west of the church |
| `ensemble.py` | overview of the three zones, writes `ensemble_modules.csv`, `ensemble_rues.csv`, `sud_arches.csv` |
| `cmp3.py`, `cmp4.py`, `cmpens.py` | comparison of the sketches with the streets of the real plan |
| `prof.py` | height profiles along lanes |
| `nw.py`, `gp.py` | reading of the real plan along the north rampart; where a garden path can go |
| `lined.py`, `bare.py` | length of stairs lined by houses on two sides, one side, none; why a side stays bare |

## `assets/`

- `fbxread.py`: pure python reader of a binary FBX 7400 (no Blender needed): objects, meshes, materials, sizes; writes `assets.json` and `mesh.pkl`. Written for `assets_christian_quarter.fbx` (120 objects, unit 1 = 1 cm, fronts facing +Z, Y up).
- `sheet.py`: numbered contact sheets of the assets (front and three-quarter view, width, height, depth in metres).

## `house/` (flat-roof house CHR-Z01-03)

- `chr_z01_03_plans_and_elevations.py`: sheet of plans and elevations, version 7, on the sizes of the author's assets.
- `chr_z01_03_acre_variant.py`: the Acre variant of the same body.
- `chr_z01_03_assembled_with_assets.py`: render of the house assembled from the author's meshes (several placement depths were guessed and render poorly: see the skill).
