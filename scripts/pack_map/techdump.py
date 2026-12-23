import os,sys,collections; sys.path.insert(0,os.path.expanduser('~')); from packidx import entries
import cs2rw
D=os.path.expanduser('~/mnt/Total War Attila/data/')
IDX={}
for pk in ('models2.pack','models.pack','crusader_models.pack'):
    if os.path.exists(D+pk):
        for n,s,o in entries(D+pk):
            nl=n.lower()
            if nl.endswith('_tech.cs2.parsed'): IDX[nl.split('\\')[-1][:-16]]=(pk,s,o)
def load(k):
    pk,s,o=IDX[k]; f=open(D+pk,'rb'); f.seek(o); return cs2rw.read(f.read(s))
def show(k):
    t=load(k); print('==',k,IDX[k][0], list(t.keys()))
    for p in t['pieces']:
        d=p['destructs'][0]
        print('  piece',p.get('name'),'nb destructs',len(p['destructs']),list(d.keys()))
        for kk,v in d.items():
            if isinstance(v,list) and v and isinstance(v[0],dict) and 'verts' in v[0]:
                for l in v:
                    vs=l['verts']; extra={a:b for a,b in l.items() if a not in('verts','faces','indices')}
                    print('     %s %s n%d y %.2f..%.2f x %.1f..%.1f z %.1f..%.1f'%(kk,str(extra)[:110],len(vs),min(q[1] for q in vs),max(q[1] for q in vs),min(q[0] for q in vs),max(q[0] for q in vs),min(q[2] for q in vs),max(q[2] for q in vs)))
            elif isinstance(v,list): print('     ',kk,len(v), str(v[0])[:160] if v else '')
            else: print('     ',kk,str(v)[:120])
if __name__=="__main__":
    for k in sys.argv[1:]: show(k)
