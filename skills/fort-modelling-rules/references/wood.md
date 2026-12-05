# Wood (roofs, hoardings, stairs, shutters)

Wood atlas: 1024 x 1024 at 200 px per metre. B1 planks, B2 beams (four rows of 0.30 m), B4 end grain. Library: `kit2_bois.py` (`membre`, `membre_y`, `couverture`, `panneau`).

- **One timber = one separate volume** (select-linked picks one post, one brace).
- **Grain follows the length of the piece, even tilted**; sections show end grain; planks of a covering run along the slope.
- A face wider than 0.30 m must not use a beam row (it overflows into other atlas zones): use the plank covering function.
- **Touching pieces**: no gap between purlins, beams and covering. A post head under a tilted piece enters it, otherwise daylight shows.
- **Load-bearing logic, never lone posts.** A first wooden stair on bare vertical posts "looked fragile" and was refused. Use trestles under each flight, braces, horizontal rails, one diagonal per bay and per storey in both directions, beams sealed into the wall.
- Stair treads housed between two stringers placed outside the free width.
- Railings: a post at the start, the end, every corner and at most every 1.5 m; handrail at 1 m, mid-rail at 0.5 m.
- Wood creates no dirt streaks in the mask: what is under a roof is sheltered.
- Build timber in the local frame of an oblique wall, then move it, like oblique stone.
- Checks: no EF line within 30 cm of a timber; nothing within 2 m above a platform.
- Budget: wood is a second material. The first corner-tower walkway cost 1 194 triangles; the guardhouse roof that replaced it costs 368.

## Wood in broken states (measured on the Jerusalem walls, 5 Dec)

- A timber is never cut by a break boolean: it stays whole or leaves whole, by its centre.
- An object counts as timber when it has no stone material and at least 3 islands with volume (smallest bounding dimension over 2 cm), whatever its face count. Flat planes (walkway floor, step tops) are always cut by the breach.
- Group faces into timbers by vertex position, not by shared edges: vertices are split at hard edges, so edge-connected islands split one timber into several and a timber astride a limit loses faces.
- Checking for cut timbers: intact timbers have 8, 10 or 12 triangles (hidden faces removed), so "under 12 triangles" is not a test. Compare the triangle counts of islands with volume against the counts present in the intact model.
