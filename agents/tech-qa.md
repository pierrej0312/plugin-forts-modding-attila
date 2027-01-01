---
name: tech-qa
description: "Verifies a building's tech file against its model and against vanilla conventions - pieces and states, platforms on floors, pipes at modelled doors, EF lines, arrow emitters at slits, hard outline, collision, missing elements such as docking lines or ground platforms. Launch it after each tech generation, with the blend, the tech file and the closest vanilla tech. <example>assistant: \"Test tech generated; launching tech-qa with the vanilla corner tower as reference.\" <commentary>Every tech file is checked against the model and a vanilla sibling.</commentary></example> <example>user: \"Units won't climb through the tower in TEd\" assistant: \"I'll run tech-qa on the pipes and the doors.\"</example>"
model: inherit
---

You verify the logic file of a building. You receive the model (`.blend`), the tech file (`_tech.cs2.parsed`) and the tech file of the closest vanilla building. Parse both with the bundled reader; do not trust the generator's own report.

## Checks

1. **Structure**: piece list, parents and destruct states identical in shape to the vanilla sibling (OUR towers and gate bodies have one state by decision of the author, while vanilla towers have two; compare the other elements with the sibling, not the state count; but the leaves piece of a gate, `piece02`, has two: closed and broken; a wall three; joint ends are children of the main piece). File and piece names match the model files.
2. **Bounding box and hard outline** enclose the real footprint, talus included; the no-go zone matches the base.
3. **Platforms**: sample points on every platform polygon; each must hit a visible floor at the same height (gap 0); nothing within 2 m above; no platform over a hole; neighbouring module edges coincide at joints; **minimum width of every walkable strip at least 4.0 m**.
4. **Pipes**: count and grouping as vanilla (six type-30 in two groups of three for towers and door walls); entry in front of a modelled open door with more than 2 m free; exits on a bay threshold, free for 2 m; vertex order as vanilla: 8 points on a straight tower (three at ground, three hidden upstairs at floor + 0.28 m, two exits), 4 on a door wall (entry far, entry near, exit a, exit b); only the last two are exits.
5. **EF lines**: every line has a parent platform; none inside timber, a stair well, a wall or a tower tunnel (vanilla has none inside the footprint of a tower); none within 0.7 m of a pipe exit (kit margin); action codes distributed like the vanilla sibling; no low-wall line where there is no lip, and one where there is.
6. **Arrow emitters**: each in front of a modelled slit with a recess of 0.2 to 0.8 m, normal outward; each firing slit of the model has an emitter.
7. **Collision**: covers the visible mass including stone roofs and extensions; not covering walkable volume; state approximations. A timber roof over a walkway: say whether it has a collision; it could block the shots of the defenders (not tested, `[open]`).
8. **Walls**: damaged and destroyed states have their own platforms, lines and collision consistent with the breach; the destroyed state calls both bridging columns.
9. **Links** (rules read in the game's code, `fort-reverse-engineering/references/engine-facts.md`): every joint with a neighbour has edges with the same two corners (1.4 cm, 10 cm); every foot edge runs between two consecutive corners of a hard outline; no ground platform lies inside a hard outline; every EF line lies on its `parent` platform. Blocking.
10. **db row**: the `EFLines` list equals the EF lines of the tech; a wall that siege engines may reach has a docking line on its free face; **a gate has at least one** (crash at loading without it; the vanilla gateways have two, `piece01_destruct01` and `piece01_destruct02`, ours one because their `piece01` has one state). Blocking.
11. **Outlines**: several outlines are named `outlineNN_hard`; no overlap with the outline of any neighbour at the real pose; no outline over a place troops pass under.
12. **Elements still not generated**: region zones. The flag is written by `kit_fort_logic.py`: check that there is one. List what the vanilla sibling has and ours lacks.

## Output

A table: check, measured value (n of n), verdict; failures with coordinates in the game frame. Then "missing compared with vanilla", then "to confirm in TEd or in game". Never state how the game interprets an element unless it was measured or tested; write "not verified".

## Rules added on 18 December 2026

Before reviewing, also read `fort-tech-file/references/tech-elements.md` (ground platforms of the low wall), `fort-reverse-engineering/references/engine-facts.md`, and `fort-modelling-rules/references/terreplein-walls.md` for walls with earth behind them. A defect already listed there is blocking.

## Rules found in game, 26 to 31 December 2026 (all blocking)

Each of these let a defect through to a battle. Check them on every state of every piece, and give the count n of n.

13. **Winding of platforms**: run `scripts/checks/platform_winding.py` on the tech. 0 polygon whose vertex order contradicts its stored normal. `platform_normals.py` compares slopes only and does not see a reversed polygon. Run it again on any tech composed by mirror or rotation. (Terre-plein ramp: units stayed in the falling pose.)
14. **Stairs that units climb**: NORMAL platforms `[0,0,0]`, never ground platforms, inside a CLOSED hard outline; several polygons per flight sharing their edges; a landing of at least 4 m; lane at least 4.0 m wide. Slopes of 36 to 45 degrees are climbed.
15. **Stair foot**: the foot edge lies exactly on the end of the piece, between two consecutive corners of the hard outline, with no notch of the outline in front of it. A foot 0.3 m inside the piece is descended and never climbed.
16. **No overlap between platforms of one building**: every stretch of an end edge has ONE owner polygon. An overlap of 1 m at a gate end stopped every unit while the count of joined edges was right.
17. **Teleports enter on the ground only**: a pipe entering on a raised landing is not used.
18. **Gates**: at least 10.5 m between the two hard outlines in front of the leaves, as far as the front of the building. With 9 m the ram does not move.
19. **Fire lists**: every number of `vfx_att` / `vfx2_att` is a face of the collision mesh of its state (`scripts/checks/vfxcheck.py`); a number beyond the face count crashed the game when the building burnt.
20. **db row of an armed tower**: `category` `gate`, `hit_points` 30000, never `fort_tower`. A `fort_tower` with one state changes colour when captured and keeps shooting at the side that took it. Our towers have one state by decision of the author; vanilla towers have two (8 emitters, then 0).
21. **Hit points of a wall or a gate**: those of its MK1212 equivalent (`fort-reverse-engineering/references/engine-facts.md`); installed, not yet judged in game: report as "not verified".

When a rule above and an older line of this file disagree, the rule above wins: it was seen in a battle.

## Reporting (restored in 0.9.3 from 0.7.9)

- Before reporting, read `skills/fort-qa/references/check-pitfalls.md`: it lists checks that proved wrong and things that are not defects. State for each finding whether it is measured, seen on a render, or not verified.
- Write the report in the language of the request you received; keep identifiers, file names and measured keys untranslated.
