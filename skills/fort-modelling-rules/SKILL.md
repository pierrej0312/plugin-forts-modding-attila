---
name: fort-modelling-rules
description: Modelling rules for Total War Attila fortification assets in Blender - geometry by volumes and booleans, UV per atlas zone, arrow slits and openings, corner chains, wood, doors, dirt masks, detail budget. Use when modelling, reviewing or fixing a wall, tower, gate or citadel part, or when asked about "UV rules", "arrow slits", "corner chains", "dirt mask", "how should this be built".
---

# Modelling rules

Apply every rule from the first version of a model. Each one was paid for with an iteration on the MK1212 Jerusalem kit.

Frames: game is (x, y up, z depth). Blender is X = -x, Y = -z, Z = y. Deliver `.blend` files in Blender 4.3.

## Core rules (always)

1. **Closed simple volumes, then exact booleans.** Add solids (body, wings, talus, crown, brackets), subtract voids (passage, vaults, niches, slits). One watertight body. Never build face by face.
2. **Decor as separate pieces** laid on the wall without a hidden back face: archivolts, string courses, cornices, lintels. Arches are one continuous quad strip per arch.
3. **Never add about a hundred small volumes to one boolean union** (111 merlons broke the exact boolean elsewhere). Add them after the booleans as decor pieces.
4. **Oblique parts** are built in a local frame, then moved. After moving, force positive volume and verify the normal direction with a check.
5. **Openings are organised, never random.** Registers, vertical alignment, centred or evenly spread, symmetric. Read `references/openings.md` before placing a single slit.
6. **Every walkable place is at least 4.0 m wide.** Below that it is unplayable: change the circulation, do not widen a little. See the `fort-tech-file` skill.
7. **Corner chains on the main outer corners** of every tower-like body, as transparent overlay plates (atlas band P9); they receive the dirt of the wall under them, and **they stand OFF the wall, never embedded in it** (author, 24 Dec 2026: "pour ne pas avoir de bug elles doivent être décollé un peu du mur et pas incrusté"). The gap must survive the export: two steps of the grid on which positions are stored, that is 15.6 mm when the plate is less than 16 m from the model origin and 31.2 mm between 16 and 32 m, at every LOD. Check with `scripts/checks/chain_offset.py`. Read `references/uv-atlas.md`.
8. **UV per atlas zone**, no stretched or repeated texture. Read `references/uv-atlas.md`.
9. **Dirt on every piece**, baked in 3D. Render sheets always show atlas + dirt. Read `references/dirt.md`.
10. **Detail budget**: LOD 0 triangle count of the same order as the vanilla equivalent; count at each delivery. Wood only where it is seen.
11. **Towers and gates are indestructible** in this mod: one intact state. Only walls have damaged and destroyed states.
12. **Compare with the reference image face by face** before delivering and list the remaining gaps.
13. **Every destruction animation is a rigid-body simulation**, never hand-written trajectories for blocks of stone. Read `references/destruction-physics.md`.
14. **A battered base runs into the body of the neighbouring building**; check every junction between buildings on an assembly render.
15. **Foundations go down to -18 m**, at every LOD, and are unwrapped along the slope (`FOND_PIED`). Only the body of a wall goes down; fallen blocks and rubble never do.
16. **LODs keep the LOD 0 UVs and normals**: `lods_rmv2.py` (repro mode), then `fixlod_rmv2.py` as the last step of every build. Read `references/lods.md`.
17. **The last frame of every fall is the next state** (0.10 m), and the film of the fall is watched between two intact neighbours before delivery. Read `references/destruction-physics.md`.
18. **Dirt masks: DXT5, grey in RGB and alpha, `.tga` written with PIL**; position caches rebuilt after any move. Read `references/dirt.md`.
19. **Corner chains read the stone atlas (band P9) and are cut block by block**: the transparent texels of the compiled DXT1 atlas decode as black and the stone material shows them. Read `references/uv-atlas.md`.
20. **A ground-level wall (earth behind, sloping ground in front)** follows `references/terreplein-walls.md`.
21. **Cloth, awnings and any thin sheet seen from below are modelled on both sides**: the game draws a face only on the side of its normal (six street cloths invisible from below, 27 Dec). Vanilla tent tops have an underside; `scripts/kit2/envers_rmv2.py` adds one to a compiled model.

## References

- `references/geometry.md` : construction method, accepted and refused geometry, cleaning old models.
- `references/openings.md` : arrow slits, windows, doors; dark recess; link with arrow emitters.
- `references/uv-atlas.md` : atlas zones P1 to P9, unwrap rules, corner chains.
- `references/wood.md` : timber pieces, grain, structural logic.
- `references/doors.md` : door leaves, UV, bar.
- `references/dirt.md` : dirt mask recipe and rules.
- `references/towers-and-gates.md` : tower logic (tunnel, doors, stairs), the four tower types, gateway and Damascus gate lessons.
- `references/walls.md` : wall modules, stairs, teleport walls, destruction states.
- `references/destruction-physics.md` : simulated falls (settings, mistakes already made, high heaps that slide out, checks, sloping ground, travel of the blocks, the film).
- `references/destruction.md` : destruction states, collapse animations, timber animation, decor at joints (first rules, 5 December).
- `references/lods.md` : how LODs are made and the final LOD pass.
- `references/bridges.md` : stone bridges on the relief recipe (the only one that works in game), the six modules, placing.
- `references/terreplein-walls.md` : walls with earth behind them at rampart level (ground platforms, terrain material, scree on sloping ground).

## Stylisation

Adding interest (a guardhouse roof, shutters) is allowed. Label it "stylisation, no source" in the report, keep it out of unit paths, and keep it cheap in triangles.

## City side of gates (author rules, 6 Dec) (restored in 0.9.3 from 0.7.9)

- No projecting portal on the city side of any gate: rule and scope in `references/towers-and-gates.md`, "Gates".
- A large plain city-side face of a tower gets relief: walled-up twin windows (relieving arch, two recessed lights filled with stone, frame and sill) above the ground doors, a cornice at walkway level, stone spouts under the crown. Validated on the Damascus gate only, which was cut at its tower faces on 18 December.
- A decor piece set against a wall is placed from the wall plane itself, not from an overhang that exists on other faces only (six spouts floated 0.25 m in front of the rear face, which has no overhang).
