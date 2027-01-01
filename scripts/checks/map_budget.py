# Budget of a compiled siege map against the game's limits known so far (29 Dec 2026): counts, distinct models, textures the map makes the game load.
# usage: python3 budget.py <battlefield folder> ; reads the packs of data (read only). Vanilla maxima measured on the 1 291 vanilla tiles on 29 Dec 2026.
import os,re,sys,struct,collections,pickle,time
sys.path.insert(0,os.path.expanduser('~')); from packidx import entries
BF=sys.argv[1].rstrip('/')+'/'; D=os.path.expanduser('~/mnt/Total War Attila/data/')
t=open(BF+'building_list.xml',encoding='utf-8',errors='replace').read(); keys=collections.Counter(re.findall(r"<BATTLEFIELD_BUILDING key='([^']+)'",t))
pm=open(BF+'prop_marker.markers','rb').read() if os.path.exists(BF+'prop_marker.markers') else b''; ndec=struct.unpack('<I',pm[128:132])[0] if len(pm)>=132 else 0
trees=sum(os.path.getsize(BF+f) for f in os.listdir(BF) if f.endswith('tree_list.bin') and 'outfield' not in f)
print('buildings %d | distinct keys %d | prop markers (decals, props) %d (largest vanilla map 31 997) | building list %.2f MB (vanilla max 1.93) | tree lists %.1f MB (vanilla max 6.0)'%(sum(keys.values()),len(keys),ndec,os.path.getsize(BF+'building_list')/1e6,trees/1e6))
cache=os.path.expanduser('~/budget_idx.pkl'); packs=sorted(f for f in os.listdir(D) if f.endswith('.pack') and not f.startswith(('jerusalem','test','d15','wce','local_','music','sound','speech','movie')) )
sig=[(p,os.path.getsize(D+p),int(os.path.getmtime(D+p))) for p in packs]
if os.path.exists(cache) and pickle.load(open(cache,'rb'))[0]==sig: IDX=pickle.load(open(cache,'rb'))[1]
else:
    IDX={}
    for p in packs:
        try:
            for n,s,o in entries(D+p):
                nl=n.lower().replace('\\','/')
                if nl.endswith(('.rigid_model_v2','.dds')): IDX.setdefault(nl,(p,s,o))
        except Exception as e: print('pack skipped',p,str(e)[:60])
    pickle.dump((sig,IDX),open(cache,'wb'))
bymodel=collections.defaultdict(list)
for n in IDX:
    if n.endswith('.rigid_model_v2') and n.startswith('rigidmodels/buildings/'): bymodel[n.split('/')[2]].append(n)
tex={}; mdl=0; nmdl=0; missing=[]; per=collections.Counter(); fh={}
for k in keys:
    fs=bymodel.get(k.lower(),[])
    if not fs: missing.append(k); continue
    for n in fs:
        p,s,o=IDX[n]; mdl+=s; nmdl+=1; f=fh.setdefault(p,open(D+p,'rb')); f.seek(o); b=f.read(s)
        for m in set(re.findall(rb'[\w\\/\-. ]+\.dds',b,re.I)):
            tn=m.decode('latin1').lower().replace('\\','/').lstrip('/')
            c=[tn, 'rigidmodels/buildings/textures/'+tn.split('/')[-1]]
            hit=next((x for x in c if x in IDX),None)
            if hit:
                if hit not in tex: tex[hit]=IDX[hit][1]
                per[(k,hit)]=IDX[hit][1]
tot=sum(tex.values()); print('models: %d files of %d keys, %.0f MB | textures referenced and found in the packs: %d, %.0f MB (20 Dec: 1 611 MB before the reduction, 458 MB of crusader textures after) | keys with no model file found: %d %s'%(nmdl,len(keys)-len(missing),mdl/1e6,len(tex),tot/1e6,len(missing),missing[:6]))
own=collections.Counter(); users=collections.Counter(h for (_,h) in per)
for (k,h),s in per.items():
    if users[h]==1: own[k]+=s
print('heaviest keys by textures no other key of the map uses (MB):',[(k.replace('crusader_jerusalem_',''),round(v/1e6)) for k,v in own.most_common(8)])
print('biggest textures (MB):',[(n.split('/')[-1][:44],round(s/1e6)) for n,s in sorted(tex.items(),key=lambda x:-x[1])[:6]])
