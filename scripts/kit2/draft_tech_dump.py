import sys, json, math
sys.path.insert(0,'/root/w'); import cs2rw
k=sys.argv[1]; key='jerusalem_citadel_fort_'+k
d=cs2rw.read(open(f'/root/w/cit/destr/final/{key}/{key}_tech.cs2.parsed','rb').read())
r=lambda v:[round(t,2) for t in v]
for pc in d['pieces']:
    de=pc['destructs'][0]; print('==',pc['name'],'states',len(pc['destructs']),'bbox',r(de['bbox']) if de['bbox'] else None)
    for l in de['lines']: print(' line type',l['type'],[ (round(v[0],2),round(v[2],2)) for v in l['verts']])
    for q in de['platforms']['polys']: print(' plat',{kk:vv for kk,vv in q.items() if kk not in('verts','normal')},[r(v) for v in q['verts']])
    for p in de['pipes']: print(' pipe',p['name'],p['type'],[r(v) for v in p['verts']])
    E={}
    for e in de['eflines']: E.setdefault((e['action'],tuple(round(t,2) for t in e['dir']),e['parent']),[]).append((r(e['start']),r(e['end'])))
    for kk,v in E.items(): print(' ef',kk,len(v),v[0],v[-1])
    print(' emit',len(de['arrow_emitters']),'doors',len(de['doors']),'windows',len(de['windows']),'docking',len(de['docking']),len(de['docking_lines']),'vfx',len(de['vfx_emitters']),'nogo',[[ (round(p[0][0],2),round(p[0][1],2),p[1]) for p in ring] for ring in de['nogo']][:1])
