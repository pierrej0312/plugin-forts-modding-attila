# Delivery gate and working method with the author (Dec 2026)

## Working method that avoided iterations
- Before building: list every open decision as a numbered question with a recommendation; the author answers by number. Record the answers in the rules doc the same day.
- One correction order agreed, then worked through; after each step: what is done, what is measured, what is only seen on a render, what is not done.
- Never present a guess about game behaviour as fact. Look for a working example first: the author's own compiled models in `assembly_kit/working_data/RigidModels/Buildings/`, their `.CS2` and `.model_statistics`, then vanilla.
- Never overwrite a delivered file: new suffix per version; keep a dated backup of every generator before a change.
- Nothing goes into the game folders or the author's pack without his approval.

## Before anything is added to the author's pack
A final render of every asset, with atlas and dirt:
- front and back of the intact state;
- inside of the tunnel (towers, gates);
- walls: film of the two falls (first, then second, at real speed) besides the contact sheets; a wall with arcades is shown from the court side too (asked by the author on 7 Dec 2026, not worded as a standing rule);
- gates: the broken door leaves, and the film of the leaves broken by the ram (asked by the author on 8 Dec 2026) (gate bodies and towers have no destruction state).

## Final folder for the pack
- one folder per asset with its models, clips and tech file;
- the `.dds` textures the models point to (check every path exists, including overlay diffuse, normal and gloss map);
- the two data files per building, as in the author's Assembly Kit: `bob_building_<key>_battlefield_buildings.xml` and `bob_building_<key>_models_building.xml` (to be confirmed by the author);
- not produced by our direct export: `<key>.agf`, `<key>_tech.agf`, `.model_statistics` (written by BOB). The vanilla packs `models`, `models2` and `models3` contain none `[measured]`, so the pack should not need them `[hypothesis]`.
