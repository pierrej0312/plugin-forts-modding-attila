import os,sys,re,collections; sys.path.insert(0,os.path.expanduser('~'))
from packidx import entries
D=os.path.expanduser('~/mnt/Total War Attila/data/')
tot=collections.Counter(); ex={}; permap=collections.Counter(); multi=[]; n=0
for pn in ('tiles.pack','tiles4.pack'):
    p=D+pn; E=entries(p); f=open(p,'rb')
    for nm,s,o in E:
        if not nm.lower().endswith('capture_location_list.xml'): continue
        f.seek(o); t=f.read(s).decode('utf-8','replace'); n+=1; mp='/'.join(nm.replace('\\','/').split('/')[-3:-1])
        rec=[dict(re.findall(r"(\w+)='([^']*)'",r)) for r in re.findall(r'<CAPTURE_LOCATION\b([^>]*)',t)]
        for a in rec:
            k=(a.get('capture_point_type_v2'),a.get('database_key'),'radius' if float(a.get('radius','0') or 0)>0 else 'polygon','buildings' if a.get('building_list') else 'no building'); tot[k]+=1; ex.setdefault(k,mp)
        mj=[a for a in rec if 'MAJOR' in a.get('capture_point_type_v2','')]; permap[len(mj)]+=1
        if len(mj)>=2 and len(multi)<5: multi.append((mp,[(a.get('database_key'),a.get('radius'),len(a.get('capture_point_list','').split(';'))) for a in mj]))
print('vanilla maps read:',n)
for k,v in sorted(tot.items(),key=lambda x:-x[1]): print(v,k,'| e.g.',ex[k])
print('maps by number of MAJOR points:',sorted(permap.items()))
for m in multi: print('  several majors:',m)
