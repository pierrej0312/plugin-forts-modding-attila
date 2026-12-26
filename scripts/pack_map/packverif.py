# Verifie un pack construit : index relu, chaque entree comparee octet par octet a sa source (pack d'origine, fichier final_mod ou blob db). Reprenable.
import sys, os, pickle, time
sys.path.insert(0, os.path.expanduser('~')); from packidx import entries
src_pack, out = sys.argv[1], sys.argv[2]; st=out+'.etat'; vs=out+'.verif'
S=pickle.load(open(st,'rb')); items=S['items']
E=entries(out); assert [n for n,_,_ in E]==[n for n,_ in items], 'index different'
assert E[-1][2]+E[-1][1]==os.path.getsize(out), 'taille'
V=pickle.load(open(vs,'rb')) if os.path.exists(vs) else {'k':0,'bad':[]}
a=open(out,'rb'); b=open(src_pack,'rb'); t0=time.time(); k=V['k']
while k<len(items) and time.time()-t0<150:
    (n,s,o),(_,src)=E[k],items[k]; a.seek(o); d=a.read(s)
    if src[0]=='b': ok=d==src[1]
    elif src[0]=='f': ok=d==open(src[1],'rb').read()
    else: b.seek(src[1]); ok=s==src[2] and d==b.read(src[2])
    if not ok: V['bad'].append(n)
    k+=1
V['k']=k; pickle.dump(V,open(vs,'wb')); print('verifie', k,'/',len(items),'| erreurs', len(V['bad']), V['bad'][:5])
