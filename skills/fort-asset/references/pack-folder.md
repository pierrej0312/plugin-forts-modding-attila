# The pack working folder

The final deliverable is a folder that mirrors the inside of the mod `.pack`. The author packs it and uses it in TEd / WCE and in game.

## What a building is made of (per building key)

Measured on vanilla `eastern_fort_*` buildings and on our kit:

- `<key>_tech.cs2.parsed` : the logic file (see the `fort-tech-file` skill).
- `<key>_pieceNN_destructNN.rigid_model_v2` : one model per piece and per destruction state, each with its LODs.
- Animation files for the transitions between states (walls) and for door leaves (gates).
- Textures referenced by the models: diffuse, normal, gloss/specular, dirt map and the per-building dirt mask.

Pieces: `piece01` is the main body. On walls and towers the joint ends are `piece02` / `piece03`; on gates `piece02` is the door leaves and `piece03` / `piece04` the ends. Follow the piece list of the closest vanilla building.

## Rules

- One folder per building key, same names as in the tech file. A name mismatch breaks the building silently.
- Tower and gate: a single intact state. Wall: intact, damaged, destroyed, plus the two bridging-column buildings called by the destroyed state.
- Keep a `_TEST` copy of every tech file until the author approves installation. Never overwrite the kit's tech in place.
- Ship the `.blend` sources and the render sheet next to the pack folder, not inside it.

## Measured on the author's pack (14 December 2026)

- In-pack layout: `RigidModels\Buildings\<key>\` for the building files, `RigidModels\Buildings\Textures\` for the `.dds`, `db\battlefield_buildings_tables\` and `db\models_building_tables\` for the two tables.
- Models reference textures as `rigidmodels/buildings/textures/<name>.dds`.
- Two db tables are needed per key: `battlefield_buildings` (20 columns) and `models_building` (key, display_path, model_file `buildings\<key>\<key>_tech.cs2.parsed`, int, then EF-line and docking-line lists). See `working-models-layout.md`.

## To confirm before the first real pack (not verified)

- Exact in-pack paths for buildings and textures: read them from the vanilla pack with the pack tool and copy the layout; do not guess.
- Database tables needed for a new building key to appear in TEd / WCE.
- Whether a movie-type pack is required for the editor to see the assets.

Record the answers here once measured.
