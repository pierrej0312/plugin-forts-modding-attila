import os,sys,time,json; sys.path.insert(0,os.path.expanduser('~')); import packidx; from dds_reduc import info,reduit
P=os.path.expanduser('~/mnt/Total War Attila/data/crusader_models_mod.pack')
RB=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/RigidModels/Buildings')
SV=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/sauvegarde/textures_avant_reduction_20dec')
LOG=SV+'/journal.json'; os.makedirs(SV,exist_ok=True)
J=json.load(open(LOG)) if os.path.exists(LOG) else {}
f=open(P,'rb'); t0=time.time()
for n,s,o in packidx.entries(P):
    if not n.lower().endswith('.dds') or n in J: continue
    f.seek(o); h=f.read(128); i=info(h)
    if not i or max(i[0],i[1])<=2048: continue
    if time.time()-t0>150: break
    parts=n.split('\\'); loc=f'{RB}/{parts[2]}/{parts[3]}'
    src=loc if os.path.exists(loc) else None
    if src: b=open(src,"rb").read()
    else: f.seek(o); b=f.read(s)
    r,why=reduit(b)
    if r is None: J[n]='saute '+why; continue
    sv=f'{SV}/{parts[2]}/{parts[3]}'; os.makedirs(os.path.dirname(sv),exist_ok=True)
    if src: os.rename(src,sv)
    else: open(sv,'wb').write(b)
    os.makedirs(os.path.dirname(loc),exist_ok=True); open(loc,'wb').write(r)
    J[n]=why+(' (final_mod)' if src else ' (pack)')
    json.dump(J,open(LOG,'w'),indent=0)
json.dump(J,open(LOG,'w'),indent=0); print('faits',len(J))
