"""Reopen on a writable copy, test sensor travel and articulation, never save the scene."""
from pathlib import Path
import bpy,math,json,hashlib
from math import radians as angle,sin,cos
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
file=Path(bpy.data.filepath)
C=bpy.context
s=C.scene
o=s.objects
rig=o['PW17'];bones=rig.pose.bones
pilot=o['PATROL']
default=dict(pilot.items())
external=[f for f in bpy.utils.blend_paths(absolute=True) if f]
assert len(default)==4 and len(bones)==20 and not external and not bpy.data.libraries
drivers=[f for ob in o if ob.animation_data for f in ob.animation_data.drivers]
assert len(drivers)==6
assert len([ob for ob in o if ob.parent==rig and ob.parent_type=='BONE'])==20
assert len([c for b in bones for c in b.constraints])==3
def state(params,angles):
    for k,v in (default|params).items():pilot[k]=float(v)
    pilot.update_tag()
    for bone in bones:bone.rotation_euler=(0.,0.,0.)
    for n,i,v in angles:bones[n].rotation_euler[i]=angle(v)
    C.view_layer.update()
    assert all(f.is_valid and f.driver.is_valid for f in drivers)
def point(name):return o[name].matrix_world.translation
def local(ref,name):return o['Frame | '+ref].matrix_world.inverted()@point(name)
def close(a,b,tol=.00005):assert abs(a-b)<tol,(a,b)
def checkpoint(a,b):assert (a-Vector(b)).length<.00005,(a,b)
def delta(a,b):return max(abs(x-y) for row,row2 in zip(a,b) for x,y in zip(row,row2))
def pack(v):return [round(float(x),6) for x in v]
def ground():
    for lr in ['L','R']:
        feet=[ob for ob in o if ob.name.startswith('Cleat '+lr)]
        assert len(feet)==7
        for ob in feet:
            close(min((ob.matrix_world@Vector(c)).z for c in ob.bound_box),0)
            assert delta(ob.matrix_world,base[ob.name])<.00001
def assess(angles):
    p=pilot
    for g,lr in [(-1,'R'),(1,'L')]:
        tip=local('Pack','Pod end '+str(g))
        a=angle(p['Pod_deg'])
        checkpoint(tip,(g*(.281+.277*sin(a)),.081,.243+.277*cos(a)))
        close(o['Wrist ring '+lr].location.z,-.27-.001*p['Cuff_mm'])
    close(local('Pack','Mast tip').z,.424+.001*p['Antenna_mm'])
    close(local('Head','Snow shield').z,.001*p['Shield_mm'])
    rots={(n,i):a for n,i,a in angles}
    upper=angle(rots.get(('Upper.L',0),0))
    flex=angle(min(12,max(-89,rots.get(('Forearm.L',0),0))))
    pivot=Vector((.383,0,1.648))
    elbow=pivot+Matrix.Rotation(upper,3,'X')@Vector((.094,-.018,-.353))
    wrist=elbow+Matrix.Rotation(upper+flex,3,'X')@Vector((.019,-.176,-.289))
    checkpoint(point('Frame | Forearm.L'),elbow)
    checkpoint(point('Frame | Glove.L'),wrist)
    ground()
    return dict(settings=dict(p.items()),pose=angles,actual_left_flex_deg=round(math.degrees(flex),4),
        left_elbow=pack(elbow),left_glove=pack(point('Frame | Glove.L')),mast_z=round(point('Mast tip').z,6),
        hood_z=round(point('Snow shield').z,6),port=pack(point('Pod end -1')),starboard=pack(point('Pod end 1')))
def frame(letter):
    camera=next(c for c in o if c.type=='CAMERA' and c.name.startswith(letter+' |'))
    corners=[]
    for ob in o:
        if ob.type in ('MESH','FONT','CURVE') and ob.name!='Sweep':
            for v in ob.bound_box:
                pt=world_to_camera_view(s,camera,ob.matrix_world@Vector(v))
                assert pt.z>0
                corners.append(pt)
    box=[min(q.x for q in corners),min(q.y for q in corners),max(q.x for q in corners),max(q.y for q in corners)]
    assert min(box)>.004 and max(box)<.996,(letter,box)
    return pack(box)
assert all(max(abs(a) for a in b.rotation_euler)<.00001 for b in bones)
state({},[])
base={ob.name:ob.matrix_world.copy() for ob in o}
runs={};frames={}
try:
    for key,params,rot in [
      ('rest',{},[]),
      ('deploy',dict(Pod_deg=60,Antenna_mm=200,Shield_mm=74,Cuff_mm=25),[]),
      ('poseD',dict(Shield_mm=62,Pod_deg=58,Antenna_mm=168,Cuff_mm=21),[('Head',2,23),('Forearm.L',0,-54),('Upper.L',0,-16),('Upper.R',1,10)]),
      ('stow',dict(Shield_mm=0,Pod_deg=0,Antenna_mm=0,Cuff_mm=0),[('Forearm.L',0,30)]),
      ('extension',dict(Shield_mm=103,Pod_deg=72,Antenna_mm=214,Cuff_mm=28),[('Forearm.L',0,-110)])]:
        state(params,rot)
        runs[key]=assess(rot)
        if key=='rest':
            for letter in 'AB':frames[letter]=frame(letter)
        if key=='poseD':frames['D']=frame('D')
        print(key,runs[key])
finally:state({},[])
assert all(delta(ob.matrix_world,base[ob.name])<.00001 for ob in o)
result=dict(blender=bpy.app.version_string,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
    objects=len(o),materials=len(bpy.data.materials),modifiers=sum(len(ob.modifiers) for ob in o),
    bones=len(bones),driver_count=len(drivers),bounds=frames,external_paths=external,restored=True,states=runs)
file.with_name('verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('Whiteout verified', {k:v for k,v in result.items() if k!='states'})
