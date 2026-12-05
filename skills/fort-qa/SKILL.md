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
| Edges shared by 3 or more faces | 0 | `verif_s.py` |
| Vertices per position (stone) | at most 1.2 | `verif_s.py` |
| Faces seen from behind from outside | 0; a few hits tolerated on string-course ends, locate them | `verif_s.py` |
| Platform points on a visible floor | all, gap 0 | `verif_s.py` |
| Nothing within 2 m above a platform | 0 | `verif_s.py` |
| Emitters with a recess of 0.2 to 0.8 m | all | `controle_tech.py` |
| Pipes: entry before an open door, exits free | all | `controle_tech.py` |
| EF lines near timber | none within 30 cm | `verif_s.py` |
| Walkable width | at least 4.0 m everywhere | measure platform rings |
| Triangles at LOD 0 | same order as the vanilla equivalent | triangle count |
| Wall, damaged state: void under joint ends | 0 m | `mesure2.py` |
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

Result first, numbers, remaining gaps with the reference, what is stylisation without source, what was approximated, and the standing sentence: not tested in TEd or in game, nothing installed. Keep previous versions; new files get a version suffix.

Before writing or trusting a check, read `references/check-pitfalls.md` (checks that were wrong, known non-defects, review protocol).
