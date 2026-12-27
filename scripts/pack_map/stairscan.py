import os,sys,glob,collections
sys.path.insert(0,os.path.expanduser('~')); from packidx import entries; import cs2rw
h=os.path.expanduser('~'); packs=glob.glob(h+'/mnt/Total War Attila/data/*.pack')+glob.glob(h+'/mnt/325610/*/*.pack')
van={'models.pack','models2.pack','models3.pack','data.pack'}
seen={}; res=[]
for pk in sorted(packs):
    b=os.path.basename(pk)
    if b in van or b.startswith(('crusader_models','jerusalem_test')): continue
    try: E=entries(pk)
    except Exception: continue
    f=None
    for n,s,o in E:
        nl=n.lower()
        if not nl.endswith('_tech.cs2.parsed'): continue
        k=nl.split('\\')[-1][:-16]
        if k in seen: continue
        f=f or open(pk,'rb'); f.seek(o)
        try: t=cs2rw.read(f.read(s))
        except Exception: continue
        seen[k]=b
        for p in t['pieces'][:1]:
            d=p['destructs'][0]; P=d['platforms']['polys']
            if not P: continue
            tilt=[q for q in P if abs(q['normal'][1])<0.97 and abs(q['normal'][1])>0.3]
            if not tilt: continue
            ys=[v[1] for q in tilt for v in q['verts']]; top=max(v[1] for q in P for v in q['verts'])
            if max(ys)-min(ys)>=6 and top>=8:
                # width of the tilted polygons: smallest extent across slope
                fl=collections.Counter(tuple(q['flags']) for q in tilt)
                res.append((b,k,len(P),len(tilt),round(min(ys),1),round(max(ys),1),dict(fl),len(d['pipes'])))
print('techs read outside vanilla and our packs:',len(seen),'| with tilted platforms rising 6 m or more to 8 m or higher:',len(res))
for r in res[:60]: print('  ',r)
