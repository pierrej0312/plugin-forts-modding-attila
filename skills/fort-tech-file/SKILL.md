---
name: fort-tech-file
description: Rules and tooling for the logic file of a Total War Attila building (the _tech.cs2.parsed) - platforms, pipes (teleports), EF lines, arrow emitters, hard outline, ground_ad, docking lines, collision, destruction states, geometry references. Use when generating, checking or fixing a tech file, when units cannot walk, climb or shoot on an asset, or when asked about "platform", "pipes", "EF lines", "arrow emitters", "docking lines", "collision".
---

# Tech file

The tech file is what makes an asset playable. Generate it **together with the model** (once the layout is approved: during a layout study, volumes come first and no tech is made), in a `_TEST` copy; never edit the kit's tech in place; nothing is installed without the author's approval.

Read `references/tech-elements.md` for the full list of elements and what our generator covers today.

## Rules

1. **Every platform point falls on a visible floor** (gap 0; on a stair up to 12.5 cm, because each step crosses the platform slope at its middle `[measured]`), and nothing stands within 2 m above a platform. Re-check after each rebuild.
2. **Every walkable place is at least 4.0 m wide.** A narrower passage is unplayable: remove its platform and find another circulation (corner tower: the 2 m timber walkway was dropped, the 5 m tunnel does the job). Do not "almost" comply.
3. **A place that is not for walking gets no platform**, and its collision is raised to cover it.
4. **Pipes (teleports)**: copy the vanilla grouping (six type-30 pipes in two groups of three for a tower or a door wall). Entry in front of a modelled open door with more than 2 m free behind it; exits on the threshold of a modelled bay, free of obstacles for 2 m. Copy the number of points and their order from the closest vanilla pipe `[measured]`: **door wall, 4 points** (`eastern_fort_straight_with_doors_a`): entry far (ground), entry near (0.5 m up), exit a, exit b; **tower, 8 points** (`eastern_fort_tower_c_straight_with_extension`): outside at ground, threshold, end of the corridor at ground, three hidden points upstairs at floor + 0.28 m inside the mass, exit a, exit b. Only the last two are exits. (Vanilla corner tower: 3 points. Vanilla end towers and simple gateway: no pipe.) Our towers, and our gates that have pipes, use 8 points `[author's decision]`; the 4-point pipes of our first towers are obsolete.
5. **Arrow emitters sit on modelled slits**: one emitter per firing slit, recess of 0.2 to 0.8 m in front of each, normal pointing outward. Moving a slit moves its emitter.
6. **Hard outline and no-go zone** follow the real footprint, talus included; redo them when a tower grows at the rear or a stair is widened.
7. **EF lines**: generated from the platform rings. On a 15 m walkway: a first row 1 m inside the outer platform edge, slots 0.5 m long every metre, actions 19 / 18 / 21 / 20 on a 4 m period in phase with the crenels, then two rows of action 3 one and two metres further in, direction vector 0.38 outward `[measured]`. None inside a tower tunnel (vanilla has none inside the footprint of a tower `[measured]`), none within 0.7 m of a pipe exit (kit margin), none within 30 cm of timber, inside a stair well, on a landing facing a blank wall, or in a court facing a blind wall; rows stop before a corner; no slot astride two polygons `[working rule]`. A walkway edge without a lip has no low-wall line.
8. **Collision** covers the visible mass, stone roofs included; say when it is an approximation. A timber roof over a walkway: say whether it has a collision; it could block the shots of the defenders (not tested, `[open]`). When a stair or landing changes size, move the collision with it: collision faces only hold indices and edges, so moving its vertices is safe.
9. **Walls only**: intact, damaged and destroyed states each have their own platforms, lines and collision; recompute them when the breach changes. The destroyed state calls the two bridging-column buildings.
10. **Platforms go around holes** (stair wells): nobody walks above a void.
11. **Joints**: two platforms of two buildings are linked only by an edge with the SAME two corners (1.4 cm in plan, 10 cm in height). A kit joint has its corners at z 0.5 / 3 / 9 on x = +-10, no more, no fewer.
12. **Feet**: a platform edge meets the ground only between two CONSECUTIVE corners of a plain hard outline, terrain within 1.0 m (wall, unbreachable wall, bridge) or 0.1 m (other categories).
13. **Ground platforms `[0,1,0]` never lie inside a hard outline**; a walked stair in ground platforms stays outside it.
14. **EF `parent`**: each EF line points to the platform that carries it. Recompute after deriving a tech from another one.
15. **db lists**: after every tech change, rebuild the `EFLines` and `DockingLines` of the `models_building` row. **Every gate has a docking line** (crash at loading without it). A decorative wall has none of either.
16. **Several outlines** in one piece: `outline01_hard`, `outline02_hard`. No `ground_ad` across an open passage through a wall-category block.
17. **Neighbours**: the hard outline of a custom piece is checked against the outlines of every neighbour at its real pose: shared corners or a clear gap, 0 m2 of overlap.
18. **A place under which troops pass** (a sabat, a market dome, an awning) has no hard outline and no no-go ring over the passage.
19. **Fire emitters**: every number of `vfx_att` / `vfx2_att` is a face of the collision mesh of its state. Rebuild the lists whenever the collision mesh changes; a number beyond the face count crashes the game when the building burns (`scripts/checks/vfxcheck.py all` must report 0). [in game, 26 Dec]
20. **Gates**: at least 10.5 m between the two hard outlines in front of the leaves, as far as the front of the building; with 9 m the ram does not move. [in game, 26 Dec]
21. **A stair is made of NORMAL platforms inside a CLOSED hard outline** [in game, 26 Dec 2026]: flags `[0,0,0]` like the walkway (never the ground flag), several polygons per flight sharing their edges, a landing of at least 4 m, the foot edge between two consecutive corners of the outline, lane at least 4.0 m wide; 45 degrees is climbed. Read `references/tech-elements.md`, "Stairs that units climb".
22. **Teleports start on the ground in every vanilla file**; a pipe entering on a landing is untested. Do not promise it.
23. **The foot edge of a stair lies exactly on the end of the piece** [in game, 28 Dec 2026]: the hard outline has no notch there and has a vertex at each end of the foot edge, one of them shared with the outline corner of the neighbour. A foot set 0.3 m inside the piece, behind a notch of the outline, is descended but never climbed (elbow piece). Slope (36 to 45 degrees), one polygon or several per flight, `ground_ad` and the winding of the outline do not matter: read `references/tech-elements.md`, "Stair foot and gate ends".
24. **Platforms of one building never overlap** [in game, 28 Dec 2026]. At the end of a gate the joint piece owns z 0.5 to 3 and the main walkway starts at z 3: every stretch of the end edge has ONE owner polygon. An overlap of 1 m (passage z 2 to 7 over joint z 0.5 to 3 on `gate_damascus`) stopped every unit at the end of the gate; the WCE count of joined edges was right all along.
25. **A teleport entering on a landing is not used** [in game, 28 Dec 2026, door test piece]: units went to the towers. Entries on the ground only.
26. **Every platform polygon is wound upwards** [in game, 31 Dec 2026]: the normal given by its vertex order (Newell) has y > 0 and agrees with the stored normal. On the terre-plein ramp the 12 polygons of the straight wall and the 16 of the corner were wound downwards with an upward stored normal: the ground was drawn, the polygons were in the tech, and units stayed in the falling pose on the ramp. Slope was not the cause (vanilla small wall: 17 to 36 degrees). Run `scripts/checks/platform_winding.py` on every generated tech; `platform_normals.py` compares slopes only and does not see a reversed polygon.
26. **Hard outlines and no-go zones of a building are read from its tech when the battle loads**: a tech change needs new packs, not a new compile of the map. The compiled `non_terrain_outlines.xml` holds only the zones drawn in TEd.

## Tools

- `scripts/tech/cs2rw.py` : read and write `.cs2.parsed`.
- `scripts/tech/fixes_28dec/` : the small edits of 28 Dec as worked examples of changing one thing in an installed tech (`coude_pied.py` stair foot to the piece end, `damas_passage.py` overlap removed, `damas_contour28.py` outline end moved; `coude_volee.py`, `coude_ground_ad.py`, `coude_couloir.py` are the three edits that changed nothing in game).
- `scripts/kit2/tech_liens_damas.py` : tech of a one-piece indestructible link between a gate and a kit wall (platform corners of BOTH neighbours on its two ends).
- `scripts/checks/platform_winding.py <tech>` : platform polygons whose vertex order contradicts their stored normal; `--fix <folder>` writes a copy with those polygons reversed, nothing else changed. Vanilla files read: 0.
- `scripts/checks/platform_normals.py <tech>` : compares the normal stored in each platform polygon with its geometry (vanilla: equal within 0.004 degree); `--fix <folder>` writes a corrected copy. Run it on every generated tech: a generator that resizes a platform must rewrite its normal. Whether the game reads that normal is not known.
- `scripts/tech/kit_fort_logic.py` : generator (`build(key, B)` from platform rings, hard outline, collision boxes and polygons, pipes, emitters).
- `scripts/kit2/tech_tours3.py`, `tech_gateway2.py`, `tech_damascus3.py`, `tech_gatehouse3.py`, `tech_escalier.py` : worked examples (`tech_tours2.py`, `tech_damas2.py`, `tech_tour.py` are older versions with 4-point pipes). Shared helpers: `tech_common.py`.
- `scripts/kit2/controle_tech.py -- <blend> <tech>` : emitters with recess, pipes free.
- `scripts/kit2/verif_s.py` : platform points on floor, EF lines against wood.
- `scripts/van/dump_tech.py` : dump a vanilla tech file to compare.

## Reporting

Always give: platforms, platform points on floor (n of n), pipes free (n of n), emitters with recess (n of n), EF line counts, and what was approximated. Also give: joints with each neighbour (shared edges, n expected / n found), foot edges on consecutive outline corners, EF lines on their parent platform (n of n), db lists rebuilt. State that nothing was tested in TEd or in game until it has been; before an in-game test read the `fort-siege-map` skill.
