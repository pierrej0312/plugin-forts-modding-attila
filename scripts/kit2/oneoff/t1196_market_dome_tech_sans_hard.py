# turn 1196, run on the PC as: cd "$HOME"; python3 - <<'E' ... E
# Extracts the two market domes from crusader_models.pack into final_mod, and in their tech removes every type-5 line (hard outline) and every no-go ring.
import os,sys; sys.path.insert(0,os.path.expanduser('~')); from packidx import entries
import cs2rw
P=os.path.expanduser('~/mnt/Total War Attila/data/crusader_models.pack'); RB=os.path.expanduser('~/mnt/attila modding/working_models/final_mod/RigidModels/Buildings/'); f=open(P,'rb')
for n,s,o in entries(P):
    p=n.split('\\')
    if len(p)==4 and p[2].lower() in ('crusader_jerusalem_market_dome_straight','crusader_jerusalem_market_dome_junction'):
        d=RB+p[2]; os.makedirs(d,exist_ok=True); f.seek(o); b=f.read(s)
        if p[3].lower().endswith('_tech.cs2.parsed'):
            t=cs2rw.read(b); assert cs2rw.write(t)==b, 'relecture non identique'
            n5=0; ng=0
            for pc in t['pieces']:
                for de in pc['destructs']:
                    k=[l for l in de['lines'] if l['type']!=5]; n5+=len(de['lines'])-len(k); de['lines']=k; ng+=len(de['nogo']); de['nogo']=[]
            nb=cs2rw.write(t); r=cs2rw.read(nb); de=r['pieces'][0]['destructs'][0]
            print(p[2],'| hard retires',n5,'no-go retires',ng,'| reste: lignes',[(l['name'],l['type']) for l in de['lines']],'nogo',len(de['nogo']),'collision faces',len(de['collision']['faces']),'| octets',len(b),'->',len(nb)); b=nb
        open(d+'/'+p[3],'wb').write(b)
for k in ('crusader_jerusalem_market_dome_straight','crusader_jerusalem_market_dome_junction'): print(k, sorted(os.listdir(RB+k)))
