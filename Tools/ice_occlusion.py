"""Blender-only hemisphere visibility bake for the stationary ice room."""
from math import pi,sin,cos,sqrt
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bmesh,bpy


def bake(parts,dest):
    # Sample the un-bevelled meshes. Glass, contact cards and moving objects
    # must never become permanent occluders on the receiving surfaces.
    points,faces=[],[]
    for (group,key),source in parts.items():
        if key in ('Contact','Glass','Lamp') or group=='Fan':
            continue
        source.verts.index_update()
        start=len(points)
        points.extend(v.co.copy() for v in source.verts)
        for face in source.faces:
            p=face.verts[0].co
            if abs(p.x)<5 and -2.5<p.y<11 and p.z<4.8:
                faces.append(tuple(start+v.index for v in face.verts))
    scene=BVHTree.FromPolygons(points,faces)
    size=512
    mask=[0.]*(size*size)
    mesh=parts[('Floor','Contact')]
    uv=mesh.loops.layers.uv.verify()
    samples=48

    def receiver(name,origin,edge_u,edge_v,x0,y0,w,h,reach,gain,disc=False):
        print('ICE_BAKE',name,w,h,flush=True)
        o,u,v=map(Vector,(origin,edge_u,edge_v))
        normal=u.cross(v).normalized()
        a=u.normalized()
        b=v.normalized()
        # Four interleaved cosine-weighted hemispheres avoid repeating the
        # same silhouette across an entire wall. Units and falloff in metres.
        directions=[]
        for phase in range(4):
            rays=[]
            for i in range(samples):
                t=(i+.5)/samples
                phi=i*2.39996323+phase*.7931
                rays.append((a*cos(phi)+b*sin(phi))*sqrt(t)+normal*sqrt(1-t))
            directions.append(rays)
        for j in range(h):
            for i in range(w):
                p=o+u*(i/(w-1))+v*(j/(h-1))+normal*.001
                hits=0
                for d in directions[(i%2)+2*(j%2)]:
                    dist=scene.ray_cast(p,d,reach)[3]
                    if dist is not None:
                        hits+=(1-dist/reach)**2
                mask[(y0+j)*size+x0+i]=gain*hits/samples

        # Keep a small guard band for bilinear filtering near island edges.
        for j in range(-3,h+3):
            for i in range(-3,w+3):
                if not (0<=j<h and 0<=i<w):
                    mask[(y0+j)*size+x0+i]=mask[(y0+max(0,min(j,h-1)))*size+x0+max(0,min(i,w-1))]
        corners=[(0,0),(1,0),(1,1),(0,1)]
        if disc:
            corners=[(.5+.5*cos(i*pi/40),.5+.5*sin(i*pi/40)) for i in range(80)]
        f=mesh.faces.new([mesh.verts.new(o+u*x+v*y) for x,y in corners])
        for loop,(x,y) in zip(f.loops,corners):
            # The radial contact cards use [0,1]. Offset the atlas UVs by 2.
            loop[uv].uv=(2+(x0+.5+(w-1)*x)/size,(y0+.5+(h-1)*y)/size)

    receiver('floor',(-3.77,.03,.0037),(7.54,0,0),(0,9.42,0),5,5,247,310,2.35,.81)
    for i in range(4):
        x,y=(-1.85 if i%2==0 else 1.85),(1.94 if i<2 else 4.42)
        receiver('table'+str(i),(x-.534,y-.534,.797),(1.068,0,0),(0,1.068,0),
                 264+(i%2)*125,5+(i//2)*125,118,118,.47,.68,True)
    receiver('counter',(-1.948,5.947,1.0976),(4.816,0,0),(0,.866,0),264,260,242,45,.82,.71)
    receiver('pass',(-2.02,7.556,1.021),(4.2,0,0),(0,.528,0),264,316,242,31,.67,.73)
    for i,s in enumerate((-1,1)):
        receiver('wall'+str(i),(s*3.765,4+s*3.94,.045),(0,-s*7.88,0),(0,0,3.83),
                 5+257*i,370,245,121,1.7,.68)
    # A linear, non-colour data texture. No direct lighting, colour grading,
    # furniture under animation, or time-of-day tint enters this map.
    tex=bpy.data.images.new('Interior visibility',width=size,height=size,alpha=False)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set([x for occlusion in mask for x in (occlusion,occlusion,occlusion,1)])
    tex.filepath_raw=str(dest/'IceOcclusion.png')
    tex.file_format='PNG'
    tex.save()
    print('ICE_BAKE_DONE',len(faces),max(mask),flush=True)
