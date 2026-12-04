# UV and stone atlas

The MK1212 stone atlas is 2048 x 4096 at 100 px per metre. Another city gets its own atlas painted by the author, but the **zone logic stays the same**. Read the kit's `atlas_layout_*.json` for exact pixel boxes.

| Zone | Use | V rule |
|---|---|---|
| P1 parapet | vertical faces of parapets and merlons | v = 0 at the walkway or terrace floor |
| P2 cornice | cornices, brackets, crown sides | v = 0 at the bottom of the element |
| P3 string course | string courses, bands, imposts | v = 0 at the bottom |
| P4 voussoirs | archivolts | U = length along the curve, v = 0 at the intrados |
| P5 tops | stone tops and undersides | top view; cut every 2.4 m |
| P6 tower stone | towers, piers, brattice bodies | slices of 10.08 m from z = 0 |
| P7 curtain | walls, passage sides, vaults | slices of 15.20 m from z = 0 |
| P8 foundation | talus and foundations | on a talus, V follows the slope |
| P9 chain | corner chains only | transparent overlay |

## Rules

- Everything below z = 0 goes to P8 and faces are cut at z = 0.
- Nothing but chains in band P9.
- **An arch unwraps as a straight strip**, not as an arc: the stones tilt along the curve.
- **A tilted plank or stone has a tilted UV**: never fake a diagonal with a staircase of straight pieces.
- Vaults unrolled in P7, courses parallel to the vault axis.
- U continuous around corners while the V rule is the same; the seam stays at the loop closure.
- Seams are chosen, not suffered.
- No stretched, repeated or wrong-zone texture. If foundation plus talus exceed the P8 height, shift down: the buried foot is squeezed, never the visible top.
- A model whose UVs are still those of an old model cannot receive the new atlas: rebuild it first, and never show it with the vanilla atlas without saying so.

## Corner chains

- Overlay plates on the edge with an alpha texture (band P9), not stones painted into the stone atlas.
- **On the main outer corners of every tower-like body**: kit towers, gate towers, gatehouse, gateway block, citadel towers. From above the string course to under the brackets.
- Not on wall ends, door jambs, buttresses or re-entrant corners.
- At a corner hidden by a brattice or an extension, the chain stops under it or starts above it.
- The chain receives the dirt of the wall it covers (`chaine_sale.py` copies the wall's mask UV), otherwise it reads as a clean strip on a dirty wall.
- Known issue: in the current atlas the chain band has the same mean tint as the tower stone, so chains read poorly from afar. Contrast is a texture decision for the author.
