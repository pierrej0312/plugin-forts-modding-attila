import os,sys,struct,re,pickle,collections
sys.path.insert(0,os.path.expanduser('~'))
from packidx import entries
import cs2rw
h=os.path.expanduser('~'); D=h+'/mnt/Total War Attila/data/'
O,TX=pickle.load(open(h+'/j12.pkl','rb')); onmap=collections.Counter(re.findall(r"<BATTLEFIELD_BUILDING key='([^']+)'",TX))
def colls(x,path=''):
    if isinstance(x,dict):
        if 'faces' in x and isinstance(x['faces'],list) and 'verts' in x: yield path,x
        for k,v in x.items(): yield from colls(v,path+'/'+str(k))
    elif isinstance(x,(list,tuple)):
        for i,v in enumerate(x): yield from colls(v,path+'[%d]'%i)
def techs(pk,flt=None):
    f=open(D+pk,'rb')
    for n,s,o in entries(D+pk):
        if n.lower().endswith('_tech.cs2.parsed'):
            k=n.split('\\')[-1][:-16]
            if flt and not flt(k): continue
            f.seek(o)
            try: yield k,cs2rw.read(f.read(s))
            except Exception as e: yield k,None
def check(c):
    nv=len(c['verts']); nf=len(c['faces']); P=collections.Counter()
    for i,fc in enumerate(c['faces']):
        fid,z,a,b,cc=struct.unpack_from('<IB3I',fc,0); e=struct.unpack_from('<16I',fc,17)
        if fid!=i: P['face id not equal to its rank']+=1
        if max(a,b,cc)>=nv: P['vertex index outside']+=1
        for j in range(3):
            va,vb,own,no,nb=e[5*j:5*j+5]
            if va>=nv or vb>=nv: P['edge vertex outside']+=1
            if own!=fid: P['edge owner not the face']+=1
            if no!=j: P['edge number wrong']+=1
            if nb>=nf: P['neighbour face outside (value %s)'%('0xffffffff' if nb==0xffffffff else '>= faces')]+=1
            elif nb==i: P['neighbour is itself']+=1
            else:
                # neighbour must contain the same edge
                g=c['faces'][nb]; ge=struct.unpack_from('<16I',g,17)
                if not any({ge[5*q],ge[5*q+1]}=={va,vb} for q in range(3)): P['neighbour does not share the edge']+=1
        if e[15]!=0: P['last field not 0']+=1
    return P
if __name__=='__main__':
    for pk,flt in (('models2.pack',lambda k:'_fort_' in k),('crusader_models_mod.pack',None)):
        tot=collections.Counter(); n=0; per={}
        for k,t in techs(pk,flt):
            if t is None: continue
            for p,c in colls(t):
                n+=1; P=check(c)
                if P: per.setdefault(k,collections.Counter()).update(P); tot.update(P)
        print('=====',pk,'collision meshes',n,'| techs with a finding',len(per)); print('   totals',dict(tot))
        if pk.startswith('crusader'):
            for k in sorted(per,key=lambda k:-onmap.get(k,0)): print('   %-60s x%-3d on map %s'%(k,onmap.get(k,0),dict(per[k])))
