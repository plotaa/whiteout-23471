"""Whiteout 17. Inspect an isolated .blend or test the commissioned beacon mechanism.
Run only in a writable copy. The original file is never saved over.
"""
import bpy, sys, json, math, hashlib
from pathlib import Path
from mathutils import Vector
file=Path(bpy.data.filepath)
folder=file.parent
view=bpy.context.view_layer
s=bpy.context.scene
o=s.objects
p=o['PATROL']
rig=o['PW17']
def check(ok,why):
    if not ok: raise ValueError(why)
def choose(vals):
    for name,v in vals.items():p[name]=float(v)
    p.update_tag()
    view.update()
def point(n):return o[n].matrix_world.translation.copy()
def distance(a,b):return (a-b).length
def matrix(n):return o[n].matrix_world.copy()
def drift(a,b):return max(abs(x-y) for row,row2 in zip(a,b) for x,y in zip(row,row2))
def same_file():
    check(file.name=='Whiteout.blend','Start from Whiteout.blend')
    check(dict(p.items())==dict(Shield_mm=4.,Antenna_mm=85.,Pod_deg=15.,Cuff_mm=7.),'Start from the default values')
    check(all(b.matrix_basis.is_identity for b in rig.pose.bones),'Clear the pose before checking')
def report():
    same_file()
    view.update()
    bpy.ops.file.report_missing_files()
    d=bpy.data
    items=dict(objects=len(o),materials=len(d.materials),bones=len(rig.data.bones),
        modifiers=sum(len(a.modifiers) for a in o),constraints=sum(len(b.constraints) for b in rig.pose.bones),
        drivers=sum(len(a.animation_data.drivers) for a in o if a.animation_data),
        mesh_parts=sum(a.type=='MESH' for a in o),frame_attachments=sum(a.parent==rig and a.parent_type=='BONE' for a in o),
        cameras=len([a for a in o if a.type=='CAMERA']),actions=len(d.actions),geometry_nodes=sum(m.type=='NODES' for a in o for m in a.modifiers),
        external_paths=sum(bool(f) for f in bpy.utils.blend_paths(absolute=True)),libraries=len(d.libraries),
        external_images=sum(i.source in {'FILE','MOVIE','SEQUENCE','TILED'} and not i.packed_file for i in d.images),
        external_fonts=sum(i.filepath not in ('','<builtin>','<builtin font>') and not i.packed_file for i in d.fonts),
        caches=len(d.cache_files),scripts=len(d.texts),lights=sum(a.type=='LIGHT' for a in o))
    print('WHITEOUT INVENTORY',json.dumps(items,sort_keys=True))
    for k,v in dict(objects=401,materials=14,bones=20,modifiers=518,constraints=3,drivers=6,frame_attachments=20,
                    cameras=4,actions=0,geometry_nodes=0,external_paths=0,libraries=0,external_images=0,external_fonts=0,caches=0,scripts=0).items():
        check(items[k]==v,'Inventory discrepancy: '+k)
    check(all(c.type=='LIMIT_ROTATION' and c.owner_space=='LOCAL' for b in rig.pose.bones for c in b.constraints),'Joint limits')
    check(s.render.engine=='CYCLES' and s.render.resolution_x==1920 and s.render.resolution_y==1280 and s.render.resolution_percentage==100,'Render settings')
    before=dict(p.items())
    fixed=['Frame | Pack','Frame | Head','Frame | Glove.L','Frame | Glove.R']+[a.name for a in o if a.name.startswith(('Cleat L','Cleat R'))]
    check(len(fixed)==18,'Reference list')
    mats={n:matrix(n) for n in fixed}
    rows=[]
    try:
        for a in (0,15,30,45,60,72,0):
            choose({'Pod_deg':a})
            ends=[point('Pod end '+str(g)) for g in (-1,1)]
            errors=[distance(v,Vector((g*(.281+.277*math.sin(math.radians(a))),.28,1.783+.277*math.cos(math.radians(a))))) for g,v in zip((-1,1),ends)]
            fixed_error=max(drift(mats[n],matrix(n)) for n in fixed)
            check(max(errors)<.00005 and fixed_error<.00001,'Beacon motion or other body parts changed')
            rows.append(dict(angle=a,positions_m=[[round(f,6) for f in v] for v in ends],worst_error_mm=round(max(errors)*1000,7),fixed_max_drift=round(fixed_error,8)))
    finally:choose(before)
    check(all(drift(m,matrix(n))<.00001 for n,m in mats.items()),'Could not restore initial pose')
    result=dict(version=bpy.app.version_string,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),inventory=items,
        beacon_tests=rows,unchanged_checks=len(fixed),restored=dict(p.items())==before)
    (folder/'audit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('WHITEOUT SWEEP PASS',len(rows),'cases,',len(fixed),'fixed transforms, max position error (mm)',max(r['worst_error_mm'] for r in rows))
def save_as(n):
    dest=folder/n
    check(not dest.exists(),'Use a clean copy for the edit tests')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
    check(dest.is_file(),'Cannot save copy')
def edit():
    same_file()
    choose(dict(Pod_deg=60,Antenna_mm=200,Shield_mm=74,Cuff_mm=25))
    s.camera=o['B | Rear']
    save_as('Deploy.blend')
    print('WHITEOUT EDIT SAVED')
def reopen():
    check(file.name=='Deploy.blend','Open the edited copy')
    view.update()
    check(dict(p.items())==dict(Pod_deg=60.,Antenna_mm=200.,Shield_mm=74.,Cuff_mm=25.),'Properties lost')
    check(s.camera.name=='B | Rear','Camera lost')
    for g in (-1,1):
        check(distance(point('Pod end '+str(g)),Vector((g*.520889,.28,1.9215)))<.00005,'Beacon did not move')
    check(abs(point('Snow shield').z-1.867)<.00005 and abs(point('Mast tip').z-2.164)<.00005,'Travel')
    print('WHITEOUT REOPEN PASS',p['Pod_deg'],p['Antenna_mm'],p['Shield_mm'],p['Cuff_mm'])
    render('Deploy')
def negative():
    same_file()
    arm=o['Pod -1']
    f=arm.animation_data.drivers[0]
    check(f.data_path=='rotation_euler' and f.array_index==1,'Unexpected driver')
    f.driver.expression='setting * 0.017453292519943295'
    view.update()
    save_as('WrongDirection.blend')
    print('WHITEOUT NEGATIVE COPY SAVED')
def render(label):
    dest=folder/'views'/(label+'.png')
    check(not dest.exists(),'Output already exists')
    dest.parent.mkdir(exist_ok=True)
    check(s.cycles.samples==48,'Use the original 48 samples')
    s.render.filepath='//views/'+label+'.png'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16'
    s.render.use_stamp=False
    s.render.use_stamp_filename=False
    if '--gpu' in sys.argv:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        for device in prefs.devices:device.use=(device.type=='OPTIX')
        if any(d.use for d in prefs.devices):s.cycles.device='GPU'
    bpy.ops.render.render(write_still=True)
    check(dest.exists(),'Render missing')
    print('WHITEOUT RENDER',label,s.render.resolution_x,s.render.resolution_y,s.cycles.samples)
def views():
    same_file()
    s.render.use_persistent_data=True
    for n in 'ABCD':
        if n=='D':
            choose(dict(Shield_mm=62,Pod_deg=58,Antenna_mm=168,Cuff_mm=21))
            for name,idx,deg in [('Head',2,23),('Forearm.L',0,-54),('Upper.L',0,-16),('Upper.R',1,10)]:
                rig.pose.bones[name].rotation_euler[idx]=math.radians(deg)
        s.camera=next(a for a in o if a.type=='CAMERA' and a.name.startswith(n+' | '))
        view.update()
        render(n)
modes={'inspect':report,'edit':edit,'reopen':reopen,'negative':negative,'views':views}
mode=sys.argv[sys.argv.index('--')+1]
modes[mode]()
