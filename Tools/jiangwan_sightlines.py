"""Two site studies, using the shipped FBX elevation and ferry meshes.
Blender 4.5 --background --factory-startup --python-exit-code 2
--python Tools/jiangwan_sightlines.py -- <output directory>.
Coordinates are Blender east, north, height. No runtime asset is saved.
"""
from math import radians, tan, pi
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0,str(Path(__file__).resolve().parent))
from jiangwan_elevations import load,assets,output

# ICE_CAMERA terrace and square. Preserve the vertical field of view.
views=[('04',(22.646,18.938,1.642),8,-6),
       ('05',(27.277,17.150,-1.718),-18.56,-13.4)]
candidate=Matrix.Translation((12.94,30.10,0)) @ Matrix.Rotation(pi/2,4,'Z')
ink=(.182,.256,.269,1)
stone=(.72,.684,.601,1)
accent=(.602,.205,.087,1)


def open_block(obj,zone):
    # In the test layout only, remove the conflicting run of west shops.
    # Retain the retaining walls, route, tree, overhead ledges and parapet.
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    world=obj.matrix_world.copy()
    bm.transform(world)
    remove=[]
    for face in bm.faces:
        points=[v.co for v in face.verts]
        if zone=='HighStreet':
            cut=max(v.x for v in points)<=15.351 and min(v.y for v in points)>=11.429
        else:
            cut=max(v.x for v in points)<18 and min(v.y for v in points)<40
        if cut:
            remove.append(face)
    bmesh.ops.delete(bm,geom=remove,context='FACES')
    bm.transform(world.inverted())
    bm.to_mesh(obj.data)
    bm.free()


def study(move):
    scene=load(True)
    transform=candidate if move else Matrix.Identity(4)
    for o in list(scene.objects):
        if o.type!='MESH':
            continue
        # The display fascia is the measuring plane. Exclude the adjacent
        # shops' shared street fittings and the pavement to the station.
        if o.name.split('_')[0]=='Tenants' or o.name=='Shell_Stone':
            bpy.data.objects.remove(o,do_unlink=True)
            continue
        o.matrix_world=transform @ o.matrix_world
        o.color=accent if o.name.startswith('Fascia_') else (.71,.43,.262,1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=str(assets/'Resources'/'JiangwanFerry.fbx'),
                             use_anim=False,use_custom_normals=False)
    for o in list(bpy.context.selected_objects):
        if o.type!='MESH':
            continue
        key=o.name.split('.')[0]
        zone=key.split('_')[0]
        if 'Collision' in key or key.endswith('_Glass'):
            bpy.data.objects.remove(o,do_unlink=True)
            continue
        if move and zone in ('HighStreet','PierTenancies'):
            open_block(o,zone)
        o.color=ink if key.endswith(('_Jade','_Dark','_Wood','_Brass','_Ink')) else stone
        if zone=='Fig':
            o.color=(.244,.334,.224,1) if key.endswith('Leaf') else (.303,.245,.188,1)
        if key=='Clock_Porcelain':o.color=(.963,.731,.367,1)
    bpy.context.view_layer.update()
    # Keep the full geometry for occlusion. Ray endpoints stop immediately
    # in front of the sign and clock rather than intersecting their trim.
    graph=bpy.context.evaluated_depsgraph_get()
    verts,faces=[],[]
    for obj in scene.objects:
        if obj.type!='MESH':continue
        ev=obj.evaluated_get(graph)
        m=ev.data
        first=len(verts)
        verts.extend(tuple(ev.matrix_world @ v.co) for v in m.vertices)
        faces.extend(tuple(first+j for j in f.vertices) for f in m.polygons)
    tree=BVHTree.FromPolygons(verts,faces)
    scene.render.resolution_x=1280
    scene.render.resolution_y=720
    eye=scene.camera
    eye.data.type='PERSP'
    eye.data.sensor_fit='VERTICAL'
    eye.data.lens=eye.data.sensor_height/(2*tan(radians(59)/2))
    eye.data.clip_start=.05
    eye.data.clip_end=180
    site='b' if move else 'a'
    for name,pos,yaw,pitch in views:
        eye.location=Vector(pos)
        eye.rotation_euler=(radians(90-pitch),0,radians(-yaw))
        bpy.context.view_layer.update()

        def check(points):
            frame,visible=0,0
            for p in points:
                q=world_to_camera_view(scene,eye,p)
                if q.z<.05 or min(q.x,q.y)<0 or max(q.x,q.y)>1:continue
                frame+=1
                ray=p-eye.location
                if tree.ray_cast(eye.location,ray.normalized(),ray.length-.006)[0] is None:
                    visible+=1
            return visible,frame,len(points)
        fascia=check([transform @ Vector((i*.24,-2.288,4.16+j*.05))
                      for i in range(-15,16) for j in range(-7,8)])
        clock=check([Vector((24.6+.052*i,28.482,5.32+.052*j))
                     for i in range(-18,19) for j in range(-18,19) if i*i+j*j<=324])
        water=check([Vector((x,y,-4.955)) for x in range(20,63) for y in range(60,141,2)])
        print('SITE',site,name,'visible/in frame/total',fascia,clock,water,flush=True)
        if not move:assert fascia[1]==0
        assert clock[0]>900
        scene.render.filepath=str(output/f'jiangwan-site-{site}{name}.png')
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    study(False)
    study(True)
