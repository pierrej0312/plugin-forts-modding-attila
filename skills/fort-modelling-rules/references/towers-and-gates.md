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

Vanilla reference measured on `eastern_fort_tower_c_straight_with_extension`: six type-30 pipes in two groups of three, entries on the ground city side, exits at 15 m.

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

## Gates, version 3 (5 Dec 2026)

- **Old decor is measured on the old model, not remembered**: load the old rigid model, look for rings of 8 vertices at equal radius in a constant-depth plane (oculi, medallions) and for stacks of faces with alternating UV rows (ablaq courses). Gateway: blind octagonal oculi, radius 0.45, 0.15 deep, at |x| 7.31, y 10.6. Damascus gate: medallions radius 0.5 at |x| 8.1, y 6.0 and 11.5; jamb courses of 0.75 m.
- **Check old decor against new openings before placing it.** The upper Damascus medallion fell on a slit added since; it moved onto the slit axis, between the two slits. Say so in the report.
- **Ablaq needs a second stone in the atlas.** Relief alone (3 cm bands in another atlas zone) barely reads. Without a dark stone zone, report the missing texture work instead of calling it done.
- **Firing steps of the Damascus gate**: one flight over the width between the two tunnel landings, from the walkway to the top of the central block behind the crenels, no intermediate landing. **A full-width flight would wall up the tunnel mouths**: always check what opens onto a walkway before filling it. Keep a landing in front of each mouth (2.6 m here) and a strip behind the steps (2.4 m). Slope 41.5 degrees because the walkway is only 8.4 m deep; tower stairs are 33.7 degrees. Not tested in game.
- **Gatehouse passages**: one ground door per pier on the city side with a flight going into the dark, one exit in the walkway tunnel wall with a small cage and a descent. The city-side niche and its slit go (the door takes their place); the plinth string course stops at the doors.
- The gatehouse still comes from the older chain (`scripts/gh2`); `scripts/kit2/gatehouse_kit.py` puts its result in the kit layout so every kit tool works with `KIT=gatehouse`. Never overwrite `gh2.blend`: the other builders read their materials from it.
