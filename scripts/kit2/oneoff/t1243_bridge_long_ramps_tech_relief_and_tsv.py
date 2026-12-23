# Turn 1243 - PC (device shell, cd "$HOME"), one-off run right after the patch of pont_relief_cs2.py, in the same command.
# Shell lines that preceded it in the same command (they produce the .cs2 of the kit with the patched script), verbatim:
#   T="$HOME/mnt/assembly_kit/raw_data/art/battle/land/models/architecture/global/grounds/global_ground_10x10.CS2"; P=crusader_jerusalem_fort_bridge_stone
#   python3 "$S" "$T" /tmp/c1.cs2 >/dev/null && cmp /tmp/c1.cs2 "$HOME/mnt/assembly_kit/raw_data/art/battle/land/models/architecture/crusader/$P.cs2" && echo "plat inchange"; python3 "$S" "$T" /tmp/c2.cs2 7.365 >/dev/null && cmp /tmp/c2.cs2 "$W/${P}_half/${P}_half.cs2" && echo "demi inchange"
#   for spec in "_ramp_12 14.73 6.262" "_ramp_15 14.73 7.894" "_half_ramp_12 7.365 3.131" "_half_ramp_15 7.365 3.947"; do set -- $spec; python3 "$S" "$T" "$W/$P$1/$P$1.cs2" $2 $3 | tail -1; done
# Original inline code (python3 - <<'E'), verbatim: empties platforms / lines / nogo of the installed tech of the two long ramps, and adds the two half-ramp rows to the .tsv
import os,sys; sys.path.insert(0,os.path.expanduser('~')); import cs2rw
W=os.path.expanduser('~/mnt/attila modding/working_models/'); P='crusader_jerusalem_fort_bridge_stone'
for suf,hl in (('_ramp_12',14.73),('_ramp_15',14.73)):
    k=P+suf; a=W+'final_mod/RigidModels/Buildings/%s/%s_tech.cs2.parsed'%(k,k); t=cs2rw.read(open(a,'rb').read()); d=t['pieces'][0]['destructs'][0]
    bk=W+'_to_delete/rangement_2026-12-15/remplaces_22dec_pont_plat_relief/'; open(bk+k+'_tech.cs2.parsed','wb').write(open(a,'rb').read())
    print(k,'tablier logique',[(round(v[1],3),round(v[2],2)) for v in d['platforms']['polys'][0]['verts']])
    d['platforms']['polys']=[]; d['lines']=[]; d['nogo']=[]; b=cs2rw.write(t); open(a,'wb').write(b); open(W+'%s/compiles/%s_tech.cs2.parsed'%(k,k),'wb').write(b)
for t in ('battlefield_buildings','models_building'):
    f=W+'final_mod/db/%s_tables/lignes_a_ajouter_%s.tsv'%(t,t); b=open(f,encoding='utf-8').read(); open(f+'.avant_demi_rampes','w',encoding='utf-8',newline='').write(b); nl='\r\n' if '\r\n' in b else '\n'; L=b.split(nl)
    row=[l for l in L if l.split('\t')[0]==P+'_half'][0]; i=L.index(row)
    for s in ('_half_ramp_15','_half_ramp_12'):
        assert not any(l.startswith(P+s+'\t') for l in L); L.insert(i+1,row.replace(P+'_half',P+s))
    open(f,'w',encoding='utf-8',newline='').write(nl.join(L)); print(t,[l.split('\t')[0][-13:] for l in L if 'bridge_stone' in l])
