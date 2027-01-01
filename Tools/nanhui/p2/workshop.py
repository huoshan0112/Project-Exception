"""Blender source for the street tree and reconditioned P0 props."""
from mathutils import Vector
import bpy,sys,random
from pathlib import Path
from math import sin,cos,pi
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import jiangwan_ferry as old

root=Path(sys.argv[sys.argv.index("--")+1])
out=root/"12_JiangwanP2/Data"
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(112)
grow,spray=old.fig_growth(rng)

def branch(points,radii,sides):
    # Catmull-Rom on mature wood. Keep the small terminal stems cheap.
    if len(points)<3 or radii[0]<.042:
        grow(points,radii,sides)
        return
    p=[points[0],*points,points[-1]]
    path=[];width=[]
    steps=4 if radii[0]>.105 else 2
    for i in range(len(points)-1):
        a,b,c,d=p[i:i+4]
        for j in range(steps):
            u=j/steps
            q=.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u*u*u)
            path.append(q)
            width.append((1-u)*radii[i]+u*radii[i+1])
    grow(path+[points[-1]],width+[radii[-1]],sides)

V=Vector
xyz=lambda x,y,z:V((x,y,z))
up=xyz(0,0,1)
def turn(a):return xyz(cos(a),sin(a),0)

# Tangled buttress roots below a fork that carries most weight onto the high side.
A=xyz(0,0,-.18)
B=xyz(.08,.16,1.24)
C=xyz(.48,-.17,2.72)
D=xyz(.19,-.21,4.29)
branch([A,B,C,D,xyz(.5,.1,5.3),xyz(1,.3,6.45)],[.78,.5,.53,.38,.24,.12],18)
for k in range(19):
    a=k*2.398
    v=turn(a)
    toe=v*rng.uniform(.87,1.36)
    toe.x=max(-.86,toe.x);toe.y=min(.95,toe.y)
    offset=turn(a+.6)*.25
    branch([toe-up*.03,toe*.8+up*.14,.58*v+up*.52,B+.47*v,C+.47*v,D+.27*v+offset],
           [.026,.12,.18,.1+.059*sin(a),.061,.024],8)
    if k%3==1:
        q=C+.7*v
        branch([toe*.64,.58*v+.96*up,q+offset,D+.49*v],[.16,.093,.045,.016],6)
for j in range(16):
    a=j*2.4
    ray=turn(a)
    reach=rng.uniform(2.85,4.8)
    base=C.lerp(D,rng.uniform(.03,.98))
    tip=ray*reach+up*rng.uniform(4.8,7.5)
    tip.y=min(tip.y,1.16)
    if tip.x>1.5:tip.z+=.54
    elbow=base.lerp(tip,.47)+turn(a+1.15)*.51-up*.39
    branch([base,base.lerp(elbow,.36)+up*.18,elbow,tip],[.19,.131,.09,.032],9)
    for k in range(8):
        b=a+2.4*k
        p=elbow.lerp(tip,.13+.119*k)
        q=p+turn(b)*rng.uniform(.72,1.6)+up*rng.uniform(.3,1.34)
        mid=p.lerp(q,.53)+up*.17
        branch([p,mid,q],[.054,.033,.006],6)
        if k==4 and j%3:
            for l in range(5):
                t=p.lerp(mid,.2+.116*l)
                drop=rng.uniform(.62,1.65)
                branch([t,t+xyz(.02,.04,-.47*drop),t+xyz(.04,.01,-drop)],[.011,.008,.003],4)
        for i in range(7):
            d=b+i*2.4
            r=q+turn(d)*rng.uniform(.16,.55)+up*rng.uniform(-.3,.29)
            branch([q,r],[.013,.006],4)
            spray(r,d,7,low=q.z<5,compact=(q.z>6.46 or i%2==0))

# Descending aerial roots braided against buttresses, merging into a shared root flare.
for j in range(28):
    a=2*pi*j/28
    tangent=turn(a+pi*.5)
    v=turn(a)
    bottom=v*rng.uniform(.75,1.02)
    top=D+v*rng.uniform(.35,.54)
    trail=[bottom, bottom*.83+up*.34, B+v*.52-.12*tangent,
           C+v*.46+tangent*rng.uniform(-.18,.12),top]
    branch(trail,[.085,.072,.059,.047,.032],7)
for j in range(8):
    a=-.86+j*.175
    centre=C.lerp(D,j/8)
    joint=centre+turn(a)*1.02+up*.47
    bud=joint+turn(a+.34)*rng.uniform(.83,1.83)+up*rng.uniform(-.02,.61)
    branch([centre,joint,bud],[.115,.062,.014],8)
    for k in range(4):
        end=bud+turn(1.9*k)*.51+up*rng.uniform(-.34,.41)
        branch([bud,end],[.021,.007],5)
        spray(end,a+.5*k,8,low=True,compact=False)

pieces={}
for tag in ["Fig_Bark","Fig_Leaf"]:
    v,polys=old.parts[tag]
    me=bpy.data.meshes.new(tag)
    me.from_pydata(v,[],polys)
    me.update()
    obj=bpy.data.objects.new(tag,me)
    bpy.context.collection.objects.link(obj)
    leaves=tag=="Fig_Leaf"
    uv=me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth=True
    for i,l in enumerate(me.loops):
        uv.data[i].uv=old.fig_uv[tag][l.vertex_index if leaves else i]
    if leaves:
        tints=me.color_attributes.new(name="Leaf",type="FLOAT_COLOR",domain="POINT")
        for i,c in enumerate(old.fig_tint[tag]):
            tints.data[i].color=c
    pieces[tag]=obj
bpy.ops.import_scene.fbx(filepath=str(root/"08_GameReady/CounterLite.fbx"))
for o in bpy.context.selected_objects:
    if o.type=='MESH':pieces["Prop"]=o
if "Prop" not in pieces:raise ValueError("Generate the P0 service bay first")
arrays={}
for key,obj in pieces.items():
    mesh=obj.data
    mesh.calc_loop_triangles()
    verts=[];tr=[]
    mat=obj.matrix_world
    rot=mat.to_3x3().normalized()
    for loop in mesh.loops:
        vi=loop.vertex_index
        v=mat @ mesh.vertices[vi].co
        n=rot @ mesh.corner_normals[loop.index].vector
        u,w=mesh.uv_layers.active.data[loop.index].uv
        if key=="Fig_Bark":
            u,w=u*1.4,w*.39
            rgb=(154,133,109);layer=8
        elif key=="Fig_Leaf":
            rgb=tuple(min(255,int(238*(c**.52))) for c in old.fig_tint[key][vi][:3]);layer=-4
        else:
            rgb=(255,255,255);layer=9 if v.z<1 else 10
        verts.append((*v,*n,u,w,layer,1,*rgb))
    for t in mesh.loop_triangles:
        tr.append(tuple(t.loops))
    a=np.asarray(verts,'f')
    print("Workshop",key,len(tr),a[:,:3].min(0),a[:,:3].max(0))
    arrays[key]=a;arrays[key+'Indices']=np.asarray(tr,'i')
# Import only the named P2 props. Preserve UV seams. Bake scale into positions
# and use inverse transpose on normals before measuring tabletop footprints.
library=root/"02_AssetLibrary/PolyHaven"
def props(source,slot,selection):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(library/source/(source+".gltf")))
    imported=sorted([o for o in bpy.context.selected_objects if o.type=='MESH'],key=lambda o:o.name)
    for key,match,budget in selection:
        verts=[];faces=[]
        objects=[o for o in imported if match in o.name]
        if not objects:raise ValueError((key,[o.name for o in imported]))
        total=sum(len(o.data.loop_triangles) for o in objects)
        for o in objects:
            if total>budget and len(o.data.loop_triangles)>220:
                mod=o.modifiers.new("Counter distance","DECIMATE")
                mod.ratio=min(.99,budget/total)
            obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mesh=obj.data
            mesh.calc_loop_triangles()
            mat=obj.matrix_world
            rot=mat.to_3x3().inverted_safe().transposed()
            # Omit display glass on the clock and kettle. Its solid parts share their atlas.
            for t in mesh.loop_triangles:
                if t.material_index>0:continue
                faces.append((len(verts),len(verts)+1,len(verts)+2))
                for li in t.loops:
                    v=mat@mesh.vertices[mesh.loops[li].vertex_index].co
                    n=(rot@mesh.corner_normals[li].vector).normalized()
                    uv=mesh.uv_layers.active.data[li].uv
                    verts.append((*v,*n,*uv,slot,1,255,255,255))
            o.modifiers.clear()
        a=np.asarray(verts,'f')
        lo=a[:,:3].min(0);hi=a[:,:3].max(0)
        a[:,:2]-=(lo[:2]+hi[:2])*.5
        a[:,2]-=lo[2]
        print("Detail",key,len(faces),np.round(hi-lo,3))
        arrays[key]=a;arrays[key+"Indices"]=np.asarray(faces,'i')

props("tea_set_01",11,[("Cup","cup_small_01",761),("Dish","saucer_circular_03",435),
                      ("Pot","teapot_01",2670),("Plate","plate_large_square_01",567)])
props("hamburger_buns",12,[("RollA","buns_01",540),("RollB","buns_02",540)])
props("vintage_electric_kettle",13,[("Kettle","",3960)])
props("alarm_clock_01",14,[("Alarm","",3104)])
props("potted_plant_04",15,[("Aloe","",2010)])
np.savez(out/"workshop.npz",**arrays)
sky=bpy.data.images.load(str(root/"00_Reference/kloofendal_38d_partly_cloudy_puresky.hdr"))
pixels=np.empty(len(sky.pixels),np.float32)
sky.pixels.foreach_get(pixels)
rgb=pixels.reshape(1024,2048,4)[512:,:,:3]
print("Sky levels",np.percentile(rgb,[10,50,93,99]))
np.save(out/"sky.npy",rgb[::2,::2].copy())
bpy.ops.wm.save_as_mainfile(filepath=str(root/"07_Blender/Landing_Banyan.blend"))
