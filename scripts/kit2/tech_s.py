import sys; sys.path.insert(0,'/root/w'); import cs2rw, numpy as np
d=cs2rw.read(open('/root/w/kit_final/jerusalem_fort_straight/jerusalem_fort_straight_tech.cs2.parsed','rb').read())
def n(x):
    try: return len(x)
    except Exception: return x
for pc in d['pieces']:
    for i,ds in enumerate(pc['destructs']):
        print(pc['name'],'etat',i+1,ds.get('name'),{k:(n(ds[k]['polys']) if isinstance(ds[k],dict) and 'polys' in ds[k] else n(ds[k])) for k in ('platforms','eflines','docking_lines','docking','arrow_emitters','gates','doors','collision','file_refs','pipes','nogo')})
    ds=pc['destructs'][0]
    for p in ds['platforms']['polys']: v=np.array(p['verts']); print('   plateforme',v.min(0).round(2).tolist(),v.max(0).round(2).tolist(),{k:p[k] for k in p if k!='verts'})
    e=ds['eflines'][:2]; print('   ef ex.',str(e)[:400])
    print('   docking_lines ex.',str(ds['docking_lines'])[:300])
    c=ds['collision']; print('   collision',str(c)[:200] if not isinstance(c,dict) else {k:n(c[k]) for k in c})
