"""Blender 4.5 background. Orthographic massing checks for CITY-16.

Use the FBXs in Game rather than separate proxy volumes. Four cameras,
no perspective and no engine lettering. Output is independent of Unity.
"""
from pathlib import Path
from mathutils import Vector
import sys
import re
import bpy
import bmesh

assets = Path(__file__).resolve().parents[1]/'Game'/'Assets'
output = Path(sys.argv[sys.argv.index('--')+1])
output.mkdir(parents=True,exist_ok=True)
walls = {'Shell_'+m for m in ('Dark','Paint','Glaze','Jade','Tile')}


def service():
    # Import the straight runs of the Unity receiving hatch which are not
    # in the FBX. Skip the variable loops, letters, cabinet bars and crates.
    source=(assets/'IceRoom'/'IceDistrict.cs').read_text(encoding='utf-8')
    part=source.split('// The kitchen stays private.')[1].split('foreach(float x in')[0]
    bars=0
    for name,fields in re.findall(r'Box\("(\w+)",([-.0-9f,]+)\);',part):
        dims=fields.removesuffix(',').split(',')
        if len(dims)!=6:continue
        x,z,y,w,h,d=(float(v.removesuffix('f')) for v in dims)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        obj=bpy.context.object
        obj.scale=(w,d,h)
        obj.color=(.33,.376,.36,1) if name in ('Dark','Jade','Wood') else (.586,.538,.495,1)
        bars+=1
    assert bars>=7,bars


def limit(scene,x0):
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render:continue
        matrix=o.matrix_world.copy()
        if min((matrix@Vector(v)).x for v in o.bound_box)>=x0:continue
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(matrix)
        # Preserve the face edge of every bay which spans the cut.
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                               dist=.00001,plane_co=(x0,0,0),plane_no=(-1,0,0),clear_outer=True)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x<x0-.001],context='VERTS')
        bm.transform(matrix.inverted())
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def load(tea):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    files = ('IceRoom','TeaShell','JiangwanTea','StudioStreet','JiangwanHouse') if tea else ('JiangwanFerry',)
    for asset in files:
        path=assets/('IceRoom' if asset=='IceRoom' else 'Resources')/(asset+'.fbx')
        bpy.ops.object.select_all(action='DESELECT')
        result=bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False,use_custom_normals=False)
        assert 'FINISHED' in result,asset
        bpy.context.view_layer.update()
        for o in list(bpy.context.selected_objects):
            name=o.name.split('.')[0]
            zone=name.split('_')[0]
            if o.type!='MESH':continue
            skip='Collision' in name or name.endswith('_Glass')
            if asset=='IceRoom':
                skip |= name in walls or zone not in ('Shell','Kitchen','Register','TeaBar','Bakery','Display','Menu','Arch','Arcade','Shutter','Door','Doors','Window','Windows')
            if asset=='TeaShell':skip |= name not in walls
            if asset=='JiangwanTea':skip |= zone=='WestPassage'
            if asset=='StudioStreet':skip |= zone not in ('Fascia','Tenants')
            if asset=='JiangwanFerry':skip |= zone in ('PierTenancies','HighStreet','Fig','LowerMarket','LowerOffice','Incline','Shop')
            if skip:
                bpy.data.objects.remove(o,do_unlink=True)
                continue
            # The shop and its two narrow flanking bays are a contiguous
            # mesh with neighbours. Cut that copy at the party walls.
            if tea and asset in ('StudioStreet','IceRoom'):
                bm=bmesh.new()
                bm.from_mesh(o.data)
                world=o.matrix_world.copy()
                bm.transform(world)
                for point,normal in [((6.365,0,0),(1,0,0)),((-6.365,0,0),(-1,0,0))]:
                    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                        dist=.00001,plane_co=point,plane_no=normal,clear_outer=True)
                bm.transform(world.inverted())
                bm.to_mesh(o.data)
                bm.free()
            # Keep the wall faces flat even when the importer does not
            # reconstruct the split normals at their internal edges.
            o.data.polygons.foreach_set("use_smooth", [False]*len(o.data.polygons))
            o['model']=asset
            if name.endswith(('_Ink','_Dark','_Jade','_Rail')):
                o.color=(.177,.226,.224,1)
            elif name.endswith(('_Brass','_Wood','_Rose','_Counter')):
                o.color=(.424,.388,.325,1)
            else:
                o.color=(.767,.746,.686,1)
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new('Paper')
    scene.world.color=(.902,.889,.841)
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.film_transparent=False
    scene.render.resolution_percentage=100
    scene.render.resolution_y=1050
    scene.display.render_aa='16'
    scene.view_settings.view_transform='Standard'
    display=scene.display.shading
    display.light='STUDIO'
    display.color_type='OBJECT'
    display.background_type='WORLD'
    display.show_shadows=True
    display.show_specular_highlight=False
    display.show_cavity=True
    display.cavity_type='BOTH'
    display.curvature_ridge_factor=1.08
    display.curvature_valley_factor=1.26
    scene.display.shadow_shift=.087
    scene.display.shadow_focus=.598
    scene.display.light_direction=(.46,.616,-.703)
    camera=bpy.data.cameras.new('Elevation')
    camera.type='ORTHO'
    eye=bpy.data.objects.new('Elevation',camera)
    scene.collection.objects.link(eye)
    scene.camera=eye
    return scene


def draw(scene,name,look,along,width,near,far=155):
    eye=scene.camera
    # 14 m high on all plates. The sole change in scale on the page
    # comes from fitting a wider elevation into the document.
    eye.location=Vector(look)-Vector(along)*55
    eye.rotation_euler=Vector(along).to_track_quat('-Z','Y').to_euler()
    eye.data.ortho_scale=width
    eye.data.clip_start=near
    eye.data.clip_end=far
    scene.render.resolution_x=round(width*75)
    scene.render.filepath=str(output/('jiangwan-'+name+'.png'))
    saved=bpy.ops.render.render(write_still=True)
    assert 'FINISHED' in saved and Path(scene.render.filepath).stat().st_size>8000
    print('ELEVATION',name,scene.render.resolution_x,'x',scene.render.resolution_y)


if __name__=='__main__':
    court=load(True)
    for obj in court.objects:
        if obj.get('model')=='JiangwanTea' and not obj.name.startswith(('UpperTea','FamilyRoom')):
            obj.hide_render=True
    limit(court,-6.36)
    draw(court,'tea-front',(0,2,6),(0,1,0),17,48)
    court=load(True)
    service()
    bpy.context.view_layer.update()
    limit(court,-16.846)
    draw(court,'tea-rear',(-5.23,4,6),(0,-1,0),27,45)
    quay=load(False)
    draw(quay,'ferry-bow',(24.6,34,2.28),(0,1,0),20,44)
    draw(quay,'ferry-west',(24.6,37.98,2.28),(1,0,0),33,42)
