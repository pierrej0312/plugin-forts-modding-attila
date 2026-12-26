# turn 1231, run on the PC. Adds the row of crusader_jerusalem_fort_bridge_stone_half to the two final_mod db .tsv files, cloned from the flat bridge row. Called as:
#   cd "$HOME"; W="$HOME/mnt/attila modding/working_models"; K=crusader_jerusalem_fort_bridge_stone; H=${K}_half
#   for t in battlefield_buildings models_building; do f="$W/final_mod/db/${t}_tables/lignes_a_ajouter_$t.tsv"; cp "$f" "$f.avant_pont_demi"; python3 - "$f" <<'E'
#   (the block below)
#   E
#   done
# Then, same command (the sed is an edit of pont_relief_cs2.py, listed in INDEX.md, not copied as a file):
#   sed -i 's/^HW, HL, D, AD, AL, E = 8.1, 14.73, 14.55, 1.25, 2.5, 0.05$/HW, HL, D, AD, AL, E = 8.1, (float(sys.argv[3]) if len(sys.argv) > 3 else 14.73), 14.55, 1.25, 2.5, 0.05          # optional 3rd argument: half length of the deck (7.365 for the half module)/' "$W/scripts/pont_relief_cs2.py"; grep -c "sys.argv\[3\]" "$W/scripts/pont_relief_cs2.py"
#   python3 "$W/scripts/pont_relief_cs2.py" "$HOME/mnt/assembly_kit/raw_data/art/battle/land/models/architecture/global/grounds/global_ground_10x10.CS2" "$W/$H/$H.cs2" 7.365
#   python3 "$W/scripts/pont_relief_cs2.py" "$HOME/mnt/assembly_kit/raw_data/art/battle/land/models/architecture/global/grounds/global_ground_10x10.CS2" /tmp/chk.cs2 && cmp /tmp/chk.cs2 "$HOME/mnt/assembly_kit/raw_data/art/battle/land/models/architecture/crusader/$K.cs2" && echo "pont plat du kit inchange"
import sys
f=sys.argv[1]; b=open(f,encoding='utf-8').read(); k='crusader_jerusalem_fort_bridge_stone'; nl='\r\n' if '\r\n' in b else '\n'
L=b.split(nl); row=[l for l in L if l.split('\t')[0]==k]; assert len(row)==1 and not any(l.startswith(k+'_half\t') for l in L)
new=row[0].replace(k,k+'_half'); i=L.index(row[0]); L.insert(i+1,new); open(f,'w',encoding='utf-8',newline='').write(nl.join(L)); print(new[:230])
