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
    # Fixed ceiling lights in IceRoomBuild.Create. Keep the original ambient
    # mask in red. Green is the weighted visibility loss to small area
    # emitters. It is independent of the clock, sun and moving fan.
    cast=[0.]*(size*size)
    pendants=[Vector((x,y,2.48)) for x in (-1.85,1.85) for y in (1.94,4.42)]
    service=[Vector((x,7.17,1.92)) for x in (-1.18,1.25)]
    def area(n,radius):
        result=[]
        for k in range(n):
            angle=k*2.39996323
            r=radius*sqrt((k+.5)/n)
            result.append(Vector((r*cos(angle),r*sin(angle),0)))
        return result
    cone=area(9,.155)
    shade=area(24,.175)
    bar=area(16,.088)
    def lamp_loss(p,lights,aperture,strength):
        # Area samples end short of the diffuser. Use cosine over squared
        # distance plus a soft cutoff, so adjacent tables blend continuously.
        lost=weight=0.
        for light in lights:
            delta=light-p
            d=delta.length
            if d>=4.6 or delta.z<=0:continue
            w=delta.z*(1-(d/4.6)**4)**2/(d*d*d)
            if w<.002:continue
            blocked=0
            for offset in aperture:
                ray=delta+offset
                if scene.ray_cast(p,ray,ray.length-.09)[3] is not None:
                    blocked+=1
            lost+=w*blocked/len(aperture)
            weight+=w
        return strength*lost/(weight+.032)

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
                index=(y0+j)*size+x0+i
                mask[index]=gain*hits/samples
                if disc:
                    cast[index]=lamp_loss(p,pendants,shade,.43)
                elif name=='floor':
                    cast[index]=lamp_loss(p,pendants,cone,.19)
                elif name in ('counter','pass'):
                    cast[index]=lamp_loss(p,service,bar,.19)

        # Keep a small guard band for bilinear filtering near island edges.
        for j in range(-3,h+3):
            for i in range(-3,w+3):
                if not (0<=j<h and 0<=i<w):
                    dst=(y0+j)*size+x0+i
                    src=(y0+max(0,min(j,h-1)))*size+x0+max(0,min(i,w-1))
                    mask[dst],cast[dst]=mask[src],cast[src]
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
    # Linear visibility data only. No radiance or grading is stored here.
    if not (.18<max(cast)<.44 and min(cast)==0):
        raise ValueError('Check shop light visibility and receiver positions')
    tex=bpy.data.images.new('Interior visibility',width=size,height=size,alpha=False)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set([x for ambient,lamp in zip(mask,cast) for x in (ambient,lamp,0,1)])
    tex.filepath_raw=str(dest/'IceOcclusion.png')
    tex.file_format='PNG'
    tex.save()
    print('ICE_BAKE_DONE',len(faces),max(mask),max(cast),flush=True)
