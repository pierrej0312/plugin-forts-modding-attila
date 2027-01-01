# compare every file of final_mod\RigidModels\Buildings with the entry of the same name in a pack (resumable: state in ~/cmp_fm_pack.state)
import os,sys,time,pickle
sys.path.insert(0,os.path.expanduser('~')); import packidx
p=sys.argv[1]; RB=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/RigidModels/Buildings'); st=os.path.expanduser('~/cmp_fm_pack.state')
S=pickle.load(open(st,'rb')) if os.path.exists(st) else {'k':0,'diff':[],'n':0,'pack':p}
if S['pack']!=p: S={'k':0,'diff':[],'n':0,'pack':p}
E=packidx.entries(p); f=open(p,'rb'); t0=time.time(); k=S['k']
while k<len(E) and time.time()-t0<140:
    n,s,o=E[k]; parts=n.split('\\'); k+=1
    if len(parts)!=4 or parts[0].lower()!='rigidmodels': continue
    loc=f'{RB}/{parts[2]}/{parts[3]}'
    if not os.path.exists(loc): continue
    S['n']+=1
    if os.path.getsize(loc)!=s: S['diff'].append((n,'taille',s,os.path.getsize(loc))); continue
    f.seek(o)
    if f.read(s)!=open(loc,'rb').read(): S['diff'].append((n,'contenu',s,s))
S['k']=k; pickle.dump(S,open(st,'wb')); print('entrées vues',k,'/',len(E),'| comparées',S['n'],'| différentes',len(S['diff']))
for d in S['diff'][:40]: print('  ',d)
