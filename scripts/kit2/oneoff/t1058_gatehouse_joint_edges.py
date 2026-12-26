# Recovered from the chat transcript, turn 1058. Inline one-off that corrected the gatehouse tech (intact state, the four
# end platforms) and wrote the result to /tmp/gh_tech_fix.cs2.parsed. That file was then INSTALLED in turn 1061:
#   - container: cp /tmp/gh_tech_fix.cs2.parsed /root/w/wm/working_models/$K/compiles/${K}_tech.cs2.parsed
#   - PC: copied (as gh_tech_fix_20dec.cs2.parsed) over working_models/$K/compiles/${K}_tech.cs2.parsed and
#     working_models/final_mod/RigidModels/Buildings/$K/${K}_tech.cs2.parsed  (K=crusader_jerusalem_fort_gatehouse)
# The same correction was saved as a script in turn 1061: gatehouse_jonction_bouts.py (file 0014), and turn 1061 checked with cmp
# that the script gives a file identical to /tmp/gh_tech_fix.cs2.parsed.
# Original shell line before the Python (kept as a comment):
#   cd /root/w; K=crusader_jerusalem_fort_gatehouse; mkdir -p /root/w/wm/sauve_tech_avant_gatehouse_20dec; cp wm/working_models/$K/compiles/${K}_tech.cs2.parsed /root/w/wm/sauve_tech_avant_gatehouse_20dec/; python3 - <<'E'
# The Python below was copied by hand from the transcript (original paths kept).
import sys; sys.path.insert(0,'/root/w'); import cs2rw
K='crusader_jerusalem_fort_gatehouse'; WM='/root/w/wm/working_models'
src=f'{WM}/{K}/compiles/{K}_tech.cs2.parsed'; raw=open(src,'rb').read(); D=cs2rw.read(raw)
assert cs2rw.write(D)==raw, 'aller-retour'
def fix(q,s):
    V=q['verts']; xs=[v[0] for v in V]; y=V[0][1]
    if max(abs(x) for x in xs)<9.9: return False
    zs=sorted(set(round(v[2],3) for v in V))
    if zs[0]>=1.9 and zs[-1]>=6.9:   # bout du tunnel, piece01
        q['verts']=[[10*s,y,3.0],[10*s,y,9.0],[8*s,y,7.0],[8*s,y,3.0]] if s<0 else [[8*s,y,3.0],[8*s,y,7.0],[10*s,y,9.0],[10*s,y,3.0]]
    else:  # bouts piece03/04 : plus de coin a z 2 sur le bord x=+-10
        q['verts']=[v for v in V if not (abs(abs(v[0])-10)<1e-3 and abs(v[2]-2)<1e-3)]
    return True
n=0
for pc in D['pieces']:
    for ds in pc['destructs']:
        if ds['index']: continue
        for q in ds['platforms']['polys']:
            s=-1 if min(v[0] for v in q['verts'])<-9.9 else 1
            if fix(q,s): n+=1; print(pc['name'],[tuple(round(c,2) for c in v) for v in q['verts']])
out='/tmp/gh_tech_fix.cs2.parsed'; open(out,'wb').write(cs2rw.write(D)); print('modifies',n)
