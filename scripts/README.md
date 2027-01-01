# Pipeline scripts

Reference implementation of the rules, as used on the MK1212 Jerusalem kit. Blender 4.3 Python, run headless. Comments are in French.

**Not portable yet**: absolute paths (`/root/w/...`), the Blender venv path and the Jerusalem keys are hard-coded. Read them to see how a rule is implemented; parametrising them per kit is planned for v0.2.

## Typical chain for one asset

```
KIT=<kit>  python kit2/<asset>2.py -- <base.blend> <out.blend>      # volumes, booleans, decor, UV, chains
           python kit2/tech_<asset>.py                              # test tech file (never the kit's tech)
KIT=<kit>  python kit2/verif_s.py                                   # geometry, UV, platforms on floor
           python kit2/controle_tech.py -- <out.blend> <tech>       # emitters with recess, pipes free
           python kit2/kit2_salissures.py -- <out.blend> <dirty.blend> <collection> <mask.png>
           python kit2/chaine_sale.py -- <dirty.blend>              # dirt on corner chains
KIT=<kit>  python kit2/rendu_s.py sale                              # render sheet views (env: VUES, ECH, PCT)
```

Each script ends with `os._exit(0)`.

## Map

| File | Role |
|---|---|
| `gh2/gh2_build.py` | primitives with roles (`prism`, `box`, `arch_cut`, `drop_arch`, `pyramid`, `open_box`), exact `boolean` |
| `kit2/kit2_lib.py` | `finish` (cuts, roles to UV zones, seams, stone and walkway split), `anneau` (arch rings), `to_object` |
| `kit2/kit2_bois.py` | timber: `membre`, `membre_y`, `couverture`, `panneau` |
| `kit2/phys_chute.py` | rigid-body simulation of every fall (Bullet), called by `tech/kit_destruction.py` when `KD.PHYS` is set; `merge_buried` gathers the blocks under the final heap |
| `kit2/anim_controle.py` | quick frame-by-frame check of a fall: largest move and rotation in one frame, jumps, distance to the next state on the last frame |
| `kit2/tech_cit_rampe.py` | destroyed state whose rubble is a scree ramp up to the platform behind: one planar platform polygon and a collision wedge |
| `kit2/kit2_cfg.py` | list of kits and file locations (`KIT` environment variable) |
| `kit2/straight2.py` | straight wall and its variants (roof, hoarding, narrow, stairs, teleport doors) |
| `kit2/tower2.py` | current tower and end towers |
| `kit2/tower_corner2.py` | corner tower with guardhouse extension |
| `kit2/gateway2.py`, `gate_damascus2.py` | gates |
| `kit2/vantaux_ref.py`, `gh2/gh2_porte.py` | door leaves |
| `kit2/kit2_salissures.py`, `chaine_sale.py` | dirt mask bake, dirt on chains |
| `kit2/verif_s.py`, `controle_tech.py`, `mesure2.py`, `verif_col.py` | checks |
| `kit2/tech_*.py` | test tech generators per asset |
| `kit2/destr2.py`, `bouts2.py`, `colonnes2.py`, `etats.py` | wall destruction states and bridging columns |
| `kit2/coupe_tour.py`, `tour_detruite_apercu.py` | break-surface rules and the blade check |
| `tech/cs2rw.py` | read and write `.cs2.parsed` |
| `tech/kit_fort_logic.py` | tech generator: platforms, outline, collision, pipes, emitters, EF lines |
| `clean/clean_geo.py`, `cmpvis.py`, `roundtrip.py` | clean imported models, prove visibility unchanged, rmv2 round trip |
| `van/*.py` | measure and render vanilla buildings |
| `atlas/atlas_layout_mk1212.json` | stone atlas zones |

## 0.7.0 (7 December 2026)

`tech/kit_destruction.py`, `kit2/destr2.py`, `kit2/colonnes2.py` and `kit2/bouts2.py` are the versions with the simulated falls, the irregular blocks (grid with moved corners) and the scree ramp (`rampe` key); the 0.6 versions are in `kit2/archive/*_v0_6_avant_physique.py`. `kit2/kit2_cfg.py` in this folder is still the 0.6 list of kits: the citadel kits and their `rampe` / `physique` keys are not in it, nor are the citadel builders (`cit_*.py`).

## Solid blocks and court stairs of a citadel (13 Dec 2026)

| Script | Role |
|---|---|
| `kit2/draft_tech_dump.py <key>` | platforms, pipes, EF lines (grouped by action and direction) of a draft tech file |
| `kit2/draft_sections.py -- <key> <h1,h2,...>` | horizontal sections of a draft model at the given heights (outlines in game coordinates) |
| `kit2/cit_bloc.py` (KIT=citadel_m12 / citadel_massif) | solid block from a world polygon: parapets cut out of the block, battered base, door with porch, landing, stair well, joint tiles |
| `kit2/tech_cit_bloc.py <name> <folder>` | its tech file from the draft tech (same frame) |
| `kit2/cit_e1.py`, `kit2/tech_cit_e1.py` | straight court stair against a wall |
| `kit2/stray_scan.py` | objects with a vertex further than 100 m from the origin |
| `kit2/floating_groups.py` | groups of mesh islands that touch no other part of the model (tolerance `TOL`, 0.03 m); does not see a thin part that is still attached at one end |
| `kit2/uv_scale_scan.py` | stone faces above ground whose texture scale is off 100 px/m by more than `K` (2.5) on an edge |
| `kit2/uv_collapsed_scan.py` | faces whose UV has no height or no width and that a ray reaches from outside; one-texel faces (darkened slits) are skipped |
| `kit2/uv_review_assembled.py` | the two UV scans over every posed citadel building at once, with a visibility test against the neighbours and the ground; writes `/tmp/relec/faces.json` (part, face, visible share, which building hides it) |
| `kit2/controle_rmv2.py` | the floating-group and collapsed-UV checks on delivered `.rigid_model_v2` files (LOD 0); for each floating group: gap to the rest and whether its top is covered |
| `kit2/cit_table_pose.py` | pose table of the citadel from `cit_ensemble.POSE` (origin, angle, world position of two local points, local footprint) |
| `kit2/cit_voisins.py`, `kit2/salissures_voisins.sh`, `kit2/cmp_uv.py` | dirt of one citadel building baked with its neighbours, and the proof that the models did not change |
| `kit2/tech_vantaux.py`, `kit2/meta_vantaux.py` | piece02 block of a gate tech and the 8 `.meta` files fitted to our leaves |
| `kit2/patch_uv_faces_de_bout.py` | UV repair of wall end faces on a blend that cannot be rebuilt (m10b) |

## 0.8.0 (18 December 2026)

Scripts copied as they ran on 18 December (same absolute paths as before; read before running).

- **LODs:** `kit2/lods_rmv2.py` (repro mode); `kit2/fixlod_rmv2.py`, the final LOD pass, last step of every `refait_*.sh`.
- **Foundations and chains:** `kit2/fondations_rmv2.py` (`CREUSE=-18`; never on fallen blocks); `kit2/remonte_blocs_casses.py`; `kit2/chaines_rmv2.py`.
- **Falls:**
  - `kit2/phys_chute.py`: `coques` (sloping ground) and `friction_sol`;
  - `kit2/destr2.py`: `sol_pente`, earth bank behind a scree, floor of the scree;
  - `kit2/colonnes2.py`;
  - `kit2/anim_controle.py`: the end of a fall against the next state;
  - `kit2/anim_video.py`: the film of a wall, `VOISINS=1` for intact neighbours;
  - `kit2/bois_fin_de_chute.py`, `kit2/aplatit_bois.py`.
- **Ground-level wall:** `kit2/cit_mur.py` (`terre` in the config), `kit2/tech_terreplein.py`, `kit2/sol_terrain.py` (material 86), `kit2/refait_terreplein.sh`.
- **Gates:** `kit2/v4_faces_coupees.py` (V4 zone on cut faces of broken leaves), `gh2/gh2_build.py` (`GH_HALF`), `kit2/gatehouse_bouts2.py`, `kit2/gate_damascus2.py`, `kit2/tech_gatehouse3.py`, `kit2/tech_damascus3.py`, `kit2/refait_gatehouse.sh`, `kit2/refait_damas.sh`.
- **Citadel:** `kit2/cit_coin.py`, `kit2/tech_cit_coin.py` (fixed filling blocks), the `cit_*` / `tech_cit_*` builders as of 18 Dec, `kit2/refait_mur.sh`, `kit2/refait_tour.sh`.
- **Dirt:**
  - `kit2/salissures/raccord.py` (followers, by slices);
  - `kit2/salissures/tout.sh`, stops on failure;
  - `kit2/transfert_masque.py`;
  - `kit2/install/mk_mask.py` (DXT5, alpha = grey, `.tga` with PIL).
- **Install:** `kit2/install/reorg.py`, `reorg_un.py` (keys `crusader_jerusalem_fort_...`), `wm_blend.py`, `wm_citadelle.py`, `wm_docs.py`.
- **Helpers:** `kit2/helpers/anim_fin.py` (last-frame poses), `rblend.py`, `rend2.py` (quick workbench renders); `kit2/fmt_stub.py` (loads the rmv2 format layer without Blender).

## 0.9.0 (23 December 2026)

**Read `MISSING_SCRIPTS.md` first:** the scripts and edits of 19 to 23 December that were lost with a workspace were recovered from the session transcript (0.9.1). They compile; none has been re-run.

- **Bridges (relief recipe):** `kit2/kit_pont.py` (model), `kit2/tech_pont.py` (logic: collision only), `kit2/pont_relief_cs2.py` and `kit2/cas2py.py` (relief `.cs2` for the Assembly Kit from `global_ground_10x10.CS2`), `kit2/refait_pont.sh`.
- **Elbow piece next to a gate:** `kit2/coude_geo.py` (geometry shared by model and logic), `kit2/cit_coude.py`, `kit2/tech_cit_coude.py` (asserts planar platforms, shared edges, foot edge on consecutive outline corners), `kit2/refait_coude.sh`; the oblique version that crashed the game is in `kit2/archive/*_porte_121.py`.
- **Tech corrections:** `kit2/tech_escalier_hors_contour.py`, `kit2/tech_porte_escalier_hors_contour.py` (court stairs taken out of the hard outline), `kit2/tech_terreplein_lignes_small_wall.py` (EF recipe of the vanilla small wall), `kit2/ef_parents.py` (EF `parent` index; control or fix).
- **Checks:** `kit2/controle_lods_uv_rmv2.py` (every LOD of an exported model: triangles, collapsed and stretched UVs).
- **Packs, db and map (`pack_map/`, pure python, run on the author's PC):** `packidx.py` (index of a pack: name, size, offset), `packbuild4.py` (rebuild a pack from `final_mod`, `REPLACE=1 DB=1 LISTES=<json of EF and docking lists>`), `packverif.py` (byte-by-byte read-back), `pack_filtre.py` (keep only some paths of a pack), `dbcodec.py` and `mb_read.py` (read `battlefield_buildings` and `models_building` tables), `dds_reduc.py` / `dds_applique.py` (drop the top mip of textures above 2048 px), `chmf.py` (decode the compiled height map), `cand135.py` (outlines of the neighbours of a pose, in TEd metres).
- `kit2/kit2_cfg.py`: keys `terreplein_corner`, `coude`, `pont*`. `kit2/tech_common.py` reads `Hull` from `tech/citadel_fort_geom.py`.

## 0.9.1 (24 December 2026): recovered scripts

- **Ground-level wall v2 to v4 and its corner:** `kit2/cit_mur.py`, `kit2/sol_terrain.py`, `kit2/tech_terreplein.py`, `kit2/kit2_salissures.py`, `kit2/colonnes2.py`; `kit2/kit_biais_terre.py`, `kit2/coin_tp_etats.py`, `kit2/tech_corner_terreplein.py`, `kit2/refait_corner_terreplein.sh`.
- **Joints:** `kit2/jonctions_plateformes.py` (citadel), `kit2/gatehouse_jonction_bouts.py`.
- **Checks:** `checks/lod_audit.py` (each LOD against LOD 0), `checks/chute_readback.py` (last frame of a fall against the next state).
- **Map and crash helpers (`pack_map/`):** `dumpctx.py` (registers and strings of a crash dump), `desas.py` / `desas2.py` (disassembly around an address), `techdump.py`, `geo7.py` / `carte7.py` (compiled tile: buildings, outlines, plan), `plan_porte.py`.
- **`kit2/oneoff/`:** the hand corrections of installed files, kept as records.


## 0.9.3 (24 December 2026): dependencies found on the author's PC

Re-reading the first weeks of the work (22 Nov - 15 Dec) showed that several scripts of the plugin load files that were never committed. They were found in the author's folder `working_models/docs/scripts` (a copy of the scripts of 28 Nov - 4 Dec 2026) and copied here byte for byte. **They compile; none was run from the plugin.**

| File | Needed by | Note |
|---|---|---|
| `tech/meta_dust.py` | `kit_destruction.py`, `tech/kit_destruction.py`, `kit2/colonnes2.py`, `kit2/meta_vantaux.py`, three archived generators | reads and writes the animation `.meta` (dust zone, sounds, `EFFECT` entries): `parse`, `patch`, `remap_effects`, `retime`. The callers still load it from `/root/w/meta_dust.py`: change that path to the plugin's folder before running them |
| `tech/jerusalem_wall_kit.py` | `kit_destruction.py`, `tech/kit_destruction.py` (they execute its source) | Blender generator of the first straight wall (intact state, 5 LODs), version 2 of 29 Nov. Same remark on the `/root/w/` path |
| `atlas/mk1212_dds.py` | the texture chain (Photoshop PNG / TGA to the `.dds` formats read on `eastern_fort_*`) | needs `numpy`, `PIL`, `etcpak`, and `scipy` for one option |
| `atlas/bc1a.py`, `atlas/atlas_layout_mk1212.py` | `atlas/mk1212_dds.py` | the layout also exists as `atlas/atlas_layout_mk1212.json` |
| `tech/kit_final_logic.py` | `tech/kit_destr_logic_murs.py` (`solid_under`, `area_xz`) | first-kit version of 29 Nov |
| `tech/indestructibles.py` | `tech/kit_indestructibles.py` (`traiter`) | on the PC it is named `citadelle_indestructibles.py` (the session file was `cit/destr/indestructibles.py`); copied under the name the caller imports |

The same PC folder holds 152 `.py` files; about 90 file names are not in the plugin. They are the early drafts (plain-volume citadel `citadelle_*.py`, first kit `kit_*.py`, atlas mock-ups, leak checks, vanilla scans `geo/scan_escaliers_vanilla.py`, `atlas/verif_vanilla_convention_normal.py`, `atlas/verif_vanilla_2e_uv_masque.py`). They were not copied: most were replaced by `kit2/`. They live on the author's PC in `working_models/docs/scripts/` (checked 1 Jan 2027: `citadelle_indestructibles.py`, `geo/scan_escaliers_vanilla.py` and the two `atlas/verif_vanilla_*.py` are there). Look there before rewriting an old check.

`rmv2_format` (imported by `clean/roundtrip.py`, `kit2/etats.py`, `tech/kit_destr_logic.py`) is not a script of ours: it is a module of the Blender add-on `io_scene_rmv2` 1.22.4 (the author keeps the archive as `attila modding/reference/_rmv2_addon.tgz`). Put the add-on's folder on the Python path before running these three. `shapely` (`kit2/cit_coin.py`, `kit2/tech_cit_bloc.py`) and `minidump` (`pack_map/dumpctx.py`) are pip packages.

Check added to the release routine: every file a script opens or loads by path must exist in the plugin (search the scripts for `/root/` and for `spec_from_file_location`).

## 0.9.9 (24 December 2026): stepped bastions

- `kit2/refait_marche.sh <marche_up|marche_down> [nobuild]`: builder, dirt, chain dirt, export, LODs, texture names, -18 m foundations, LOD fix, into `lot_marche/<key>`.
- `kit2/marche_destr.py` (`KIT=marche_up|marche_down`, arguments `piece01` and / or `bouts`): damaged state, fall and end pieces with the wall chain at `levels = 2`. Needs `/root/w/eastern_fort_straight/game_files` (archive `reference/_efs.tgz` on the author's PC) and `meta_dust.py` on the path.
- `kit2/tech_marche.py <lot folder>`: tech built on the vanilla tech of the same building (expects it in `marche24/van/`); writes `listes_db_<kit>.json` beside the lot folder.
- `kit2/assemble_marche.sh <kit>`: copies the damaged files into the lot, then LODs, texture names, foundations and LOD fix on the new static models.
- `kit2/vue_rmv2.py -- <out prefix> "<views>" file...`: clay views of compiled models, break faces in brown.
- `checks/platform_points_on_floor.py -- <tech> <state index> <1> file...`: every platform point of one state against the LOD 0 of the given models.
Paths inside these scripts are those of the machine they were written on.

## 0.9.10 (24 December 2026): the two 90 degree corners

- `kit2/refait_biais.sh <biais_external_corner|biais_internal_corner|...>`: intact model of an angled or corner wall into `lot_biais/<key>` (needs `/tmp/van_angles.json`: the `ground_ad` line and first platform of the seven vanilla angled walls).
- `kit2/coin_etats.py <straight compiles folder> <output folder>`: broken states and falls of a corner composed from a straight wall. Environment: `SRC_KEY`, `COIN_KEY`, `COIN_KIND=ext|int`, `COIN_INTACT=<piece01 of the corner's intact model, final key names>` (re-entrant only), `COIN_SINK`. The two kit column folders must sit beside the straight's folder.
- `kit2/tech_coin.py <straight tech> <output tech>`: tech of the corner from the straight's tech. Environment: `COIN_KIND`, `COIN_ZC` (city side of the hard band, 10.5 for the kit straight), `COIN_ZG` (axis line, 5.0).
- The docking lines and EF lists of the `models_building` rows were written by hand on the PC at install time (figures in `findings-december-2026.md`, section 19).

## 0.9.11 (25 December 2026): the five 45 degree pieces, the corners redone

Folder `kit2/b45/`. The intact models come from `kit2/refait_biais.sh biais_<name>` then `reorg_un.py` (three files in `working_models/<key>/compiles`).

- `biais_cfg.py`: plan of the seven angled and corner pieces as two arms of the kit straight (`RAW`), and the docking lines of the vanilla rows (`VAN_DOCK`). `python3 biais_cfg.py` prints the frames.
- `biais_lib.py`: arms, clipping that returns the cut segments, caps of clipped blocks, riser, rubble blend, scree extension, bone merge, writers.
- `biais_etats.py <name> [<straight compiles folder>]`: damaged and destroyed states, two falls, end pieces and `.meta` files into `out/<name>/` (20 files). `NROT` = turning blocks kept per arm in the second fall (40). The two kit column folders must sit beside the straight's folder.
- `tech_biais.py <name> <straight tech> <out tech>`: tech of the piece, and `<out tech>.listes.json` (EF and docking lists of the `models_building` row).
- `assemble45.sh <name>`: the two above, copy into `working_models/<key>/compiles` (24 files), then the checks; log in `out/assemble_<name>.log`.
- `cmp45.py <frame> <anim model> -- <static>[@deg,tx,tz] ...`: a frame of a fall against static files, without Blender. `controle45.sh <name>` runs it on the six falls of a piece.
- `plat45.py <name|straight> [tolerance]`: platform points on a floor at the three states (`SANS_COLONNES=1` leaves the columns and broken ends out of the destroyed state).
- `vues45.sh <name> <cx> <cz> <azimuth> <distance>`: clay sheet of the three states (uses `kit2/vue_rmv2.py`). `video45.py -- <name> <out> <azimuth> <elevation> <distance> [width]`: film of the two falls (workbench); about 7 to 14 minutes per piece on two cores.
- `pack_map/cmp_fm_pack.py <pack>` (added to this folder on 1 Jan 2027; it carries the PC path of `final_mod`): every file of `final_mod` against the pack entry of the same name.

## 0.9.12 (26 December 2026): crash on fire lists, gate passages

- `checks/vfxcheck.py [all]`: every number of `vfx_att` / `vfx2_att` against the face count of the collision mesh of its state, on the tech files of the map (or of the whole crusader pack). Run on the PC shell (needs `packidx.py`, `cs2rw.py`, `collcheck.py`, the pickle of the compiled building list).
- `checks/vfxfix.py <key> ...`: rebuilds the lists (nearest emitter per face) from `final_mod` into a test folder.
- `checks/collcheck.py`: structure of the collision meshes (vertex numbers, edges, neighbour faces).
- `pack_map/mdmp.py <dump>`: exception, registers, modules and the stack words pointing into the game code, from a minidump.
- `pack_map/ramcheck.py`: hard outlines and no-go polygons met on the axis of each gate, 60 m outside and inside, with the terrain height.
- `kit2/oneoff/couloir_portes.py`: the widening of the passage of `gatehouse` and `gate_damascus`.

## 0.9.13 (27 December 2026): fort perimeter, walked stairs, solid bastion, cloths

- `checks/aihints.py <ai_hint_polyline_marker.markers>`: AI hint polygons of a compiled tile by type; exit code 1 without a fort perimeter (a siege map without it crashes at deployment when the player defends).
- `pack_map/mdmp2.py`: reader of a FULL dump (`procdump -ma`) with mmap: exception, registers, modules, any address of the process (`Dump.read`, `u32`, `cstr`). `pack_map/treelist.py`: reader of a compiled `tree_list.bin`. `pack_map/stairscan.py`: stairs of other mods in the packs of `data` (width, slope, polygons).
- Kit stair walls with the 4 m stair (cfg `esc4`): `kit2/straight2.py` (block `E4`), `kit2/kit2_bois.py` (`escalier4`, `abri(palier=...)`), `kit2/refait_esc4.sh <kit>` (intact models), `kit2/chaine_esc4.sh <kit>` (destruction, columns, ends), `kit2/assemble_esc4.sh <kit>` (final lot of 24 + 7 + 7 files), `kit2/tech_esc4.py` (tech of the three states from the installed straight tech), `kit2/col_esc4.py` (landing-side column), `kit2/hprobe.py` (top height of a rigid model at a point), `kit2/etats_esc4.py` (clay sheet of the three states). The chain needs on the machine: the vanilla eastern bridging column files (`/root/w/vanilla_bc`) and the installed folders of the straight walls (`esc4_27/ref`).
- Stair test pieces: `kit2/kit_essai_esc.py`, `tech_essai_esc.py`, `refait_essai_esc*.sh` (width in cfg `esc_w`).
- Solid square bastion: `kit2/kit_plein.py`, `plein_destr.py`, `tech_plein.py`, `refait_plein.sh`, `assemble_plein.sh`.
- `kit2/envers_rmv2.py -- <in> <out>`: underside for single-sided cloth meshes (reversed copy of each face, 1 cm against its normal).
- Not kept as a file: the one-off that made the door test piece (old door wall renamed, stair platforms made normal, outline closed); its recipe is in `findings-december-2026.md`, section 22.

## 0.9.14 (28 December 2026): exact poses, stair foot, gate ends, capture points

- `checks/poses.py <building_list.xml> [prefix] [skips]`: fort pieces whose TEd position is not a whole number or whose rotation is not a multiple of 45 degrees (run on the Jerusalem compile of 28 Dec: 90 pieces, the 3 known sub-millimetre offsets and one citadel piece listed).
- `pack_map/mapcheck1_24.py` then `pack_map/geo24.py`: the tile check as run on the author's PC for compile 24 (pack against compiled files, buildings and lite, keys without tech, deployment, then geometry helpers: poses of platforms and outlines in tile space, terrain under a point). They carry the PC paths and the compile number; `mapcheck1_N` writes `geoN.py` from `geo7.py`. The count of joined walkway pairs was run by hand with these helpers and is not kept as a file.
- `pack_map/packbuild5.py`: `packbuild4.py` plus `SET="key:field=value"` on one `battlefield_buildings` row. `packidx.entries` returns (name, size, offset). The mod and movie packs differ at byte 5: build each from its own source.
- `pack_map/capvan.py`: capture points of the vanilla maps by type. `pack_map/propmarkers.py`: reader of a compiled `prop_marker.markers`. `pack_map/blendcols.py`: collections of a .blend.
- `tech/fixes_28dec/`: `coude_pied.py` (cure of the elbow stair), `damas_passage.py` (cure of the gate end), `damas_contour28.py`, and the three elbow edits without effect (`coude_volee.py`, `coude_ground_ad.py`, `coude_couloir.py`). Each reads the installed tech in `final_mod` and writes a `_TEST` folder.
- `kit2/kit_biais.py` (option `lien`), `kit2/kit2_cfg.py` (entries `damas_ne`, `damas_sw`), `kit2/tech_liens_damas.py`, `kit2/mk_mask.py`: the two link pieces of the Damascus gate.
- `kit2/normcheck.py`, `kit2/aplat_rmv2.py`: big faces with averaged normals, detection and repair (27 Dec).

## 0.9.15 (28 December 2026, evening)

No new script. The causeway measures were read with `pack_map/chmf.py` (heights) and the three outline files of the compiled tile; a pack copy without leftover files is made by filtering entries as in `pack_map/pack_filtre.py`.

## 0.9.17 (29 December 2026): wide flat bridge

- `kit2/kit_pont.py`: cfg `pont` now reads `hw` (half passage), `claveaux` (voussoirs in relief, function `claveaux`, needs `kit2/p9_rows.json` = opaque rows of the 36 chain stones of the stone atlas), `ressaut` (depth of the face arches, step), `details` (string course, spouts, kerbs, course under the cutwater cap). Without these keys the six bridges of 16 m build as before.
- `kit2/kit2_cfg.py`: entry `pont_large`. `kit2/pont_relief_cs2.py`: fifth argument = half width of the relief (default 8.1; the script reproduces the installed 16 m `.cs2` byte for byte).
- `kit2/tech_pont_large.py <installed 16 m flat tech> <out>`: tech of the wide bridge. The tech step of `refait_pont.sh` (platform version of 21 Dec) is not the recipe in use since 22 Dec.

## 0.9.18 (29 December 2026, evening)

- `checks/bridge_widths.py <battlefield folder> [key substring]`: per bridge of a compiled tile, flat relief width and terrain-outline gap across the deck at five stations, go zone on the axis. Finds the sign of the rotation by itself (the one that puts the deck on the relief).
- `checks/map_budget.py <battlefield folder>`: load report of a map (counts against the vanilla maxima, model files, textures found in the packs of `data`, heaviest keys). Reads the packs read only; caches their index in `~/budget_idx.pkl`. Carries the author's PC paths.

## 0.9.19 (31 December 2026): db rows already in the pack

- `pack_map/packbuild6_db.py`: `SETS="key:field=value;..." python3 packbuild6_db.py <source pack> <out>` (twice: header, then write). Changes fields of existing rows of our `battlefield_buildings` table (`DBN=` for another table path) and copies every other byte of the pack. `packbuild4.py` and `packbuild5.py` only add missing rows.
- `pack_map/packverif_db.py <source pack> <new pack>`: 0 different block outside the table, then the changed rows field by field and the count of rows per category.
- `checks/platform_winding.py <tech> [...]` / `--fix <out_dir> <tech>`: platform polygons whose vertex order contradicts the stored normal; the fix reverses their vertex order and proves the rest of the file unchanged. `platform_normals.py` does not see them (it compares slopes).
- `pack_map/packbuild7_files.py`: `FILES="<entry in pack>=<file>;..." python3 packbuild7_files.py <source pack> <out>` (twice): replaces only the named entries, copies every other byte. `pack_map/packverif_files.py <source> <new>` lists the entries that differ. Unlike `packbuild4.py REPLACE=1`, nothing else of `final_mod` is taken.
- `kit2/tech_terreplein.py`: `ramp()` now lists its corners so that the polygons wind upwards.

## 1 January 2027: town quarters

- `town/` (own README): 26 street scripts, the FBX reader and sheets of the author's assets, the three scripts of the flat-roof house. Working copies of 29 and 30 December with the paths of the cloud workspace; comments in French.
- `pack_map/cmp_fm_pack.py` added (was only on the author's PC).
