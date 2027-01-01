---
name: fort-qa
description: Quality gate for a Total War Attila fortification asset before it is shown or delivered - scripted checks and review agents for geometry, UV and textures, dirt, tech file, playability, detail budget and fidelity to the reference. Use when asked to "check the model", "is it ready", "run the QA", "verify before delivery", or automatically at the end of any asset generation.
---

# QA gate

A model is shown only if every blocking item passes. Give the measured number for each line; never write "OK" without it.

## 1. Scripted checks

| Check | Threshold | Tool |
|---|---|---|
| Non-manifold edges after booleans | 0 | build log |
| Junctions of the assembly: level steps between two buildings at walkway height, slots between two buildings | 0 unexplained; the tool sees neither the alignment of vertical faces, nor the continuity of string courses and cornices, nor the crenel phase: look at these on a render | `audit_jonctions.py`, `audit_jonctions_analyse.py` |
| No geometry far from the building (vertex beyond 100 m, or below the foundations) | 0 object | `stray_scan.py` |
| No part of the model hangs in the air (a group of mesh islands that neither touches nor crosses the main body, leaves excepted) | 0 group, or each one explained (a part enclosed in a solid is hidden, not floating) | `floating_groups.py` |
| Texture scale of stone faces above ground (100 px/m expected on every edge) | no face off by more than 2.5, or each one explained (hidden against a neighbour, buried) | `uv_scale_scan.py` |
| No face with a UV collapsed in one direction that a ray reaches from outside (stripes) | 0 face, or each one explained; a model is scanned alone, so read the result in the assembled scene | `uv_collapsed_scan.py` |
| Citadel: the faces listed by the two UV scans, read in the assembled scene (neighbours and ground in place) | 0 face reached by a ray from outside, or each one explained | `uv_review_assembled.py` |
| Pieces that only exist as game files (bridging columns, broken wall ends): floating groups and collapsed UVs read on the `.rigid_model_v2` | 0 group that is not covered by the heap, 0 collapsed face above ground | `controle_rmv2.py` |
| Citadel: dirt level on either side of every junction, on visible faces of a common plane, per 2 m of height | no band off by more than 25 / 255 outside the parapet zone, or each one explained | `salissures_echantillons.py`, `salissures_compare.py` (fix: `salissures_raccord.py`) |
| Second fall of a wall starts from the damaged state | rays that differ: a few per face, never hundreds | `anim_depart.py` |
| Edges shared by 3 or more faces | 0 | `verif_s.py` |
| Vertices per position (stone) | at most 1.2 | `verif_s.py` |
| Faces seen from behind from outside | 0; a few hits tolerated on string-course ends, locate them | `verif_s.py` |
| Platform points on a visible floor | all, gap 0 | `verif_s.py` |
| Nothing within 2 m above a platform | 0 | `verif_s.py` |
| Emitters with a recess of 0.2 to 0.8 m | all | `controle_tech.py` |
| Pipes: entry before an open door, exits free | all | `controle_tech.py` |
| EF lines near timber | none within 30 cm | `verif_s.py` |
| Walkable width | at least 4.0 m everywhere, **junctions between platforms included**. Not concerned: a door that is only the entry of a pipe (3.08 m on our towers, 2.69 m in vanilla), and a polygon that is one slice of a wider walkway | measure the walkable corridor across the direction of travel, on platform rings and shared edges, not polygon by polygon |
| Joints with each neighbour of the assembly | shared edges with the same two corners (1.4 cm in plan, 10 cm in height): the expected number, 0 aligned edge left unlinked | assembled plan; WCE Problems > Check platforms |
| Foot of every stair, ramp and scree platform | edge between two consecutive corners of a hard outline; terrain within the category tolerance | asserts of `tech_cit_coude.py` |
| Ground platforms inside a hard outline | 0 | point-in-polygon on the tech |
| EF lines on their `parent` platform | all | `ef_parents.py` (control mode) |
| `models_building` lists against the tech | EF equal; at least one docking line on every gate (vanilla gateways have two, ours one) and one on every wall face meant for siege engines | compare the json list with the tech |
| Hard outline against the outlines of every neighbour at the real pose | shared corners or a clear gap; 0 m2 of overlap | plan check, body outlines included |
| Fire emitter lists (`vfx_att`, `vfx2_att`) against the collision mesh of their state | 0 number at or beyond the face count, one list per emitter | `vfxcheck.py` (`all` for the whole pack) |
| Collision meshes: vertex numbers, edges, neighbour faces | 0 fault | `collcheck.py` |
| Platform polygons wound against their stored normal, every state (and again after a mirror or a rotation) | 0 | `checks/platform_winding.py` |
| Platforms of one building overlapping in plan | 0 m2 | tech dump |
| Stairs meant to be climbed | normal platforms `[0,0,0]` inside a closed hard outline; foot edge on the end of the piece | tech dump, `fort-tech-file` rules 21 and 23 |
| Teleport entries | on the ground, none on a landing | tech dump |
| Armed towers in the db table | `category` `gate`, 30 000 hit points, 0 row in `fort_tower` | `pack_map/packverif_db.py` or the `.tsv` |
| db rows after a change | read back from the NEW pack, not from the `.tsv` | `pack_map/packverif_db.py` |
| Gates: width between the hard outlines in front of the leaves | at least 10.5 m to the front of the building | tech dump |
| UVs of the exported file, every LOD, triangle by triangle | 0 collapsed, 0 zero-area, stretch listed | `controle_lods_uv_rmv2.py` |
| Triangles at LOD 0 | same order as the vanilla equivalent | triangle count |
| Wall, damaged state: void under joint ends | 0 m | `mesure2.py` |
| Wall falls: simulated, no jump (2.5 m or 60 degrees in one frame) | 0 mesh | `anim_controle.py`, `anim_frames.py` |
| First fall: meshes of the last frame on the damaged state | all within 0.10 m | `anim_controle.py` |
| Second fall: meshes of the last frame on the destroyed state | all within 0.10 m, except the stumps replaced by the bridging columns (name them) | `anim_controle.py` |
| Travel of the blocks of the first fall | median 12 to 15 m; about 2 m means blocks stuck in the breach | `destr2` log, `travel m min/median/max` |
| Film of both falls between two intact neighbours, watched | no block held at the edge, nothing popping | `anim_video.py` (`VOISINS=1`) |
| LODs 1 to 4 against LOD 0, per material: UV stretch, density, dirt-mask stretch, normals, missing materials, corner chains present | 0 material worse than LOD 0; LOD 3 within 30 cm on 99 % of the surface | `fixlod_rmv2.py` run last; re-measure |
| Foundations | -18 m on the body of every building, at every LOD; fallen blocks not stretched below the ground | measure the compiled files |
| Dirt masks | `.dds` DXT5 with alpha = grey; `.tga` correlates with its `.dds` at 0.999 or more | `masks_dds.py`, compare |
| Every texture path cited by the installed models | found in `final_mod` or in a game pack | list paths, `packidx.py` |
| Texture sizes (atlases, every map, dirt maps, masks) | power of two on both sides (256 to 4096) | read the `.dds` / `.tga` / `.png` headers |
| Rubble heap against its platform (destroyed state) | median gap near 0, give min and max | ray casts on the heap mesh |
| Base (talus) at each junction with a neighbour | runs 0.3 m into the neighbour, no square end in view | assembly render |
| Break surface near a void | no stone underside within 0.6 m | `tour_detruite_apercu.py` method |

## 2. Review agents (launch in parallel, each with the files only, not the build conversation)

- `geometry-qa` : floating or broken geometry, flipped faces, doubles, blades.
- `uv-texture-qa` : stretched or repeated textures, wrong atlas zone, missing chains, dirt.
- `tech-qa` : platforms, pipes, EF lines, emitters, outline, collision against the model.
- `gameplay-tester` : widths, paths, siege engine access, interest.
- `art-director` : detail, coherence, fidelity to the reference, organisation of openings.
- `animator-3d` : every animated clip, for cost against vanilla and for look, with the frame-by-frame report and contact sheet of `scripts/kit2/anim_frames.py` for our clip and for the vanilla one.

Also run the texture inventory (`fort-textures`): an asset whose atlases lack normal, specular or gloss maps is not ready for a pack, and the missing maps must be listed in `textures_to_work/`.

An agent that reports a blocking item sends the work back to the modelling step. Re-run the scripted checks after every fix, then send the same agent back to re-check: on the first real run, half of the defects were found by the agents and not by the scripts (EF lines crossing the wells, stale collision, rubble floating over a well, a five-fold duplicated export).

For walls, run `geometry-qa` on the **damaged and destroyed exports** too, not only on the intact model.

## 3. By eye, on the render sheet

- Sheet rendered with atlas + dirt, compared with the reference image face by face.
- Openings in registers, aligned, symmetric.
- Corner chains on the main outer corners.
- No daylight above door leaves; no visible corridor end; no large black face.
- Joint ends and walkway dirty like the rest.
- Towers and gates: no destruction state produced.

## 4. Delivery report

Result first, numbers, remaining gaps with the reference, what is stylisation without source, what was approximated, and what was and was not tested in TEd or in game. Before the author tests a map, run the tile checks of the `fort-siege-map` skill. Keep previous versions; new files get a version suffix.

**Before saying an asset is ready, go through `references/defects-seen-by-the-author.md`**: the table of every defect the author found by eye in TEd, on a render or in game (44 rows and 10 found by measurement, 15 to 24 December, with cause, fix, rule and status) and its closing list "Look for these in TEd". A defect of that table seen again is blocking. The defects, remarks and refusals of the first weeks (22 November to 14 December: 150 rows from the author, 58 found by measurement, and 22 patterns that came back more than once) are in `references/defects-seen-by-the-author-22-nov-14-dec.md`: read its section 3 before showing a render.

Before writing or trusting a check, read `references/check-pitfalls.md` (checks that were wrong, known non-defects, review protocol).
