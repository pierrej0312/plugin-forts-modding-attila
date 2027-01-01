import struct
def us8(b,i): n=struct.unpack_from('<H',b,i)[0]; return b[i+2:i+2+n].decode('latin1'), i+2+n
def us16(b,i): n=struct.unpack_from('<H',b,i)[0]; return b[i+2:i+2+2*n].decode('utf-16le'), i+2+2*n
def read_mb(b, guid=True):
    i=0
    if guid: i=4; n=struct.unpack_from('<H',b,i)[0]; i+=2+2*n
    mk,ver=struct.unpack_from('<4sI',b,i); i+=8; i+=1; cnt=struct.unpack_from('<I',b,i)[0]; i+=4
    rows=[]
    for _ in range(cnt):
        r={}
        if b[i]: r['display_path'],i=us8(b,i+1)
        else: r['display_path']=None; i+=1
        r['key'],i=us8(b,i); r['logic_file'],i=us8(b,i); r['unknown']=struct.unpack_from('<I',b,i)[0]; i+=4
        ne=struct.unpack_from('<I',b,i)[0]; i+=4; E=[]
        for _ in range(ne):
            nm,i=us16(b,i); a=struct.unpack_from('<I',b,i)[0]; i+=4; v=struct.unpack_from('<9f',b,i); i+=36
            E.append({'name':nm,'action':a,'start':v[0:3],'end':v[3:6],'dir':v[6:9]})
        nd=struct.unpack_from('<I',b,i)[0]; i+=4; D=[]
        for _ in range(nd):
            nm,i=us16(b,i); v=struct.unpack_from('<6f',b,i); i+=24
            D.append({'name':nm,'start':v[0:2],'end':v[2:4],'dir':v[4:6]})
        r['EFLines']=E; r['DockingLines']=D; rows.append(r)
    assert i==len(b), (i,len(b))
    return ver,rows
BB_COLS=['key','category','model','audio_material','hit_points','gun_type','onscreen_name','ignition_threshold','radar_icon','visible_in_public_ted','fortwall_penetration_chance','collision_3d','destruct_thresholds','joiner','auxiliary','burn_rate','height_map_mesh','can_burn','visibility_mode','blood_pack_model_override_folder']
BB_T={'key':'s','category':'s','model':'s','audio_material':'s','hit_points':'i','gun_type':'o','onscreen_name':'o','ignition_threshold':'i','radar_icon':'o','visible_in_public_ted':'b','fortwall_penetration_chance':'i','collision_3d':'b','destruct_thresholds':'o','joiner':'b','auxiliary':'b','burn_rate':'f','height_map_mesh':'b','can_burn':'b','visibility_mode':'s','blood_pack_model_override_folder':'o'}
def read_bb(b, guid=True):
    i=0
    if guid: i=4; n=struct.unpack_from('<H',b,i)[0]; i+=2+2*n
    mk,ver=struct.unpack_from('<4sI',b,i); i+=8; i+=1; cnt=struct.unpack_from('<I',b,i)[0]; i+=4
    rows=[]
    for _ in range(cnt):
        r={}
        for c in BB_COLS:
            t=BB_T[c]
            if t=='s': r[c],i=us8(b,i)
            elif t=='o':
                if b[i]: r[c],i=us8(b,i+1)
                else: r[c]=None; i+=1
            elif t=='i': r[c]=struct.unpack_from('<i',b,i)[0]; i+=4
            elif t=='f': r[c]=struct.unpack_from('<f',b,i)[0]; i+=4
            elif t=='b': r[c]=b[i]; i+=1
        rows.append(r)
    assert i==len(b),(i,len(b))
    return ver,rows
