# The pack working folder

The final deliverable is a folder that mirrors the inside of the mod `.pack`. The author packs it and uses it in TEd / WCE and in game.

## What a building is made of (per building key)

Measured on vanilla `eastern_fort_*` buildings and on our kit:

- `<key>_tech.cs2.parsed` : the logic file (see the `fort-tech-file` skill).
- `<key>_pieceNN_destructNN.rigid_model_v2` : one model per piece and per destruction state, each with its LODs.
- Animation files for the transitions between states (walls) and for door leaves (gates).
- Textures referenced by the models: diffuse, normal, gloss/specular, dirt map and the per-building dirt mask.

Pieces: `piece01` is the main body. On walls and towers the joint ends are `piece02` / `piece03`; on gates `piece02` is the door leaves, `piece03` / `piece04` the ends, and on the gateway `piece05` is the vanilla oil box (our brattice). `piece05` has no animation in vanilla: a check that reports it missing is a false alarm. Follow the piece list of the closest vanilla building.

## Rules

- One folder per building key, same names as in the tech file. A name mismatch breaks the building silently.
- Tower and gate: a single intact state. Wall: intact, damaged, destroyed, plus the two bridging-column buildings called by the destroyed state.
- Keep a `_TEST` copy of every tech file until the author approves installation. Never overwrite the kit's tech in place.
- Ship the `.blend` sources and the render sheet next to the pack folder, not inside it.

## Measured on the author's pack (14 December 2026)

- In-pack layout: `RigidModels\Buildings\<key>\` for the building files, `RigidModels\Buildings\Textures\` for the `.dds`, `db\battlefield_buildings_tables\` and `db\models_building_tables\` for the two tables.
- Models reference textures as `rigidmodels/buildings/textures/<name>.dds`.
- Two db tables are needed per key: `battlefield_buildings` (20 columns) and `models_building` (key, display_path = the folder under which the editor shows the building, model_file `buildings\<key>\<key>_tech.cs2.parsed`, an integer, 1 on the author's rows, whose name is not in the Assembly Kit definition, then EF-line and docking-line lists; column order and vanilla values of `battlefield_buildings`: `findings-5-15-december-2026.md`, section 17). See `working-models-layout.md`.

## To confirm before the first real pack (not verified)

- Exact in-pack paths for buildings and textures: read them from the vanilla pack with the pack tool and copy the layout; do not guess.
- Database tables needed for a new building key to appear in TEd / WCE.
- Whether a movie-type pack is required for the editor to see the assets. The tutorial of Mr.Jox says yes: a movie pack with ONLY the db tables for TEd, a mod pack with everything for the game, the movie pack removed afterwards (it crashes the launcher) `[doc]`. Not tried in that form by us.

Record the answers here once measured.

## Measured since (19 to 23 December 2026)

- The questions of the section above are answered: in-pack paths as measured on the author's pack; two db tables per key, **with a table file name of our own** (a second pack with the same db path hides ours); both a mod pack (type 3) and a movie pack (type 4) are built, identical but for byte 5.
- The `models_building` row carries the EF and docking lists (see `fort-reverse-engineering/references/engine-facts.md`). They are kept in one json (`db_listes_*.json`) and written at pack time.
- Pack procedure, only when the author asks: `LISTES=<json> REPLACE=1 DB=1 python3 packbuild4.py <current pack> <out>` (twice: header, then write), `packverif.py <current> <out>` must report 0 error, then the current pack is renamed `.bak_<date>_<what>` and the new one takes its place. Editors, game and launcher closed. `packbuild` only adds or replaces: a removed building must be removed from the pack and from the db by name.
- **The pack builders never update a row that is already in the pack** (31 Dec): `packbuild4.py` and `packbuild5.py` add the rows of the `.tsv` whose key is missing, nothing else. To change fields of existing rows: edit the `.tsv` (it stays the reference), then `SETS="key:field=value;key:field=value" python3 packbuild6_db.py <current pack> <out>` (twice), and `packverif_db.py <current> <out>` must show 0 different block outside the table and only the rows and fields meant to change. Both packs, each from its own source.
- **db values of a new piece** (31 Dec): an armed tower is `category` `gate`, `hit_points` 30000, never `fort_tower` (see `engine-facts.md`, validated in game). Hit points of a wall or a gate are those of its MK1212 equivalent (6 500 for a straight wall, 12 000 external corner, 10 000 wall with teleport doors, 3 750 gates and square bastions); a piece without equivalent takes the straight wall's value. The wall values are installed, not yet judged in game.
- Bridges also need a relief `.cs2` and two rows in the Assembly Kit (see `fort-modelling-rules/references/bridges.md`).
- A building taken out of the packs is also deleted from the TEd scene: when the two corner blocks of `m7` were withdrawn (6 files and 2 rows in each db table), the author was told to delete their instances. What TEd or the game does with an instance whose model is gone is not known. `[hypothesis]`
