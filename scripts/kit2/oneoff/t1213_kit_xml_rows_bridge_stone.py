# turn 1213, run on the PC inside one device_bash command. Shell lines before this block, same command:
#   cd "$HOME"; K="$HOME/mnt/assembly_kit/raw_data"; W="$HOME/mnt/attila modding/working_models"; key=crusader_jerusalem_fort_bridge_stone
#   cp tmp/pont/$key.cs2 "$K/art/battle/land/models/architecture/crusader/$key.cs2"
#   cp "$K/db/battlefield_buildings.xml" "$K/db/battlefield_buildings.xml.avant_22dec"; cp "$K/db/models_building.xml" "$K/db/models_building.xml.avant_22dec"
#   python3 - <<'E'   (the block below)
# (tmp/pont/$key.cs2 = output of: python3 "$W/scripts/pont_relief_cs2.py" "$A/global/grounds/global_ground_10x10.CS2" tmp/pont/crusader_jerusalem_fort_bridge_stone.cs2
#  with A="$HOME/mnt/assembly_kit/raw_data/art/battle/land/models/architecture")
# Adds one row per table for the flat bridge, cloned from the bridge_stone_1 row, height_map_mesh = 1.
import os,re,uuid,time
K=os.path.expanduser('~/mnt/assembly_kit/raw_data/db/'); key='crusader_jerusalem_fort_bridge_stone'
for f,tag in (('battlefield_buildings.xml','battlefield_buildings'),('models_building.xml','models_building')):
    b=open(K+f,'rb').read().decode('utf-8'); assert key not in b
    m=re.search(r'<%s record_uuid="[^"]*"[^>]*>\r\n(?:(?!</%s>).)*?<key>bridge_stone_1</key>.*?</%s>\r\n'%(tag,tag,tag),b,re.S); row=m.group(0)
    row=re.sub(r'record_uuid="\{[^}]*\}"','record_uuid="{%s}"'%uuid.uuid4(),row,1)
    row=re.sub(r'record_timestamp="\d+"','record_timestamp="%d"'%int(time.time()*1000),row,1)
    if tag=='battlefield_buildings':
        row=row.replace('<key>bridge_stone_1</key>','<key>%s</key>'%key).replace('<model>bridge_stone_1</model>','<model>%s</model>'%key).replace('<height_map_mesh>0</height_map_mesh>','<height_map_mesh>1</height_map_mesh>')
    else:
        row=row.replace('art/battle/land/models/architecture/global/bridges/bridge_stone_1.cs2','art/battle/land/models/architecture/crusader/%s.cs2'%key).replace('bridge_stone_1',key).replace('<display_path>global/bridges</display_path>','<display_path>Crusader/Jerusalem/fort</display_path>')
    assert b.endswith('</dataroot>\r\n'); nb=b[:-len('</dataroot>\r\n')]+row+'</dataroot>\r\n'
    open(K+f,'wb').write(nb.encode('utf-8')); print(f,len(b),'->',len(nb)); print(row.replace('\r\n',' ')[:900])
