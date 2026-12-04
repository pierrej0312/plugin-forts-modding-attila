# Geometry

## Accepted and refused

- Nested pieces are accepted (a string course laid on a wall).
- Refused: broken shapes, flipped faces (invisible in game, so holes), several vertices at the same place inside one piece, a wall cut into parts with no shared vertex, an arch made of loose fragments, a floating slab, a thin blade of stone left by a cut.
- The reference for cleanliness is the author's own models.

## How to build

- Closed primitives with a role per face (courtine, bossage, parapet, corniche, cordon, dessus, walk, noir, hidden). Union the solids, subtract the voids with the exact boolean solver, then run the common finishing step (`kit2_lib.finish`): cuts at atlas tile limits, roles to UV zones, seams, split of stone and walkway.
- Vertices welded in the edit file; sharp edges above 30 degrees; seams at UV island borders. Vertex splitting happens only at export.
- No n-gon at export: the rmv2 exporter computes tangents only on triangles and quads; triangulate at export time.
- Faces under ground (below -2 m) removed; foundations kept down to -2 m because terrain can slope. Everything below z = 0 goes to the foundation atlas zone and faces are cut at z = 0.
- A cut (break surface, cage, stair) never ends on a coordinate already used by another cut: it creates edges shared by three faces.
- A break surface never passes within 0.5 m of a void (it leaves a floating slab). Check: under each break face, no stone underside closer than 0.6 m.
- The vault of a gate passage starts behind the door leaves, leaving a solid tympanum above them; otherwise daylight shows over the doors.
- A wall role tiled every 15.2 m stretches above 15.2 m: use the tower stone role for faces that go higher.

- **Never identify an object by a long name.** Blender truncates names at 63 characters. A LOD 0 found by "lod0 in name" failed on `jerusalem_fort_straight_stairs_door_toit_...`: all five LODs were taken, five walls were exported on top of each other and the facade rendered black. Select by a property (camera distance, LOD level).
- A mirror in a frame change (game to Blender) flips normals: fix the orientation of each generated block separately, not with one global recalculation.
- After a destruction cut, dissolve degenerate faces and remove detached islands smaller than 0.45 m (cornice stubs).

## Thresholds (measured with the scripts)

| Check | Threshold |
|---|---|
| Vertices per position (stone) | at most 1.2 |
| Edges shared by 3 or more faces | 0 |
| Faces seen from behind from outside | 0 (a few ray hits tolerated on string-course ends) |
| Coplanar overlapping faces | 0 |
| Non-manifold edges after booleans | 0 |

By eye in Blender: select-linked (L) on an arch selects the whole arch; L on the body selects tower, wings, talus and crown together.

## Cleaning an old model

`clean_geo.py` welds, removes never-visible faces and glued backs, cuts T-junctions. It does not repair a badly built model (a wall in four quarters, an arch as a triangle fan). Rebuild those.

## Open points

- Large flat faces are n-gons linked to openings by diagonal edges, not a hand-made quad grid.
- Too many seams: each bracket, merlon and stone top is its own island.
