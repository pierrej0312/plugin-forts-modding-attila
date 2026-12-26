# Turn 1263 - PC (device shell, cd "$HOME"; python3 - <<'E'), verbatim.
# Copies the author's 12 recompiled models from the kit to final_mod, adds the 2nd hard outline + 2nd nogo to the two armenian sabats,
# renames hardNN -> outlineNN_hard on the sabats and on the citadel massif (all pieces, all destructs), massif also written to working_models/<k>/compiles.
import os,sys,shutil; sys.path.insert(0,os.path.expanduser('~')); from packidx import entries; import cs2rw
A=os.path.expanduser('~/mnt/assembly_kit/working_data/RigidModels/Buildings/'); W=os.path.expanduser('~/mnt/attila modding/working_models/'); F=W+'final_mod/RigidModels/Buildings/'; D=os.path.expanduser('~/mnt/Total War Attila/data/crusader_models.pack')
E={n.lower() for n,s,o in entries(D)}
K=['arcade-big-top','armenian_sabat','armenian_sabat2','christian_sabbat_wood_large','christian_sabbat_wood_medium','rich_house16','cloth_tiny','cloth_large','urb_velum_01','urb_velum_02','urb_velum_03','urb_velum_04']
n=0
for s in K:
    k='crusader_jerusalem_'+s; os.makedirs(F+k,exist_ok=True)
    for f in sorted(os.listdir(A+k)):
        if ('rigidmodels\\buildings\\%s\\%s'%(k,f)).lower() in E: shutil.copyfile(A+k+'/'+f,F+k+'/'+f); n+=1
        elif f.endswith(('.rigid_model_v2','.cs2.parsed','.anim','.meta')): print('   pas dans le pack, non copie :',f)
print(n,'fichiers copies dans final_mod')
def rect(cx,cz,hx,hz): return [[cx+hx,0.0,cz+hz],[cx-hx,0.0,cz+hz],[cx-hx,0.0,cz-hz],[cx+hx,0.0,cz-hz]]
ADD={'armenian_sabat':rect(-11.188437461853027,0.0,4.911,8.081),'armenian_sabat2':rect(9.119014739990234,-0.15778261423110962,2.855,11.186)}
def ren(d):
    for l in d['lines']:
        if l['type']==5:
            base,nm=l['name'].rsplit('_',1)
            if nm.startswith('hard'): l['name']='%s_outline%s_hard'%(base,nm[4:])
for s,r in ADD.items():
    k='crusader_jerusalem_'+s; p=F+k+'/'+k+'_tech.cs2.parsed'; t=cs2rw.read(open(p,'rb').read())
    d=[x for x in t['pieces'] if x['name']=='piece01'][0]['destructs'][0]; h=[l for l in d['lines'] if l['type']==5]; assert len(h)==1 and len(d['nogo'])==1
    d['lines'].append(dict(name=h[0]['name'][:-2]+'02',verts=r,type=5)); d['nogo'].append([([v[0],v[2]],2) for v in r]); ren(d)
    open(p,'wb').write(cs2rw.write(t)); q=[x for x in cs2rw.read(open(p,'rb').read())['pieces'] if x['name']=='piece01'][0]['destructs'][0]
    print(s,[(l['name'].split('destruct01_')[-1],[(round(v[0],2),round(v[2],2)) for v in l['verts']]) for l in q['lines']],'nogo',len(q['nogo']))
k='crusader_jerusalem_fort_citadelle_massif'; p=F+k+'/'+k+'_tech.cs2.parsed'; bk=W+'_to_delete/rangement_2026-12-15/remplaces_22dec_massif_ground_ad/'+k+'_tech_sans_ground_ad_contours_hard.cs2.parsed'; shutil.copyfile(p,bk)
t=cs2rw.read(open(p,'rb').read())
for pc in t['pieces']:
    for d in pc['destructs']: ren(d)
b=cs2rw.write(t); open(p,'wb').write(b); open(W+k+'/compiles/'+k+'_tech.cs2.parsed','wb').write(b)
print('massif',[(d['name'],[l['name'].split(d['name']+'_')[-1] for l in d['lines']]) for pc in cs2rw.read(b)['pieces'] for d in pc['destructs'] if d['lines']])
