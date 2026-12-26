# turn 1233, run on the PC inside one device_bash command. Shell lines before this block, same command:
#   cd "$HOME"; K="$HOME/mnt/assembly_kit/raw_data"; W="$HOME/mnt/attila modding/working_models"; key=crusader_jerusalem_fort_bridge_stone_half
#   cp "$W/$key/$key.cs2" "$K/art/battle/land/models/architecture/crusader/$key.cs2"
#   cp "$K/db/battlefield_buildings.xml" "$K/db/battlefield_buildings.xml.avant_pont_demi"; cp "$K/db/models_building.xml" "$K/db/models_building.xml.avant_pont_demi"
#   python3 - <<'E'   (the block below)
# Adds one row per Assembly Kit table for the half-length bridge, cloned from the row of crusader_jerusalem_fort_bridge_stone (itself added at turn 1213, file 0010).
import os,re,uuid,time
K=os.path.expanduser('~/mnt/assembly_kit/raw_data/db/'); src='crusader_jerusalem_fort_bridge_stone'; key=src+'_half'
for f,tag in (('battlefield_buildings.xml','battlefield_buildings'),('models_building.xml','models_building')):
    b=open(K+f,'rb').read().decode('utf-8'); assert key not in b
    m=re.search(r'<%s record_uuid="[^"]*"[^>]*>\r\n(?:(?!</%s>).)*?<key>%s</key>.*?</%s>\r\n'%(tag,tag,src,tag),b,re.S); row=m.group(0)
    row=re.sub(r'record_uuid="\{[^}]*\}"','record_uuid="{%s}"'%uuid.uuid4(),row,1); row=re.sub(r'record_timestamp="\d+"','record_timestamp="%d"'%int(time.time()*1000),row,1)
    row=row.replace(src,key); assert b.endswith('</dataroot>\r\n'); nb=b[:-13]+row+'</dataroot>\r\n'
    open(K+f,'wb').write(nb.encode('utf-8')); print(f,'lignes avec la cle:',nb.count('<key>%s</key>'%key), 'height_map_mesh 1' if '<height_map_mesh>1</height_map_mesh>' in row else '', re.findall(r'<cs2_file>[^<]*',row))
