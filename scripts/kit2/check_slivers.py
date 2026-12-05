import sys, os, json; sys.path.insert(0, '/root/w'); files = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]
import kit_destruction as KD, bpy, bmesh
tot = 0
for f in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: root, objs = KD.import_intact(f)
    except Exception as e: print('SLIV', os.path.basename(f), 'ERR', e); continue
    n = 0; nt = 0; w = None
    for o in objs:
        bm = bmesh.new(); bm.from_mesh(o.data)
        for t in bm.faces:
            nt += 1; e = max(x.calc_length() for x in t.edges); a = t.calc_area()
            if a < 1e-7: continue
            h = 2 * a / e
            if h < 0.01 and e > 0.5:
                n += 1
                if w is None or h < w[1]: w = (round(e, 2), round(h * 1000, 2))
        bm.free()
    tot += n
    if n: print('SLIV', os.path.basename(f), 'tris', nt, 'slivers', n, 'worst (length m, height mm)', w)
print('SLIV total', tot, 'files', len(files)); os._exit(0)
