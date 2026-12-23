---
name: fort-tech-file
description: Rules and tooling for the logic file of a Total War Attila building (the _tech.cs2.parsed) - platforms, pipes (teleports), EF lines, arrow emitters, hard outline, ground_ad, docking lines, collision, destruction states, geometry references. Use when generating, checking or fixing a tech file, when units cannot walk, climb or shoot on an asset, or when asked about "platform", "pipes", "EF lines", "arrow emitters", "docking lines", "collision".
---

# Tech file

The tech file is what makes an asset playable. Generate it **together with the model**, in a `_TEST` copy; never edit the kit's tech in place; nothing is installed without the author's approval.

Read `references/tech-elements.md` for the full list of elements and what our generator covers today.

## Rules

1. **Every platform point falls on a visible floor** (gap 0), and nothing stands within 2 m above a platform. Re-check after each rebuild.
2. **Every walkable place is at least 4.0 m wide.** A narrower passage is unplayable: remove its platform and find another circulation (corner tower: the 2 m timber walkway was dropped, the 5 m tunnel does the job). Do not "almost" comply.
3. **A place that is not for walking gets no platform**, and its collision is raised to cover it.
4. **Pipes (teleports)**: copy the vanilla grouping (six type-30 pipes in two groups of three for a tower or a door wall). Entry in front of a modelled open door with more than 2 m free behind it; exits on the threshold of a modelled bay, free of obstacles for 2 m. Vertex order: entry far (ground), entry near (0.5 m up), exit a, exit b.
5. **Arrow emitters sit on modelled slits**: one emitter per firing slit, recess of 0.2 to 0.8 m in front of each, normal pointing outward. Moving a slit moves its emitter.
6. **Hard outline and no-go zone** follow the real footprint, talus included; redo them when a tower grows at the rear or a stair is widened.
7. **EF lines**: generated from the platform rings; none within 30 cm of timber, none inside a stair well. A walkway edge without a lip has no low-wall line.
8. **Collision** covers the visible mass, roofs included; say when it is an approximation. When a stair or landing changes size, move the collision with it: collision faces only hold indices and edges, so moving its vertices is safe.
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

## Tools

- `scripts/tech/cs2rw.py` : read and write `.cs2.parsed`.
- `scripts/tech/kit_fort_logic.py` : generator (`build(key, B)` from platform rings, hard outline, collision boxes and polygons, pipes, emitters).
- `scripts/kit2/tech_tours2.py`, `tech_damas2.py`, `tech_escalier.py`, `tech_tour.py` : worked examples.
- `scripts/kit2/controle_tech.py -- <blend> <tech>` : emitters with recess, pipes free.
- `scripts/kit2/verif_s.py` : platform points on floor, EF lines against wood.
- `scripts/van/dump_tech.py` : dump a vanilla tech file to compare.

## Reporting

Always give: platforms, platform points on floor (n of n), pipes free (n of n), emitters with recess (n of n), EF line counts, and what was approximated. Also give: joints with each neighbour (shared edges, n expected / n found), foot edges on consecutive outline corners, EF lines on their parent platform (n of n), db lists rebuilt. State that nothing was tested in TEd or in game until it has been; before an in-game test read the `fort-siege-map` skill.
