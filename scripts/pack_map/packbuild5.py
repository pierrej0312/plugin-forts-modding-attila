# v5 (28 dec) : SET="cle:champ=valeur" (battlefield_buildings).
# v4 (19 dec, 14 h) : remplit aussi les listes EFLines et DockingLines de models_building pour nos cles (LISTES=fichier json).
# v3 (19 dec) : retire aussi les entrees et lignes db dont le nom contient EXCL (coin_m7).
# Construit un nouveau pack = pack existant + fichiers de final_mod manquants + lignes db ajoutees. Reprenable (etat dans <out>.etat).
import sys, os, struct, json, time, pickle
EXCL=os.environ.get('EXCL','coin_m7')
sys.path.insert(0, os.path.expanduser('~')); from packidx import entries; from dbcodec import parse, build
W=os.path.expanduser('~/mnt/attila modding/working_models/final_mod'); RB=W+'/RigidModels/Buildings'
DBT={'battlefield_buildings_tables':'db\\battlefield_buildings_tables\\crusader_battlefield_buildings','models_building_tables':'db\\models_building_tables\\crusader_models_building'}
def tsv(t):
    L=open(f'{W}/db/{t}/lignes_a_ajouter_{t[:-7]}.tsv',encoding='utf-8').read().split('\n'); h=L[0].split('\t')
    return [dict(zip(h,l.split('\t'))) for l in L[1:] if l.strip()]
def conv(ty,v):
    if ty=='StringU8': return v
    if ty=='OptionalStringU8': return v if v!='' else None
    if ty=='I32': return int(v)
    if ty=='F32': return float(v)
    if ty=='Boolean': assert v in ('true','false'),v; return v=='true'
    raise ValueError(ty)
def new_db(src_pack, t):
    import io
    e={n:(s,o) for n,s,o in entries(src_pack)}; s,o=e[DBT[t]]; f=open(src_pack,'rb'); f.seek(o); b=f.read(s)
    head,ver,fields,rows=parse(b,t);
    if t.startswith('battle') and os.environ.get('SET'):          # v5 (28 dec) : SET="cle:champ=valeur" change un champ d'une ligne existante de battlefield_buildings
        kk,fv=os.environ['SET'].split(':'); fn,val=fv.split('='); i=[n for n,ty in fields].index(fn); hit=[r for r in rows if r[0]==kk]; assert len(hit)==1
        print('SET',kk,fn,hit[0][i],'->',conv(fields[i][1],val)); hit[0][i]=conv(fields[i][1],val)
    n0=len(rows); rows=[r for r in rows if not (EXCL and any(isinstance(x,str) and EXCL in x for x in r))]; print(t,'lignes retirees',n0-len(rows)); keys={(r[0] if t.startswith('battle') else r[1]) for r in rows}; add=[]
    for d in tsv(t):
        if t.startswith('battle'): row=[conv(ty,d[n]) for n,ty in fields]
        else:
            assert ver==3
            row=[d['display_path'].rstrip('/') or None, d['key'], d['model_file'], int(d['entier']), [], []]
        k=row[0] if t.startswith('battle') else row[1]
        if k not in keys: add.append(row)
    if t.startswith('models') and os.environ.get('LISTES'):
        J=json.load(open(os.environ['LISTES'])); nf=0
        for r in rows+add:
            if r[1] in J['ef']: f32=lambda v: struct.unpack('<f',struct.pack('<f',v))[0]; r[4]=[[x[0],int(x[1])]+[f32(v) for v in x[2:]] for x in J['ef'][r[1]]]; r[5]=[[x[0]]+[f32(v) for v in x[1:]] for x in J['dock'].get(r[1],[])]; nf+=1
        print('listes remplies', nf)
    nb=build(head,fields,rows+add); assert parse(nb,t)[3]==rows+add
    return nb, len(rows), len(add)
def plan(src_pack):
    ex=entries(src_pack); have={n.lower() for n,_,_ in ex}; items=[]
    dbs={DBT[t]:new_db(src_pack,t) for t in DBT} if (os.environ.get('REPLACE')!='1' or os.environ.get('DB')=='1') else {}
    REP=os.environ.get('REPLACE')=='1'
    nex=len(ex); ex=[x for x in ex if not (EXCL and EXCL in x[0])]; print('entrees retirees', nex-len(ex))
    for n,s,o in ex:
        parts=n.split('\\')
        loc=f'{RB}/{parts[2]}/{parts[3]}' if REP and len(parts)==4 and parts[0].lower()=='rigidmodels' else None
        if n in dbs: items.append((n,('b',dbs[n][0])))
        elif loc and os.path.exists(loc): items.append((n,('f',loc)))
        else: items.append((n,('p',o,s)))
    added=0
    for d in sorted(os.listdir(RB)):
        for fn in sorted(os.listdir(f'{RB}/{d}')):
            n=f'RigidModels\\Buildings\\{d}\\{fn}'
            if n.lower() in have: continue
            items.append((n,('f',f'{RB}/{d}/{fn}'))); added+=1
    items.sort(key=lambda x:x[0].lower())
    info={t:(v[1],v[2]) for t,v in dbs.items()}; info['remplaces']=sum(1 for _,x in items if x[0]=='f')
    return items, added, info
def size(src):
    return len(src[1]) if src[0]=='b' else src[2] if src[0]=='p' else os.path.getsize(src[1])
if __name__=='__main__':
    src_pack, out = sys.argv[1], sys.argv[2]; st=out+'.etat'
    if not os.path.exists(st):
        items,added,info=plan(src_pack); print('fichiers ajoutes', added, '| db (lignes avant, ajoutees)', info)
        f=open(src_pack,'rb'); hd=f.read(28); typ=hd[4:8]; ts=hd[24:28]
        idx=b''.join(struct.pack('<I',size(s))+n.encode('latin1')+b'\0' for n,s in items)
        header=b'PFH4'+typ+struct.pack('<4I',0,0,len(items),len(idx))+ts
        open(out,'wb').write(header+idx); pickle.dump({'items':items,'k':0},open(st,'wb'))
        print('entete ecrit', len(items), 'entrees, total attendu', 28+len(idx)+sum(size(s) for _,s in items)); sys.exit(0)
    S=pickle.load(open(st,'rb')); items=S['items']; k=S['k']; t0=time.time(); src=open(src_pack,'rb'); o=open(out,'ab')
    while k<len(items) and time.time()-t0<150:
        n,s=items[k]
        if s[0]=='b': o.write(s[1])
        elif s[0]=='f': o.write(open(s[1],'rb').read())
        else:
            src.seek(s[1]); left=s[2]
            while left: c=src.read(min(left,64<<20)); o.write(c); left-=len(c)
        k+=1
    o.close(); S['k']=k; pickle.dump(S,open(st,'wb')); print('ecrit', k, '/', len(items), 'taille', os.path.getsize(out))
