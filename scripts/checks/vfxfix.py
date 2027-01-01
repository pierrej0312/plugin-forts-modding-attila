# 26 dec 2026 : listes de faces des foyers d'incendie (vfx_att / vfx2_att) refaites quand elles pointent hors du maillage de collision.
# Regle relevee sur le vanilla (roman_fort_gateway_e) : chaque liste = numeros de faces du maillage de collision de l'etat, les listes se partagent les faces.
# Ici : chaque face va au foyer le plus proche de son centre.
import os,sys,struct,hashlib
sys.path.insert(0,os.path.expanduser('~')); import cs2rw, vfxcheck
h=os.path.expanduser('~'); WM=h+'/mnt/attila modding/working_models/'; OUT=WM+'_TEST_foyers_incendie_26dec/'
def part(coll,ems):
    V=coll['verts']; L=[[] for _ in ems]
    for i,fc in enumerate(coll['faces']):
        a,b,c=struct.unpack_from('<3I',fc,5); cx=[(V[a][j]+V[b][j]+V[c][j])/3 for j in range(3)]
        k=min(range(len(ems)),key=lambda e:sum((ems[e]['m'][12+j]-cx[j])**2 for j in range(3))); L[k].append(i)
    return L
for k in sys.argv[1:]:
    src=WM+'final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(k,k); b=open(src,'rb').read(); t=cs2rw.read(b); assert cs2rw.write(t)==b
    before=vfxcheck.check(t)
    for p in t['pieces']:
        for d in p['destructs']:
            nf=len(d['collision']['faces'])
            for key in ('vfx_att','vfx2_att'):
                L=d.get(key) or []
                if L and not d.get('gates') and any(x>=nf for l in L for x in l):
                    ems=d[key[:-4]]; new=part(d['collision'],ems); d[key]=new
                    print('  ',d['name'][-18:],key,'faces',nf,'emitters',len(ems),'sizes',[len(l) for l in L],'->',[len(l) for l in new])
    o=cs2rw.write(t); assert cs2rw.write(cs2rw.read(o))==o; after=vfxcheck.check(cs2rw.read(o))
    os.makedirs(OUT+k,exist_ok=True); open(OUT+k+'/'+k+'_tech.cs2.parsed','wb').write(o)
    print(k,'findings before',len(before),'after',len(after),after[:3],'| md5',hashlib.md5(o).hexdigest())
