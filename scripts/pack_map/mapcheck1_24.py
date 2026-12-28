import os,sys,re,pickle,hashlib,collections,numpy as np
sys.path.insert(0,os.path.expanduser('~')); from packidx import entries; import chmf
h=os.path.expanduser('~'); AK=h+'/mnt/assembly_kit/'; D=h+'/mnt/Total War Attila/data/'
BF=AK+'working_data/terrain/tiles/battle/assembly_kit/jerusalem/battlefield/'; PK=AK+'retail/data/jerusalem.pack'
# 1. pack against compiled files
E=entries(PK); f=open(PK,'rb'); same=diff=absent=0; other=[]
for n,s,o in E:
    nl=n.lower().replace('\\','/')
    if '/jerusalem/battlefield/' in nl:
        p=BF+nl.split('/')[-1]
        if not os.path.exists(p): absent+=1; continue
        f.seek(o); b=f.read(s)
        if b==open(p,'rb').read(): same+=1
        else: diff+=1; other.append(nl.split('/')[-1])
print('pack entries',len(E),'| tile files identical to the compiled files',same,'| different',diff,other[:6],'| not on disk',absent)
print('other entries:',sorted({n.lower().replace('\\','/').rsplit('/',1)[0] for n,_,_ in E if '/jerusalem/battlefield' not in n.lower().replace('\\','/')}))
# 2. buildings
TX=open(BF+'building_list.xml',encoding='utf-8',errors='replace').read()
B=[(m.group(1),dict(re.findall(r"(\w+)='([^']*)'",m.group(2)))) for m in re.finditer(r"<BATTLEFIELD_BUILDING key='([^']+)'([^>]*)>",TX)]
keys=collections.Counter(k for k,_ in B); fort=[(k,d) for k,d in B if k.startswith('crusader_jerusalem_fort')]
print('buildings',len(B),'| distinct keys',len(keys),'| fort pieces',len(fort),'| fort pieces exported lite:',sum(1 for k,d in fort if d.get('lite')=='true'),'| lite buildings in all',sum(1 for k,d in B if d.get('lite')=='true'))
# 3. against test10
old=D+'jerusalem_test22.pack'
if os.path.exists(old):
    Eo=[x for x in entries(old) if x[0].lower().endswith('building_list.xml')]
    fo=open(old,'rb'); fo.seek(Eo[0][2]); TO=fo.read(Eo[0][1]).decode('utf-8','replace')
    BO=[(m.group(1),dict(re.findall(r"(\w+)='([^']*)'",m.group(2)))) for m in re.finditer(r"<BATTLEFIELD_BUILDING key='([^']+)'([^>]*)>",TO)]
    sig=lambda k,d:(k,round(float(d['position_x']),2),round(float(d['position_y']),2),round(float(d['position_z']),2),round(float(d['orientation_j']),3),round(float(d['orientation_w']),3),d.get('lite'))
    A=collections.Counter(sig(k,d) for k,d in B); O_=collections.Counter(sig(k,d) for k,d in BO)
    add=A-O_; rem=O_-A
    print('against jerusalem_test22: buildings %d -> %d | new or moved in: %d | gone or moved out: %d'%(len(BO),len(B),sum(add.values()),sum(rem.values())))
    ka=collections.Counter(s[0] for s in add.elements()); kr=collections.Counter(s[0] for s in rem.elements())
    for k in sorted(set(ka)|set(kr)):
        if k.startswith('crusader_jerusalem_fort') or abs(ka[k]-kr[k])>0 or ka[k]>=3:
            print('   %-58s +%d -%d'%(k,ka[k],kr[k]))
    print('   fort pieces added or moved in:'); 
    for s in sorted(add.elements()):
        if s[0].startswith('crusader_jerusalem_fort'): print('     +',s[0].replace('crusader_jerusalem_fort_',''),'tile x %.2f z %.2f y %.2f  (TEd X %.1f Y %.1f)'%(s[1],s[3],s[2],2*s[1],2*(1024-s[3])),'lite' if s[6]=='true' else '')
    print('   fort pieces gone or moved out:')
    for s in sorted(rem.elements()):
        if s[0].startswith('crusader_jerusalem_fort'): print('     -',s[0].replace('crusader_jerusalem_fort_',''),'tile x %.2f z %.2f y %.2f  (TEd X %.1f Y %.1f)'%(s[1],s[3],s[2],2*s[1],2*(1024-s[3])))
# 4. keys in packs
have=set()
for pk in os.listdir(D):
    if pk.lower().endswith('.pack') and ('model' in pk.lower() or 'crusader' in pk.lower() or pk.lower() in ('data.pack',)):
        try:
            for n,s,o in entries(D+pk):
                nl=n.lower()
                if nl.endswith('_tech.cs2.parsed'): have.add(nl.split('\\')[-1][:-16])
        except Exception as e: print('   could not index',pk,repr(e)[:60])
miss=[k for k in keys if k.lower() not in have]
print('building keys without a tech file in a models pack of data:',len(miss),sorted(miss)[:12])
vm=pickle.load(open(h+'/vanilla_mb.pkl','rb')); vkeys={r[1].lower() for r in vm}
import json; J=json.load(open(h+'/db_listes_19dec.json'))
# 5. deployment
t=open(BF+'deployment_areas.xml').read()
for al in re.finditer(r"<ALLIANCE id='(\d+)'>(.*?)</ALLIANCE>",t,re.S):
    for da in re.finditer(r"<deployment_area id='(\d+)' category='(\w+)'>(.*?)</deployment_area>",al.group(2),re.S):
        ty=collections.Counter(re.findall(r"<boundary type='([^']+)'",da.group(3))); print('deployment: alliance',al.group(1),'area',da.group(1),da.group(2),dict(ty))
# 6. save data for the geometry checks
O={}
for fn in ('go_outlines.xml','non_terrain_outlines.xml','terrain_outlines.xml'):
    x=open(BF+fn).read(); O[fn]=[[(float(a),float(b)) for a,b in re.findall(r"<position x='([^']+)' y='([^']+)'/>",o)] for o in re.findall(r'<OUTLINE>(.*?)</OUTLINE>',x,re.S)]
    print(fn,len(O[fn]),'outlines')
pickle.dump((O,TX),open(h+'/j24.pkl','wb'))
H,info=chmf.decode(open(BF+'hf_height_map.data','rb').read()); np.save(h+'/H24.npy',H); print('heights',H.shape,'min %.1f max %.1f'%(H.min(),H.max()),info[:5])
g=open(h+'/geo7.py').read().replace('~/j7.pkl','~/j24.pkl').replace('~/H7.npy','~/H24.npy'); open(h+'/geo24.py','w').write(g)
