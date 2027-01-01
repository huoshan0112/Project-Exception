"""Blender 4.5. Meter-scale ferry service bay with deterministic near and far variants."""
from pathlib import Path
from mathutils import Vector
import bpy, math, sys, json, random
args=sys.argv[sys.argv.index("--")+1:]
root=Path(args[0]).resolve()
lib=root/"02_AssetLibrary/PolyHaven"
preview=root/"09_Preview"
out=root/"08_GameReady"
for folder in (preview,out,root/"07_Blender"):
    folder.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system="METRIC"
random.seed(423)
pieces=[]
props=[]
far=[]
ground=[]
def mat(name,tint,tex=None,rough=.45,metal=0,scale=1.8):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*tint,1)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=nodes.get("Principled BSDF")
    for k,val in (("Base Color",(*tint,1)),("Metallic",metal),("Roughness",rough)):
        bs.inputs[k].default_value=val
    if tex:
        for kind,socket in (("Diffuse","Base Color"),("nor_gl","Normal"),("Rough","Roughness")):
            t=nodes.new("ShaderNodeTexImage")
            t.image=bpy.data.images.load(str(lib/tex/(tex+"_"+kind+".jpg")),check_existing=True)
            if kind!="Diffuse":
                t.image.colorspace_settings.name="Non-Color"
            result=t.outputs[0]
            if kind=="Diffuse":
                mix=nodes.new("ShaderNodeMixRGB")
                mix.blend_type="MIX" if name in ("Ivory","Lip") else "MULTIPLY"
                mix.inputs[0].default_value={"Ivory":.91,"Lip":.72}.get(name,1)
                mix.inputs[2].default_value=(*tint,1)
                link(result,mix.inputs[1])
                result=mix.outputs[0]
            if kind=="nor_gl":
                normal=nodes.new("ShaderNodeNormalMap")
                normal.inputs["Strength"].default_value={"Ivory":.085,"Lip":.21}.get(name,.43)
                link(result,normal.inputs["Color"])
                result=normal.outputs[0]
            link(result,bs.inputs[socket])
        m["scan"]=tex
    m["period"]=scale
    return m

lime=mat("Ivory",(.98,.91,.78),"rough_plaster_03")
base=mat("Stone",(.69,.71,.72),"concrete_pavement_02",scale=2.35)
trim=mat("Lip",(.94,.91,.85),"painted_concrete_02")
lane=mat("Lane",(.9,.9,.9),"cobblestone_pavement",scale=3)
frame=mat("Enamel",(.19,.42,.54),"green_metal_rust",metal=.28,scale=3)
wood=mat("Timber",(.86,.56,.31),"wood_table_worn",scale=2.4)
brick=mat("Return",(.83,.79,.76),"red_brick_03",scale=2.6)
copper=mat("Bronze",(.72,.265,.066),rough=.28,metal=.65)
glass=mat("Glass",(.71,.89,.96),rough=.05)
glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value=.97
back=mat("Shade",(.035,.088,.1),rough=.33)
paper=mat("Paper",(.64,.54,.38))
blue=mat("Route",(.045,.14,.24))
white=mat("Ticket",(.9,.82,.65))
mats=list(bpy.data.materials)
def box(name,pos,dims,material,bevel=.006,group=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    o=bpy.context.object
    o.name=name
    o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    me=o.data
    me.materials.append(material)
    uv=me.uv_layers.active
    for p in me.polygons:
        axis=max(range(3),key=lambda k:abs(p.normal[k]))
        for i in p.loop_indices:
            x,y,z=me.vertices[me.loops[i].vertex_index].co+Vector(pos)
            uv.data[i].uv=Vector(((y,z),(x,z),(x,y))[axis])/material["period"]
    if bevel:
        m=o.modifiers.new("Edge","BEVEL")
        m.width=min(bevel,min(dims)*.34)
        m.segments=2
        m.harden_normals=True
        o.modifiers.new("Faces","WEIGHTED_NORMAL")
    (pieces if group is None else group).append(o)
    return o

B=box
for x in (-1.79,1.79):
    B("Pier",(x,0,2.08),(.94,.52,2.82),lime,.018)
    for j in range(8):
        B("Flute",(x+(j-3.5)*.064,-.274,2.13),(.041,.043,2.62),trim,.012)
B("Head",(0,0,3.15),(2.64,.52,.68),lime,.015)
B("Apron",(0,0,.83),(2.64,.52,.32),lime)
B("Soffit",(0,-.36,3.54),(4.67,1.72,.175),trim,.028)
B("Fascia",(0,-1.225,3.51),(4.66,.03,.052),copper)
B("Drip",(0,-1.151,3.44),(4.58,.022,.024),frame)
for i in range(2):
    for j in range(6):
        B("Plinth",((j-2.5)*.76,-.026,.178+i*.325),(.754,.57,.319),base,.007)
B("Cap",(0,-.03,.679),(4.58,.61,.065),trim)
B("Counter",(0,-.12,.99),(2.84,.82,.095),base,.016)
B("Veneer",(0,-.544,.995),(2.74,.04,.068),wood,.01)
for x in (-1.29,-.685,.685,1.29):
    B("Jamb",(x,-.075,1.915),(.064,.126,1.8),frame)
    B("Bead",(x,-.147,1.915),(.023,.023,1.8),frame,.004)
for z in (1.064,2.27,2.787):
    B("Rail",(0,-.075,z),(2.58,.108,.057),frame)
for x,w in ((-.988,.537),(.988,.537),(0,1.305)):
    B("Light",(x,-.071,2.528),(w,.009,.454),glass,.001)
    if x:
        B("Side",(x,-.071,1.666),(w,.009,1.14),glass,.001)
        B("Grip",(x*.73,-.17,1.45),(.022,.029,.185),copper)
for i in range(3):
    B("Shutter",(0,-.084,2.18-i*.058),(1.295,.047,.047),wood)
B("Rear",(0,2.27,1.715),(4.6,.22,3.5),brick)
B("Ceiling",(0,1.12,3.25),(4.5,1.84,.12),wood)
for x in (-2.21,2.21):
    B("Reveal",(x,1.2,1.73),(.12,1.91,3.48),brick)
B("Desk",(0,.655,.95),(3.64,1.02,.095),wood)
for i in range(3):
    B("Shelf",(-.4,1.984,1.22+i*.41),(2.97,.34,.04),wood)
    for j in range(7):
        h=random.uniform(.13,.29)
        B("File",(-1.13+j*.175+.22*i,1.94,1.24+h/2+i*.41),(.12,.186,h),[blue,paper,paper,blue][(i+j)%4],.002)
        B("Label",(-1.13+j*.175+.22*i,1.845,1.24+h*.52+i*.41),(.077,.005,.042),white,0)
        B("Tab",(-1.13+j*.175+.22*i,1.841,1.25+h*.52+i*.41),(.043,.004,.006),blue,0)
for i in range(3):
    B("Envelope",(.29+.045*i,-.263-i*.035,1.045+.006*i),(.235,.144,.005),[blue,white,paper][i],0).rotation_euler.z=i*.14
B("Tray",(-.38,-.27,1.069),(.339,.23,.044),wood)
for x in (-.43,-.32):
    B("Tickets",(x,-.27,1.115),(.094,.165,.052),white,.002)
B("Panel",(0,-.272,.881),(.68,.013,.118),blue,.004)
for x in (-.135,0,.135):
    B("Stripe",(x,-.284,.882),(.091,.011,.009),white,.002)
for i in range(4):
    B("Step",((i-1.5)*1.18,-.71,-.044),(1.171,1.45,.11),base,.009,ground)
B("Street",(0,-3.415,-.14),(10,3.95,.18),lane,.01,ground)
def prop(key,pos,angle):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.gltf(filepath=str(lib/key/(key+".gltf")))
    items=[ob for ob in bpy.context.selected_objects]
    for ob in items:
        if ob.type=="MESH":
            props.append(ob)
        if ob.parent is None:
            ob.rotation_euler.z+=angle
            ob.location+=Vector(pos)
prop("wooden_crate_01",(-1.64,-.749,.02),.18)
prop("caged_hanging_light",(.0,.64,3.19),0)
B("FarWall",(0,0,1.73),(4.53,.52,3.46),lime,0,far)
B("FarRecess",(0,-.273,1.88),(2.64,.042,1.81),back,0,far)
B("FarBase",(0,0,.34),(4.56,.64,.68),base,0,far)
B("FarSunshade",(0,-.36,3.54),(4.67,1.72,.175),lime,0,far)
B("FarCounter",(0,-.12,.99),(2.84,.82,.095),base,0,far)
for x in (-1.3,-.685,.685,1.3):
    B("FarJamb",(x,-.31,1.9),(.055,.07,1.78),frame,0,far)
B("FarRail",(0,-.31,2.27),(2.6,.063,.063),frame,0,far)

def assemble(name,objects,low):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    if low:
        for ob in objects:
            ob.modifiers.clear()
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    ob=bpy.context.object
    ob.name=name
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.ops.export_scene.fbx(filepath=str(out/(name+".fbx")),use_selection=True,
        object_types={"MESH"},add_leaf_bones=False,bake_anim=False,path_mode="STRIP",
        axis_forward="-Z",axis_up="Y",use_triangles=True)
    me=ob.data
    if not me.uv_layers or min(ob.dimensions)<=0:
        raise ValueError(name)
    return ob,dict(triangles=len(me.loop_triangles), slots=[m.name for m in me.materials],
                   metres=[round(x,3) for x in ob.dimensions])
distant,d1=assemble("Service_LOD1",far,True)
distant.hide_render=True
distant.hide_set(True)
bay,d0=assemble("Service_LOD0",pieces,False)
path,dg=assemble("Pavement",ground,False)
details,dp=assemble("CounterProps",props,False)
if d1["triangles"]>=d0["triangles"] or d0["triangles"]>30000:
    raise ValueError((d0,d1))
simple=details.copy()
simple.data=details.data.copy()
scene.collection.objects.link(simple)
simplify=simple.modifiers.new("Reduce","DECIMATE")
simplify.ratio=.19
mid,dm=assemble("CounterLite",[simple],False)
mid.hide_render=True
mid.hide_set(True)
if dm["triangles"]>6500:
    raise ValueError(dm)
manifest=dict(near=d0,far=d1,detail=dp,lite=dm,ground=dg,scans={m.name:m.get("scan") for m in mats if m.get("scan")})
(out/"Service.json").write_text(json.dumps(manifest,indent=2),encoding="utf8")
print("BAY",manifest)

world=scene.world=bpy.data.worlds.new("River sky")
world.use_nodes=True
bg=world.node_tree.nodes["Background"]
bg.inputs[0].default_value=(.54,.74,1,1)
bg.inputs[1].default_value=.68
def lamp(kind,pos,target,color,power,spread):
    bpy.ops.object.light_add(type=kind,location=pos)
    o=bpy.context.object
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
    o.data.energy=power
    o.data.color=color
    if kind=="SUN":
        o.data.angle=spread
    else:
        o.data.shape="RECTANGLE"
        o.data.size=spread
        o.data.size_y=.28
lamp("SUN",(-6,-5,5.55),(0,0,0),(1,.816,.61),5.4,.023)
lamp("AREA",(0,.85,2.397),(0,1.12,.84),(1,.72,.49),52,1.0)
bpy.ops.object.camera_add(location=(2.58,-6.62,1.75))
cam=scene.camera=bpy.context.object
cam.rotation_euler=(Vector((-.1,0,1.71))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.lens=41
scene.render.engine="CYCLES"
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=1152
scene.render.resolution_y=768
scene.render.resolution_percentage=100
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.view_settings.exposure=.48
scene.render.filepath=str(preview/"Service.png")
bpy.ops.wm.save_as_mainfile(filepath=str(root/"07_Blender/Service.blend"))
if "--render" in args:
    bpy.ops.render.render(write_still=True)
