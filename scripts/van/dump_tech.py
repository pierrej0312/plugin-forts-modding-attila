import sys; sys.path.insert(0,'/root/w'); import cs2rw
def r(v): return [round(x,2) for x in v]
for f in sys.argv[1:]:
    d=cs2rw.read(open(f,'rb').read()); print('=====',f.split('/')[-1],'bbox',r(d['bbox']),'pieces',len(d['pieces']))
    for pi,pc in enumerate(d['pieces']):
        print(' piece',pi,pc.get('name'),'destructs',len(pc['destructs']), {k:(v if not isinstance(v,(list,dict,bytes)) else '') for k,v in pc.items() if k!='destructs'})
        for di,ds in enumerate(pc['destructs']):
            pl=ds['platforms']['polys']; print('  d',di,ds.get('name'),'bbox',r(ds['bbox']),'plat',len(pl),'parent',ds['platforms'].get('parent'),'pipes',len(ds['pipes']),'lines',len(ds['lines']),'nogo',len(ds['nogo']),'efl',len(ds['eflines']),'refs',[(x['key'],x['file'],r(x['m'][12:15]), r(x['m'][0:3])) for x in ds['file_refs']])
            if di==0 or True:
                for p in pl:
                    xs=[v[0] for v in p['verts']]; ys=[v[1] for v in p['verts']]; zs=[v[2] for v in p['verts']]
                    print('    plat x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)), {k:v for k,v in p.items() if k!='verts'})
                for l in ds['pipes']: print('    pipe',l['name'],l['type'],[r(v) for v in l['verts']])
                for l in ds['lines']: print('    line',l['name'],l['type'],[r(v) for v in l['verts']][:12])
                for ng in ds['nogo']: print('    nogo',[(r(a),b) for a,b in ng])
                import collections
                c=collections.Counter((e['action']) for e in ds['eflines']); print('    efl actions',dict(c))
                for e in ds['eflines'][:0]: print(e)
