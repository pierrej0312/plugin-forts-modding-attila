# Towers and gates

Towers and gates are indestructible in this mod: one intact state, no damaged model, no collapse animation.

## Tower logic (valid for every tower, validated by the author)

**Units must be able to go up to the walls and down through the towers.** A KIT tower without doors is not deliverable. Citadel towers are decided one by one: on 29 Nov the author accepted that a corner tower such as `t3` be a plain shooting tower with the walkway behind it; as of 6 Dec 2026 `t1` had one door, `t2` three, `t3`, `t6` and `t4_minaret` none (check the current tech files). `[author's decision]` for `t3` and the door of `t1`, counts `[measured]`

- The walkway **crosses the tower through a tunnel** (5 m wide, drop arch, springing 18 m, an archivolt at each mouth). Measure the walkways of BOTH neighbours first; when the mouths are not aligned, turn the tunnel (14.1 degrees on `t2`, 14.4 on `t1`), never one wide vault over both mouths, never a narrower tunnel. `[author's decision]`
- **Two ground doors on the city side**, three logical passages each, arched bay with a ring frame. The string course stops at the doors.
- **Two framed exits** in the tunnel wall.
- Behind each exit a stair cage: landing, steps down, lower landing, quarter turn, dark only at the end. Never a dead end, never a visible back wall.
- The tower **protrudes in front of the wall face and behind the city side**, with the same proportions on every tower type.
- Talus base on all sides in one block, matching the no-go zone of the tech file.
- Brackets of the crown on all sides; merlons laid out to leave no slit against corner merlons; merlon slits are through holes.
- Brattice (machicolation box) in the middle of each outer face, except where an arriving wall covers that middle `[working rule]`, and on the corners, all at the same height. On a corner the box is aligned with the two faces and wraps the corner, never diagonal. Projection 0.8 m (1.6 m refused). To make it taller, keep its top and lower its bottom. On the Damascus gate it is on the corner facing the gate, over two faces, at the height of the one above the gate. `[author's decision]`

### Machicolations and brattices: author's rules for the citadel (7 December 2026)

History: continuous machicolations on corbels are Mamluk, so not for 1212; box brattices are attested at the citadel of Damascus (1203-1216) `[web]`.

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

- Simple gateway: forward block with porch; its top is at walkway level (15 m) and walkable up to its front parapet, crenellated front with a return on each side, no wall parapet behind it (author, 5 Dec). Brattice above the porch as its own piece, `piece05`, in the slot of the vanilla oil box. No pipe, like `eastern_fort_gateway_e` `[measured]`: "units climb through every tower" does not apply to it. Chains on the two outer corners of the forward block only.
- **No projecting portal ("arcade") on the city side of any gate** (author, 6 Dec): the passage opens flush in the rear wall (kit: z 9.3) with its archivolt only, and the rear wall gets a walled-up twin window each side of the passage. Applies to the Damascus gate, the gateway and the leafless citadel gateway `p1` (`p2` has been replaced by a kit arcaded wall). `[author's decision]`
- Damascus gate: both towers follow the tower logic (protrude at the rear, tunnel, two ground doors, two exits, quarter-turn stairs); old dead-end corridors removed; Ottoman merlons added after the booleans; arrow slits in two registers.
- Gaps with the real Damascus gate (4-5 Dec 2026): the arch takes about one third of the central wall on the photo, more than two thirds in our model (ratios read on a photo `[hypothesis]`); turrets at parapet level on the real gate, between 15 and 20 m on ours; no window above the arch. The assistant offered to redo the centre; the author did not answer, and said on 6 Dec that the facade is not to be lowered. The round and octagonal medallions and the jamb courses exist in relief since version 3. **Ablaq needs a second stone in the atlas:** its 3 cm relief bands barely read `[seen in TEd]` (render); a real contrast needs a dark stone zone in the stone atlas (asked to the author, not answered). Without it, report the missing texture work instead of calling it done.
- History check that changed the brief: the photographed gate is Ottoman (1537) and its bridge spans the 1980s excavation; for a 13th-century mod there is no bridge. A Crusader outwork stood there (opening to the east, L-shaped walled court to the Roman central portal, destroyed in 1219/20), at a lower level than the Ottoman gate; no source for or against a ditch `[web]`. The author does not want it in the game: it would stop the ram (5 Dec 2026) `[author's decision]`. See the `historian` agent.

## Gates, version 3 (5 Dec 2026) (restored in 0.9.3 from 0.7.9)

- **Old decor is measured on the old model, not remembered**: load the old rigid model, look for rings of 8 vertices at equal radius in a constant-depth plane (oculi, medallions) and for stacks of faces with alternating UV rows (ablaq courses). Positions of 5 December: gateway, blind octagonal oculi, radius 0.45, 0.15 deep, at |x| 7.31, y 10.6; Damascus gate, medallions radius 0.5 at |x| 8.1, y 6.0 and 11.5, jamb courses of 0.75 m.
- **Check old decor against new openings before placing it.** The upper Damascus medallion fell on a slit added since; it moved onto the slit axis, between the two slits. Say so in the report.
- **Always check what opens onto a walkway before filling it** (a full-width flight walled up the tunnel mouths of the Damascus gate).
- **Gatehouse passages**: one ground door per pier on the city side with a flight going into the dark, one exit in the walkway tunnel wall with a small cage and a descent. The city-side niche and its slit go (the door takes their place); the plinth string course stops at the doors. Written before 18 December, when the gatehouse became the tower alone; it still has teleport doors (`fort-asset/references/findings-december-2026.md`), read their present place in its tech.
- The gatehouse still comes from the older chain (`scripts/gh2`); `scripts/kit2/gatehouse_kit.py` puts its result in the kit layout so every kit tool works with `KIT=gatehouse`. Never overwrite `gh2.blend`: the other builders read their materials from it. The final rebuild goes through `refait_gatehouse.sh` with `GH_HALF=10`.
