# -*- coding: utf-8 -*-
"""Lot-wide corrections of the tech files of a delivery folder, applied to copies (written after the tech review of lot v9, 5 Dec 2026):
- joints: collision of the 2 m joint pieces rebuilt on the model (vertical face at z -0.1; the vanilla copy was 0.3 to 0.6 m behind);
- parapet: inner face of the parapet collision on the platform edge (0.6 -> 0.5), as vanilla;
- damaged state of the walls: rear standing lines of the intact state kept (vanilla keeps its rear-edge lines);
- roofed walls (key containing `toit`): the shelter roof gets a collision slab in the intact state (was none: 204 m2 seen from above);
- platforms stitched in every destruction state.
Not tested in game. usage: python tech_post.py <lot folder>"""
import sys, glob, os, json
sys.path.insert(0, '/root/w'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cs2rw, tech_common as TC
ROOF = (0.4, 19.33, 9.6, 18.44, 0.2)          # lean-to roof measured on the delivered model: z 0.4 at y 19.33 down to z 9.6 at y 18.44
R = {}
for f in sorted(glob.glob(sys.argv[1] + '/*/*_tech.cs2.parsed')):
    key = os.path.basename(f)[:-len('_tech.cs2.parsed')]; d = cs2rw.read(open(f, 'rb').read()); r = {}
    r['joints'] = TC.joints(d); r['parapet_vertices'] = TC.parapet_inner(d)
    if '_straight' in key: r['rear_lines_damaged'] = TC.rear_lines(d)
    if 'toit' in key and '_straight' in key:
        de = d['pieces'][0]['destructs'][0]; r['roof_triangles'] = TC.add_solids(de, [TC.slab(-10.0, 10.0, *ROOF)])
        for bb in (de['bbox'], d['bbox']): bb[4] = max(bb[4], ROOF[1]); bb[5] = max(bb[5], ROOF[2])
    ns = max(len(pc['destructs']) for pc in d['pieces']); before = [TC.partial_links(d, s=s) for s in range(ns)]
    r['stitched'] = TC.stitch(d); r['partial_links'] = [before, [TC.partial_links(d, s=s) for s in range(ns)]]
    b = cs2rw.write(d); assert cs2rw.write(cs2rw.read(b)) == b; open(f, 'wb').write(b); R[key] = r; print('TECH_POST', key, r)
json.dump(R, open(sys.argv[1] + '/../tech_post_report.json', 'w'), indent=1)
