"""Bake the photo studio's static wall and floor finishes in Blender 4.5.
Only replace actual interior faces. Preserve back faces, jambs and collision.
"""
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
import jiangwan_ferry as g

# chart X,Y,W,H / depth axis, facing, plane / origin and extent in metres
charts=[
    (8,8,280,1008,2,1,0,6.31,-2.29,4.51,15.37),
    (304,8,252,1008,0,1,6.48,0,-2.238,8,15.318),
    (572,8,252,1008,0,-1,10.65,0,-2.238,8,15.318),
    (840,8,176,184,1,-1,2.356,6.31,0,4.51,3.78),
    (840,208,176,184,1,1,2.516,6.31,0,4.51,3.78),
    (840,408,176,184,1,-1,9.896,6.31,2.336,4.51,3.844),
    (840,608,176,184,1,-1,12.9,6.31,0,4.51,4.48)
]


def separate():
    uvs=[]
    hits=[0]*len(charts)
    for key in ('PhotoShop_Terrazzo','PhotoShop_Plaster','PhotoShed_Plaster'):
        verts,faces=g.parts[key]
        keep=[]
        for face in faces:
            pts=[Vector(verts[i]) for i in face]
            n=(pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized()
            for k,(x,y,w,h,axis,d,plane,a,b,du,dv) in enumerate(charts):
                if d*n[axis]<.999 or abs(pts[0][axis]-plane)>.0001:
                    continue
                hits[k]+=1
                g.put('Lab_Paint',list(map(tuple,pts)),[tuple(range(4))])
                for p in pts:
                    u=(p[2 if axis==0 else 0]-a)/du
                    v=(p[2 if axis==1 else 1]-b)/dv
                    assert -.001<=u<=1.001 and -.001<=v<=1.001,(key,k,p,u,v)
                    uvs.append(((x+w*u)/1024,(y+h*v)/1024))
                break
            else:
                keep.append(face)
        g.parts[key]=(verts,keep)
    assert hits==[1,5,5,2,2,1,1],hits

    def shade(mesh):
        uv=mesh.uv_layers.active.data
        assert len(uv)==len(uvs)
        for k,p in enumerate(uvs):
            uv[k].uv=p
    return shade


def sample(tree,chart):
    _,_,w,h,axis,d,plane,a,b,du,dv=chart
    # Cosine-weighted near field. The wall behind each frame and the
    # floor under each tripod foot are sampled at their real locations.
    normal=Vector((0,0,0))
    normal[axis]=d
    u=normal.orthogonal().normalized()
    v=normal.cross(u)
    rays=[]
    for j in range(20):
        t=(j+.5)/20
        phi=j*2.39996323
        rays.append(u*(math.cos(phi)*math.sqrt(t))+v*(math.sin(phi)*math.sqrt(t))+normal*math.sqrt(1-t))
    result=np.ones((h,w),dtype=np.float32)
    p=normal*.003
    p[axis]+=plane
    cast=tree.ray_cast
    for i in range(h):
        p[2 if axis==1 else 1]=b+(i+.5)*dv/h
        for j in range(w):
            p[2 if axis==0 else 0]=a+(j+.5)*du/w
            near=0
            for ray in rays:
                dist=cast(p,ray,.83)[3]
                if dist is not None:
                    near+=1-dist/.83
            result[i,j]=max(.13,1-.061*near)
    # Short tent filter keeps the individual rays off the plaster.
    t=np.pad(result,1,mode='edge')
    return (result*4+t[:-2,1:-1]+t[2:,1:-1]+t[1:-1,:-2]+t[1:-1,2:])*.125


def surface(k,chart,rng):
    _,_,w,h,axis,_,_,a,b,du,dv=chart
    v,u=np.mgrid[0:h,0:w]
    u=a+(u+.5)*du/w
    v=b+(v+.5)*dv/h
    def grain(sx,sy):
        gx=np.arange(w)/sx
        gy=np.arange(h)/sy
        g=rng.uniform(-1,1,(int(gy[-1])+2,int(gx[-1])+2))
        i,j=gx.astype(int),gy.astype(int)
        f=g[:,i]*(1-(gx-i))+g[:,i+1]*(gx-i)
        return f[j]*(1-(gy-j))[:,None]+f[j+1]*(gy-j)[:,None]
    def tint(c):
        return np.broadcast_to(np.array(c,dtype=float),(h,w,3)).copy()
    def mix(c,d,m):
        return c+(np.array(d)-c)*np.clip(m,0,1)[:,:,None]
    if k==0:
        # Cement tiles laid from the centre of the doorway, with a
        # perimeter course. A replaced tile omits its indigo inlay.
        x,y=(u-7.53)/.287,(v-.026)/.287
        i,j=np.floor(x),np.floor(y)
        f=np.abs(x-i-.5)
        t=np.abs(y-j-.5)
        course=(i==-4)|(i==9)|(j==-7)|(j==7)
        tile=tint([191,169,130])
        tile=mix(tile,[87,112,106],course|((f+t<.272)&((i+j)%2==0)))
        tile=mix(tile,[195,164,114],course&(np.abs(f+t-.352)<.082))
        tile=mix(tile,[144,85,55],(f+t>.775)&~course)
        tile=mix(tile,[158,154,135],(i==-1)&(j==-2))
        tile*=1+.06*np.sin(i*53+j*79)[:,:,None]
        tile=mix(tile,[74,70,60],(np.maximum(f,t)-.422)*10)
        # Pitch pine, plank seams staggered across the camera floor.
        plank=np.floor((u-6.48)/.171)
        board=tint([143,100,66])
        ripple=grain(1.45,46)+.54*grain(2.34,135)
        board*=1+(.114*ripple+.107*np.sin(plank*71))[:,:,None]
        side=(u-6.48)%.171
        joint=(v-2.52+plank*.939)%2.471
        board=mix(board,[47,37,32],np.maximum((.022-side)*32,(.027-joint)*23))
        color=mix(tile,board,v>=2.45)
        color=mix(color,tint([143,142,135])*(1+.157*grain(1,1)[:,:,None]),v>=10)
        color=mix(color,[81,62,42],(abs(v-2.445)<.051)|(abs(v-9.99)<.055))
        color*=1+(.031*grain(12,19)+.051*grain(1,1))[:,:,None]
    else:
        z=u if axis==0 else v
        flake=grain(2,3)+grain(17,27)
        color=tint([210,193,158])
        color=mix(color,[90,119,108],z<1.239+.007*flake)
        color=mix(color,[49,65,58],z<.144)
        color=mix(color,[134,110,76],abs(z-1.202)<.022)
        color*=1+(.047*grain(11,30)+.038*grain(1,1)+.056*grain(87,46))[:,:,None]
        color*=1-.29*np.exp(-z*3.2)[:,:,None]
    return color


def bake(folder):
    import bpy
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/'JiangwanPrintroom.png'
    verts,faces=[],[]
    for key,(vs,fs) in g.parts.items():
        if key==g.SOLID or key.endswith('_Glass') or key.startswith(('TeaCorner_','PhotoFront_')):
            continue
        start=len(verts)
        verts.extend(vs)
        faces.extend(tuple(i+start for i in f) for f in fs)
    tree=BVHTree.FromPolygons(verts,faces)
    shade=separate()
    data=np.ones((1024,1024,4),dtype=np.float32)
    rng=np.random.default_rng(8407)
    for k,chart in enumerate(charts):
        x,y,w,h=chart[:4]
        rgb=surface(k,chart,rng)
        ao=sample(tree,chart)
        assert np.min(ao)<.8 and np.max(ao)>.81
        print('Print room chart',k,round(float(ao.min()),3),round(float(ao.max()),3),flush=True)
        colors=np.clip(rgb/255,0,1)**2.2*ao[:,:,None]
        data[y-8:y+h+8,x-8:x+w+8,:3]=np.pad(colors,((8,8),(8,8),(0,0)),mode='edge')
    image=bpy.data.images.new('Print room',width=1024,height=1024,alpha=False,float_buffer=True)
    image.pixels.foreach_set(data.ravel())
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.dither_intensity=0
    image.save_render(filepath=str(path.resolve()),scene=scene)
    return shade
