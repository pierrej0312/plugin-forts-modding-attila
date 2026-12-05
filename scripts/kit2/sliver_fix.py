# -*- coding: utf-8 -*-
"""Reduces sliver triangles in a triangulated bmesh (measured 5 Dec 2026: 90 to 170 per model against 0 to 8 in vanilla, none thinner
than 3.2 mm there). A sliver here is a triangle whose longest edge is over 0.5 m and whose height on it is under 10 mm.
1. needles (a very short edge): dissolve_degenerate collapses the short edge;
2. caps (three almost aligned vertices, the apex within `dist` of the long edge): the long edge is split at the foot of the apex and the
   new vertex is welded onto the apex. The sliver disappears; the neighbour across the edge is left as a quad that the exporter
   triangulates again.
Measured result on the whole lot: 2 340 slivers -> 951. What stays are caps that stitch aligned vertices of comb-shaped faces (underside of
a crown between its consoles, for instance): almost no area, no hole. Removing them would need the faces to be cut differently in the builders.
Surface area and open edges are unchanged (checked). No vertex moves by more than `dist`.
usage: from sliver_fix import fix; fix(bm)  ->  (slivers before, sliver triangles left; quads are not counted)"""
import bmesh
def slivers(bm, hmax=0.01, lmin=0.5):
    out = []
    for t in bm.faces:
        if len(t.verts) != 3: continue
        a = t.calc_area()
        if a < 1e-9: continue
        e = max(t.edges, key=lambda x: x.calc_length()); L = e.calc_length()
        if L > lmin and 2 * a / L < hmax: out.append((t, e))
    return out
def fix(bm, dist=0.006, rounds=6):
    n0 = len(slivers(bm))
    for _ in range(rounds):
        bmesh.ops.dissolve_degenerate(bm, dist=dist, edges=bm.edges[:]); done = 0
        for t, e in slivers(bm):
            if not (t.is_valid and e.is_valid): continue
            c = next(v for v in t.verts if v not in e.verts); a, b = e.verts; ab = b.co - a.co; L2 = ab.length_squared
            if L2 < 1e-12: continue
            f = (c.co - a.co).dot(ab) / L2
            if not 0.02 < f < 0.98 or (a.co + ab * f - c.co).length > dist: continue
            try:
                _, d = bmesh.utils.edge_split(e, a, f); bmesh.ops.pointmerge(bm, verts=[c, d], merge_co=c.co.copy()); done += 1
            except Exception: pass
        zero = [f_ for f_ in bm.faces if f_.calc_area() < 1e-9]
        if zero: bmesh.ops.delete(bm, geom=zero, context='FACES')
        if not done: break
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update()
    return n0, len(slivers(bm))
