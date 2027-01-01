# Turn 1117, tool Bash (cloud workspace). Inline one-off: removes every EF line from the installed tech
# file of crusader_jerusalem_fort_straight_narrow. The Python body below is copied as it was.
# Shell lines that surrounded it in the same command (not Python, kept for the record):
#   before: cd /root/w; K=crusader_jerusalem_fort_straight_narrow; T=wm/working_models/$K/compiles/${K}_tech.cs2.parsed; mkdir -p wm/sauve_tech_avant_narrow_21dec; cp $T wm/sauve_tech_avant_narrow_21dec/; md5sum $T; python3 - <<'E'
#   after : mkdir -p /mnt/user-data/outputs; cp $T /mnt/user-data/outputs/narrow_tech_sans_ef_21dec.cs2.parsed; md5sum $T
# Then, same turn: the result was committed to the PC as
#   ~/mnt/attila modding/working_models/_to_delete/narrow_tech_sans_ef_21dec.cs2.parsed
# and copied by device_bash over
#   working_models/crusader_jerusalem_fort_straight_narrow/compiles/<K>_tech.cs2.parsed
#   working_models/final_mod/RigidModels/Buildings/<K>/<K>_tech.cs2.parsed
# (old ones moved to _to_delete/rangement_2026-12-15/remplaces_21dec_narrow/{compiles,final_mod}).
import sys; sys.path.insert(0,'/root/w'); import cs2rw
K='crusader_jerusalem_fort_straight_narrow'; T=f'/root/w/wm/working_models/{K}/compiles/{K}_tech.cs2.parsed'
raw=open(T,'rb').read(); D=cs2rw.read(raw); assert cs2rw.write(D)==raw
n=0
for pc in D['pieces']:
    for ds in pc['destructs']: n+=len(ds['eflines']); ds['eflines']=[]
out=cs2rw.write(D); D2=cs2rw.read(out)
assert sum(len(ds['eflines']) for pc in D2['pieces'] for ds in pc['destructs'])==0
assert [len(ds['platforms']['polys']) for pc in D2['pieces'] for ds in pc['destructs']]==[len(ds['platforms']['polys']) for pc in cs2rw.read(raw)['pieces'] for ds in pc['destructs']]
open(T,'wb').write(out); print('lignes retirees',n,len(raw),'->',len(out))
