# read-only listing of the collections of a .blend (blender-asset-tracer), with their objects
import sys,os,pickle,collections,pathlib
from blender_asset_tracer import blendfile
p=pathlib.Path(sys.argv[1]); bf=blendfile.open_cached(p)
def name(b): return b.id_name.decode()[2:]
cols=bf.find_blocks_from_code(b'GR'); objs=bf.find_blocks_from_code(b'OB'); scs=bf.find_blocks_from_code(b'SC')
print('collections',len(cols),'objects',len(objs),'scenes',len(scs))
def lb(block,field):
    out=[]; first=block.get_pointer((field,b'first'))
    while first is not None: out.append(first); first=first.get_pointer(b'next')
    return out
C={}
for c in cols:
    ch=[x.get_pointer(b'collection') for x in lb(c,b'children')]; ob=[x.get_pointer(b'ob') for x in lb(c,b'gobject')]
    C[name(c)]=dict(children=[name(x) for x in ch if x is not None],objects=[(name(o),o[b'type'],[round(v,2) for v in o[b'loc']]) for o in ob if o is not None])
roots=[]
for s in scs:
    m=s.get_pointer(b'master_collection')
    if m is not None:
        ch=[x.get_pointer(b'collection') for x in lb(m,b'children')]; roots.append((name(s),[name(x) for x in ch if x is not None],len(lb(m,b'gobject'))))
pickle.dump(dict(C=C,roots=roots),open(os.path.expanduser('~/blendcols.pkl'),'wb'))
print('scenes:',[(a,len(b),c) for a,b,c in roots])
