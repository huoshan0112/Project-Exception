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
grow,high_spray=old.fig_growth(rng)

def spray(start,azimuth,count,low=False,compact=False):
    # The two high rows can share the existing distant canopy. Below the eaves,
    # keep a curved shoulder on each side instead of the four-triangle diamond.
    close=(start.z<5.82 and start.y<.16) or (start.x>2.6 and start.y<-.42)
    tag="Fig_Leaf"
    vertices,faces=old.parts[tag]
    first,first_face=len(vertices),len(faces)
    high_spray(start,azimuth,count,low,compact and not close)
    if not close:return
    # Retain the generated shoot and its alternate leaf attachments. Refit
    # its lower, visible leaves with a drooping midrib and rounded shoulders.
    src=vertices[first:]
    paint=old.fig_tint[tag][first:]
    if len(src)!=8*count:raise ValueError("Unexpected fig branch topology")
    del vertices[first:],faces[first_face:],old.fig_tint[tag][first:],old.fig_uv[tag][first:]
    for j in range(count):
        base=j*8
        bud=Vector(src[base])
        side=(Vector(src[base+3])-Vector(src[base+1]))*.475
        tip=Vector(src[base+7])
        axis=(tip-bud)*.894
        length=axis.length
        normal=axis.cross(side).normalized()
        if normal.z<0:normal.negate()
        tint=paint[base+2]
        def point(t,k):
            width=sin(t**.923*pi)**.688
            bend=.115*sin(t*pi)-.124*t*t
            v=bud+axis*t+side*(k*width)+Vector((0,0,bend*length))
            v+=normal*(length*width*(-.059*abs(k)+.061*k*sin(4*t+j)))
            vertices.append(tuple(v))
            old.fig_uv[tag].append((.5+.5*k*width,t))
            old.fig_tint[tag].append(tuple(c*(.926+.221*t) for c in tint[:3])+(1,))
        p=len(vertices)
        point(0,0)
        for i,t in enumerate((.19,.455,.716,.89)):
            for k in (-1,0,1):point(t,k)
            q=p+1+3*i
            if i==0:faces.extend(((p,q,q+1),(p,q+1,q+2)))
            else:
                for a in (q,q+1):
                    faces.extend(((a-3,a,a+1),(a-3,a+1,a-2)))
        point(1,0)
        faces.extend(((q,q+3,q+1),(q+1,q+3,q+2)))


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
C=xyz(.32,-.146,2.87)
D=xyz(.831,-.42,4.51)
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
    reach=rng.uniform(2.64,4.32)
    base=C.lerp(D,rng.uniform(.03,.98))
    tip=ray*reach+up*rng.uniform(4.8,7.5)
    tip.y=min(tip.y,1.16)
    if tip.x< -2.58:tip.x+=.73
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
        for i in range(6):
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

# The low branches sweep back over the root flare. Use rounded, curved blades
# for these nearer sprays. The compact crown still uses the earlier folded leaves.
def pendant(start,ang):
    axis=turn(ang)
    end=start+axis*.437-up*.19
    branch([start,end],[.008,.003],4)
    for j in range(7):
        bud=start.lerp(end,.147*j+.04)
        heading=ang+(-1 if j%2 else 1)*rng.uniform(.48,1.49)
        forward=turn(heading)
        across=turn(heading+pi/2)+up*rng.uniform(-.45,.45)
        length=rng.uniform(.137,.218)
        width=rng.uniform(.198,.282)
        dip=rng.uniform(.21,1.27)
        value=rng.uniform(.75,1.33)
        tint=(.21,.306,.033) if j>=5 else (.049,.132,.021)
        v=old.parts["Fig_Leaf"][0]
        f=old.parts["Fig_Leaf"][1]
        first=len(v)
        for k in range(5):
            t=k/4
            c=bud+length*(forward*t+up*(.145*sin(t*pi)-dip*t*t))
            w=width*length*(.007+sin(pi*t**.81)**.73)
            for l in (-1,0,1):
                v.append(tuple(c+across*l*w-up*abs(l)*w*.37))
                old.fig_uv['Fig_Leaf'].append((.5+.5*l,t))
                old.fig_tint['Fig_Leaf'].append(tuple(a*value*(.71+.39*t) for a in tint)+(1,))
            if k:
                for l in range(2):
                    i=first+(k-1)*3+l
                    f.extend([(i,i+3,i+4),(i,i+4,i+1)])
for j in range(6):
    a=-2.34+j*.492
    shoulder=C.lerp(D,.14+j*.118)
    bend=shoulder+turn(a)*1.07+up*.64
    tip=bend+turn(a-.26)*rng.uniform(.74,1.37)+up*rng.uniform(-.2,.6)
    branch([shoulder,bend,tip],[.09,.057,.013],8)
    for i in range(4):
        bud=tip+turn(a+i*2.28)*rng.uniform(.386,.622)-up*rng.uniform(.073,.36)
        branch([tip,bud],[.019,.005],4)
        pendant(bud,a+i*2.28)
        pendant(bud,a+i*2.28+1.92)

# One weight-bearing bough crosses the first flight instead of a third tree.
# Cull it from the smaller, separately placed river tree when exporting below.
crown_mark={name:len(old.parts[name][1]) for name in ("Fig_Bark","Fig_Leaf")}
outward=xyz(8.251,-1.118,5.612)
p=xyz(3.01,-.694,4.664)
q=xyz(5.695,-1.099,5.096)
branch([C.lerp(D,.12),p,q,outward],[.254,.212,.139,.033],12)
spur=xyz(8.232,-3.157,5.991)
branch([q,xyz(6.783,-2.573,5.236),spur],[.132,.072,.018],9)
# Carry two boughs toward the break in the colonnade. Offset their shoots
# so the sun filters through small gaps over the paving, leaving the bench lit.
for i in range(18):
    stem=p.lerp(q,i/4) if i<4 else q.lerp(outward,(i-4)/7) if i<12 else q.lerp(spur,(i-11)/6)
    a=(-.263 if i<12 else -.672)+(-1 if i%2 else 1)*rng.uniform(.799,1.41)
    mid=stem+turn(a)*.832+up*rng.uniform(-.28,.51)
    tip=mid+turn(a+.41)*.716+up*rng.uniform(-.31,.53)
    branch([stem,mid,tip],[.061,.038,.009],6)
    for j in range(6):
        b=j*2.4+a
        r=tip+turn(b)*rng.uniform(.29,.77)+up*rng.uniform(-.48,.47)
        branch([tip,r],[.013,.006],4)
        if i<7:
            spray(r,b,8,low=True,compact=(j%2==0))
        else:
            high_spray(r,b,10,True,j%3==0)
        if j%3==1:pendant(r,b+.77)
# Thicken the load-bearing side. New buttresses enter the bed at the
# retaining wall and taper into the soil without entering the steps.
root_rng=random.Random(488)
for j,(x,y,z) in enumerate(((.23,-2.29,.046),(1.061,-2.317,.057),
                            (1.74,-1.88,.069),(1.637,-.885,.047),
                            (1.92,-.663,.022),(-.372,-1.722,.034))):
    toe=xyz(x,y,z)
    side=turn(-.8+j*.21)
    shoulder=C.lerp(B,.63+.06*(j%3))+side*.293
    heel=toe*.49+up*(.348+.063*(j%2))
    branch([shoulder,shoulder.lerp(heel,.46)-up*.276,heel,
            toe*.77+up*.205,toe, toe+xyz(.048,-.085,-.08)],
           [.174,.236,.167,.115,.047,.011],11)
    for sign in (-1,1):
        tip=toe*.866+xyz(.133*sign,.155,.079)
        branch([heel,heel.lerp(tip,.52)+xyz(.11*sign,.04,-.031),tip,tip-up*.145],
               [.078,.068,.029,.008],7)
# A second low spray over the lane, with pockets of sky between leaf fans.
for j in range(4):
    a=-1.349+j*.51
    start=C.lerp(D,.11+j*.127)
    knee=start+turn(a)*1.166+up*.43
    end=knee+turn(a-.187)*(1.05+.193*(j%2))-up*.215
    branch([start,knee,end],[.158,.09,.029],9)
    for k in range(5):
        v=turn(a+k*2.399)
        tip=end+v*root_rng.uniform(.25,.794)-up*root_rng.uniform(.09,.54)
        branch([end,tip],[.028,.007],5)
        pendant(tip,k*2.399)
        if k%2:pendant(tip,k*2.399+.93)
        if j in (1,2) and k in (0,2):
            for q in range(4):
                p=knee.lerp(end,q*.166)
                length=root_rng.uniform(.57,1.483)
                branch([p,p+v*.024-up*(.67*length),p+v*.056-up*length],
                       [.012,.006,.003],4)

# An arching limb, thick under compression at the fork and split over
# the landing. Smaller roots travel along its underside before hanging.
rng_arch=random.Random(824)
spine=[B+xyz(.176,-.12,-.311),C+xyz(.045,-.229,-.372),
       xyz(.714,-.905,3.623),xyz(1.793,-1.466,4.264),
       xyz(3.076,-1.812,4.749),xyz(4.272,-2.211,5.571)]
branch(spine,[.337,.461,.393,.288,.182,.024],18)
for j in range(14):
    t=j/14
    a=-2.373+t*2.794
    toe=xyz(.316+1.276*t,-1.114-.531*sin(t*3.14),.014)
    foot=xyz(.014+.701*cos(a),-.118+.623*sin(a),.446)
    path=[toe,toe*.766+up*.187,foot,
          B+turn(a)*.554,C+turn(a+.228)*.534-up*.511,
          spine[2]+xyz(.323*cos(a),.36*sin(a),-.244),
          spine[3]+xyz(.196*cos(a),.248*sin(a),-.122),
          spine[4]+xyz(.081*cos(a),.152*sin(a),-.086)]
    branch(path,[.024,.083,.137,.109,.124,.072,.042,.023],9)
for j in range(6):
    u=j/6
    p=spine[3].lerp(spine[4],u)+xyz(0,-.158,-.041)
    branch([p,p+xyz(.07,.015,-.213),p+xyz(.036,.06,-rng_arch.uniform(.47,1.027))],
           [.022,.019,.005],5)
for j in range(10):
    a=-1.82+.384*j
    start=spine[4].lerp(spine[5],j*.097)
    joint=start+.76*turn(a)+xyz(0,-.087,.368)
    tip=joint+1.062*turn(a-.157)+up*rng_arch.uniform(-.49,.48)
    branch([start,joint,tip],[.074,.053,.008],7)
    for k in range(4):
        close=tip.lerp(joint,k*.224)+turn(a+2.41*k)*.48
        branch([tip.lerp(joint,k*.224),close],[.024,.005],4)
        pendant(close,a+2.41*k)
        pendant(close,a+2.41*k+.865)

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
            rgb=(144,128,106);layer=8
        elif key=="Fig_Leaf":
            rgb=tuple(min(255,int(238*(c**.52))) for c in old.fig_tint[key][vi][:3]);layer=-4
        else:
            rgb=(255,255,255);layer=9 if v.z<1 else 10
        verts.append((*v,*n,u,w,layer,1,*rgb))
    for t in mesh.loop_triangles:
        tr.append(tuple(t.loops))
    if key in crown_mark:
        # Each polygon is triangulated independently; the old tree stays a prefix.
        cutoff=crown_mark[key]
        arrays[key+"Short"]=np.asarray([tuple(t.loops) for t in mesh.loop_triangles if t.polygon_index<cutoff],"i")
    a=np.asarray(verts,'f')
    if key in crown_mark:
        # Blender loops split every corner. Weld only completely identical
        # position, normal, UV, colour and layer records. Keep the short tree
        # as a prefix so its instances do not import the overhanging bough.
        unique,first,inverse=np.unique(a,axis=0,return_index=True,return_inverse=True)
        order=np.argsort(first)
        remap=np.argsort(order)[inverse.ravel()].astype('i')
        a=unique[order]
        tr=remap[np.asarray(tr,'i')]
        arrays[key+"Short"]=remap[arrays[key+"Short"]]
    print("Workshop",key,len(tr),a[:,:3].min(0),a[:,:3].max(0))
    arrays[key]=a;arrays[key+'Indices']=np.asarray(tr,'i')
# Import only the named P2 props. Preserve UV seams. Bake scale into positions
# and use inverse transpose on normals before measuring tabletop footprints.
library=root/"02_AssetLibrary/PolyHaven"
def props(source,slot,selection,botanical=False):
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
                if t.material_index>0 and not botanical:continue
                if botanical:
                    matname=mesh.materials[t.material_index].name
                    leaf="_leaves" in matname
                faces.append((len(verts),len(verts)+1,len(verts)+2))
                for li in t.loops:
                    v=mat@mesh.vertices[mesh.loops[li].vertex_index].co
                    n=(rot@mesh.corner_normals[li].vector).normalized()
                    uv=mesh.uv_layers.active.data[li].uv
                    if botanical:
                        # Keep both islands clear of the opposite mip edge.
                        uv=(.5*float(leaf)+.0039+.4922*uv.x,uv.y)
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
sys.path.insert(0,str(Path(__file__).resolve().parent))
props("potted_plant_01",18,[("Cane","",4410)],True)
props("potted_plant_02",19,[("Bush","",4040)],True)
# A single quadrant per fixture. Preserve source UV orientation; the 6 px
# borders are edge-extended before mip generation. Compact identical loops.
for i,(key,source,budget) in enumerate((
        ('Fuse','power_box_01',1820),('Stool','chinese_stool',2360),
        ('Tools','metal_toolbox',2670),('Fan','ceiling_fan',1890))):
    props(source,20,[(key,"",budget)])
    a=arrays[key]
    if a[:,6:8].min()<-.02 or a[:,6:8].max()>1.02:
        raise ValueError((key,'UV exceeds atlas',a[:,6:8].min(0),a[:,6:8].max(0)))
    a[:,6:8]=(np.clip(a[:,6:8],0,1)*500+6+np.array([i%2,i//2])*512)/1024
    arrays[key],inverse=np.unique(a,axis=0,return_inverse=True)
    arrays[key+'Indices']=inverse.ravel()[arrays[key+'Indices']].astype('i')
for i in 'abcd':
    props("fern_02",21,[("Fern"+i,"fern_02_"+i,1910)])
import bank_sash
bank_sash.make(arrays)
np.savez(out/"workshop.npz",**arrays)
sky=bpy.data.images.load(str(root/"00_Reference/kloofendal_38d_partly_cloudy_puresky.hdr"))
pixels=np.empty(len(sky.pixels),np.float32)
sky.pixels.foreach_get(pixels)
rgb=pixels.reshape(1024,2048,4)[512:,:,:3]
print("Sky levels",np.percentile(rgb,[10,50,93,99]))
np.save(out/"sky.npy",rgb[::2,::2].copy())
bpy.ops.wm.save_as_mainfile(filepath=str(root/"07_Blender/Landing_Banyan.blend"))
