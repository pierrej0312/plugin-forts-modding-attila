# Towers and gates

Towers and gates are indestructible in this mod: one intact state, no damaged model, no collapse animation.

## Tower logic (valid for every tower, validated by the author)

**Units must be able to go up to the walls and down through the towers.** A tower without doors is not deliverable.

- The walkway **crosses the tower through a tunnel** (5 m wide, pointed vault, an archivolt at each mouth).
- **Two ground doors on the city side**, three logical passages each, arched bay with a ring frame. The string course stops at the doors.
- **Two framed exits** in the tunnel wall.
- Behind each exit a stair cage: landing, steps down, lower landing, quarter turn, dark only at the end. Never a dead end, never a visible back wall.
- The tower **protrudes in front of the wall face and behind the city side**, with the same proportions on every tower type.
- Talus base on all sides in one block, matching the no-go zone of the tech file.
- Brackets of the crown on all sides; merlons laid out to leave no slit against corner merlons; merlon slits are through holes.
- Brattice (machicolation box) on each outer face.

### Machicolations and brattices: author's rules for the citadel (7 December 2026)

Given on one citadel tower, then: "all the machicolations of the citadel must follow these rules". Reference implementation: `pilier` in the citadel library and `mach` in the tower builder.

- **Roof: a lean-to of stone slabs that falls away from the wall**, never a flat cap. **No hip at the free ends**: the ridge runs to the end of the box and each end is a vertical gable. A hip stays only at a tower corner, where the roofs of two faces meet.
- **Supports are separate pillars**, never a band of corbels along the whole box: one near each end, at most about 1.45 m apart, and one on the diagonal under a corner. Between two pillars the underside of the box is visible.
- **Pillar profile: three steps, with the nose of each step rounded** (quarter circle, three facets is enough). **The edges against the tower face stay sharp**: the profile ends square inside the wall.
- Rounding costs triangles and breaks at far LODs: count them, and check back faces at LOD 3 (a tower went from 0 to 465 back-face rays with the usual LOD 3 ratio once it had pillars; its ratio was raised).
- Slope of the roof, width and spacing of the pillars are stylisation without source; say so in the report.

Vanilla reference measured on `eastern_fort_tower_c_straight_with_extension`: six type-30 pipes in two groups of three, entries on the ground city side, exits at 15 m.

### Decisions of 8 December 2026 (author)

- **Only the front edges of a support are rounded**, never its side edges.
- **Corbels under the crown of a tower follow the same rule** (separate supports, rounded front edges). With an overhang of 0.35 m there is no room for three steps: two steps, each nose a quarter circle of two facets, flat sides, square back in the wall. Measured cost on the finest level of detail: +1 600 to +3 000 triangles per tower (t1 8 299 to 11 322, t6 3 230 to 4 968). Tell the author the cost.
- **Corbel shape D (author, 14 December 2026, "lighten"): two steps with chamfered noses (one facet each), one corbel every 1.65 m** instead of rounded noses every 1.1 m. Defaults of `cit_lib.py` (`CORBEAU_SEG=1`, `CORBEAU_ESP=1.65`; shape A kept in `archive`). Measured on the four citadel towers: t1 11 396 to 9 096 triangles, t2 8 930 to 7 686, t3 6 653 to 5 997, t6 4 976 to 3 600. When a detail costs a lot, render two to four lighter shapes side by side on one tower with their triangle counts and let the author choose.
- **No sharp cut at a junction**: foundations (talus), ledges and string courses never stop in view where a wall meets another building, above all at a right angle. Carry them on past the junction, into the neighbour. Dirt at a junction is baked with the neighbour in the scene.
  - How to check (done on the citadel, 8 December): pose every rebuilt building in one scene, then run `scripts/kit2/jonctions.py`. It lists the faces of a building that LOOK AT a neighbour across a gap of 5 cm to 2.5 m: the end of a talus, of a band, or a wall that stops short. It also returns false positives (2 m joint tiles, buried faces): look at each case on a render of the assembly.
  - Found that way: tower bases stopped 1.9 to 2.1 m before the wall they meet (their end cap in view) because the wall had moved when it was rebuilt, and 0.27 m of daylight between a tower and the avant-corps of a gate. A base written "up to where the neighbour ends" must be computed from the poses, or re-measured in the assembly, each time a neighbour is rebuilt.
  - A filler block that closes a slot must end a few centimetres BEHIND the face of the neighbour: flush or proud, its end shows as a black strip once dirt is baked with the neighbour.
  - Dirt with neighbours: `kit2_salissures.py` reads the env variable `VOISINS` (json: for each building, the blend files of its neighbours and their matrix in its own frame). A destructible wall is not re-baked lightly: its broken states and falls are generated from the dirty model.
- **Gate leaves broken by a ram are simulated too**: the ram breaks the door in the middle, the leaves burst there and swing open violently. No hand-written trajectory.

## The four tower types

| Type | Key (Jerusalem kit) | Vanilla reference |
|---|---|---|
| Current tower, mid-rampart | `jerusalem_fort_tower` | `eastern_fort_tower_c_straight_with_extension` |
| Corner tower with extension, on an L rampart | `jerusalem_fort_tower_b_corner_with_extension` | `eastern_fort_tower_b_corner_with_extension` |
| End tower left | `jerusalem_fort_tower_end_left` | `eastern_fort_tower_end_left` |
| End tower right | `jerusalem_fort_tower_end_right` | `eastern_fort_tower_end_right` |

- End towers: the current tower without the wall on one side; the tunnel is a dead end closed by a wall on that side; one joint end only. Vanilla convention: `end_left` has its wall on the x-positive side. They keep doors and exits, which vanilla end towers do not have.
- Corner tower: same proportions as the current tower (a first 12 x 12 m tower on the outer corner was refused); elbow tunnel; ground doors in the cut-off face of the inner extension; both exits at the inner corner of the elbow sharing one landing; crenels centred on the joints.

### Lesson of the corner extension

1. v1: vanilla-like stone extension walkable at 15 m. Refused (proportions).
2. v3: stone to 10 m plus a timber walkway on top, 2.0 to 2.6 m wide. Another dev: too narrow for units, redundant with the tunnel, not a known historical design; vanilla only uses the corner piece to make room for the doors.
3. v5 (accepted): **no walkway at all**. Stone base of 10 m carrying the two doors, dressed as a guardhouse: lean-to plank roof, rafter tails, stone cornice, three aligned shuttered windows. No small canopies over the doors (refused). The tunnel is the only path. Stylisation, no historical source.

## Gates

They follow the gatehouse rules: all modelling rules, corner chains, shared door leaves.

- Simple gateway: forward block with porch, vaulted portal on the city side, brattice above the porch as its own piece; chains on the two outer corners of the forward block only.
- Damascus gate: both towers follow the tower logic (protrude at the rear, tunnel, two ground doors, two exits, quarter-turn stairs); old dead-end corridors removed; Ottoman merlons added after the booleans; arrow slits in two registers.
- Known gaps with the real Damascus gate: central arch too wide and too high, turrets too low (they sit at parapet level on the real gate), no window above the arch, no round medallions, no ablaq jambs.
- History check that changed the brief: the photographed gate is Ottoman (1537) and its bridge spans the 1980s excavation; for a 13th-century mod there is no bridge. See the `historian` agent.
