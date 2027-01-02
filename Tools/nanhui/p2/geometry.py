"""Metre-based mesh batches. +Y faces the river, +Z is up. No Unity dependencies."""
from collections import defaultdict
import daylight
from math import sqrt,cos,sin,pi,hypot,atan2
from pathlib import Path
import struct,random
import numpy as np

groups=defaultdict(lambda:[[],[],[],[]])
sector="Street"
clay=False
# sRGB, scan slot, detail strength, physical repeat in metres
def finish(rgb,slot=-1,gain=1,pitch=1):
    return (rgb,slot,gain,pitch)
plaster=finish("e4dbc6",0,.19,2.9)
limestone=finish("dfd7bf",2,.35,2.8)
stone=finish("b4ad9e",2,.65,2.5)
dark=finish("666763",5,.43,2.8)
brick=finish("dfaa90",1,.9,2.35)
wood=finish("b87544",3,.62,1.9)
teak=finish("82452b",3,.6,1.55)
steel=finish("254645",4,.19,2.2)
ink="233639"
brass=finish("c08846",-2)
zinc=finish("a9b2ae",-2)
cream="e7e2d2"
jade=finish("176055",-3)
orange=finish("c76829",-2)
shine=finish("ffda93",-5,2.6)
glass=finish("7aa1aa",-6)
sea=finish("38878b",-7)
bark=finish("79614e",8,.84,1.15)
paving=finish("a9a396",2,.66,2.8)
asphalt=finish("6b7072",6,.65,3.2)
flood=finish("727371",7,.68,2.4)
def zone(label):
    global sector
    sector=label

def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,k):return (a[0]*k,a[1]*k,a[2]*k)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(v):
    d=sqrt(sum(x*x for x in v))
    if d<1e-9:raise ValueError(v)
    return mul(v,1/d)
def batch(kind):
    return groups[("Collision" if kind==3 else sector,kind)]
def leaf_batch(y,x):
    # Preserve culling between the cafe, landing and river, but only store
    # each blade once. The player uses one shared two-sided leaf material.
    area="Cafe" if y<-.1 else ("Quay" if y>13.5 else "Landing")
    # The old river group used to span almost 80 metres when the bank
    # opened. Cull the entire west lane independently of the hero tree.
    if x < -18:area="West"
    return groups[("Leaves-"+area,0)]

def face(m,pts,solid=False,uv=None,normals=None):
    if m is None and not solid:return
    if isinstance(m,str):m=finish(m)
    for k in ([3] if m is None else ([0,3] if solid else [0])):
        if k==0:
            c,slot,gain,period=m
            if slot==-6:k=1
            if slot==-7:k=2
        p,n,attrs,idx=leaf_batch(pts[0][1],pts[0][0]) if k==0 and slot==-4 else batch(k)
        start=len(p)
        p.extend(pts)
        for j in range(1,len(pts)-1):idx.extend((start,start+j,start+j+1))
        if k==3:continue
        normal=norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))
        if k==0 and slot not in (-4,-5) and normals is None and not clay:
            daylight.register((sector,k),start,pts,normal)
        n.extend(normals or [normal]*len(pts))
        if uv is None:
            ax=max(range(3),key=lambda i:abs(normal[i]))
            uv=[((y if ax==0 else x)/period,(y if ax==2 else z)/period) for x,y,z in pts]
        tint=bytes.fromhex(c)
        if len(tint)!=3:raise ValueError(c)
        attrs.extend((u,v,slot,gain,*tint) for u,v in uv)

def prism(mat,poly,lo,hi,solid=False):
    h=hi if isinstance(hi,(tuple,list)) else [hi]*len(poly)
    bot=[(x,y,lo) for x,y in poly]
    top=[(x,y,z) for (x,y),z in zip(poly,h)]
    face(mat,top,solid)
    face(mat,bot[::-1],solid)
    for i in range(len(poly)):
        face(mat,[bot[i-1],bot[i],top[i],top[i-1]],solid)

def box(m,x,X,y,Y,z,Z,solid=False):
    if not (x<X and y<Y and z<Z):raise ValueError((m,x,X,y,Y,z,Z))
    prism(m,[(x,y),(X,y),(X,Y),(x,Y)],z,Z,solid)
def clip(x,X,y,Y,z,Z):box(None,x,X,y,Y,z,Z,True)
def beam(m,a,b,w,lo,hi,solid=False):
    dx,dy=b[0]-a[0],b[1]-a[1]
    v=.5*w/hypot(dx,dy)
    u,t=-dy*v,dx*v
    prism(m,[(a[0]-u,a[1]-t),(b[0]-u,b[1]-t),(b[0]+u,b[1]+t),(a[0]+u,a[1]+t)],lo,hi,solid)

def tube(m,a,b,r,sides=8,r2=None,caps=True):
    axis=norm(sub(b,a))
    h=norm(cross(axis,(0,0,1) if abs(axis[2])<.9 else (0,1,0)))
    t=cross(axis,h)
    ns=[add(mul(h,cos(i*2*pi/sides)),mul(t,sin(i*2*pi/sides))) for i in range(sides)]
    u=[add(a,mul(n,r)) for n in ns]
    v=[add(b,mul(n,r if r2 is None else r2)) for n in ns]
    if caps:
        face(m,u[::-1]);face(m,v)
    for i in range(sides):
        face(m,[u[i-1],u[i],v[i],v[i-1]],normals=[ns[i-1],ns[i],ns[i],ns[i-1]])
def pad(m,x,X,y,Y,z,Z,r=.035,solid=False):
    prism(m,[(x+r,y),(X-r,y),(X,y+r),(X,Y-r),(X-r,Y),(x+r,Y),(x,Y-r),(x,y+r)],z,Z,solid)
def edge(m,x,X,y,Y,z,Z,r=.014):
    # A continuous sloping bevel on the top of stone, free of coplanar caps.
    base=[(x,y),(X,y),(X,Y),(x,Y)]
    p=[(a,b,z) for a,b in base]
    q=[(a,b,Z-r) for a,b in base]
    t=[(x+r,y+r,Z),(X-r,y+r,Z),(X-r,Y-r,Z),(x+r,Y-r,Z)]
    for i in range(4):
        face(m,[p[i-1],p[i],q[i],q[i-1]])
        face(m,[q[i-1],q[i],t[i],t[i-1]])
    face(m,t);face(m,p[::-1])

def bake(samples):
    if not samples:return {}
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    scene=EmbreeScene()
    refs=[]
    for key,(p,n,attr,idx) in groups.items():
        if key[1]==0 and not key[0].startswith("Far"):
            refs.append(TriangleMesh(scene,np.array(p,"f"),np.array(idx,"i").reshape(-1,3)))
    out={}
    for key,(p,n,attr,idx) in groups.items():
        if key[1] in (2,3) or key[0].startswith("Far"):continue
        # Incoming hemispherical sky and short-range contact on static vertices.
        a=np.array(p,"f");normal=np.array(n,"f")
        start=a+.025*normal
        value=np.zeros(len(a),"f")
        weight=np.zeros(len(a),"f")
        for i in range(samples):
            z=(i+.5)*2/samples-1
            w=sqrt(1-z*z); phi=i*2.39996
            d=np.array([cos(phi)*w,sin(phi)*w,z],"f")
            cosine=(normal*d).sum(axis=1)
            mask=cosine>.001
            if not mask.any():continue
            origin=start[mask]
            rays=np.broadcast_to(d,origin.shape).copy()
            length=scene.run(origin,rays,query="DISTANCE")
            light=.24+.32*(1-np.exp(-length*2.55))+.44*(1-np.exp(-length*.17))
            value[mask]+=cosine[mask]*light
            weight[mask]+=cosine[mask]
        out[key]=np.uint8(np.clip(value/np.maximum(.01,weight),.26,1)*255)
    return out

def draw_chunks(key,points,indices):
    # Independent low-cost frustum rejection for groups which used to span
    # several streets. Never split a triangle, duplicate a face, or move a
    # vertex. Transparent sorting and player collision batches stay intact.
    name,kind=key
    cuts={
        "Leaves-West":(0,[-35,-26]),"Leaves-Landing":(0,[-8.1]),
        "Leaves-Quay":(0,[-4,10.5]),"Leaves-Cafe":(1,[-20]),
        "QuayWest":(1,[12.93]),"Breakfast":(1,[-11.9]),
        "Return":(0,[-3.6,6]),"BankWest":(0,[-33.8,-25.5]),
        "Uphill":(1,[8.3]),"HillCourt":(0,[-27.5]),
        "Fern-Hill":(0,[-29]),"BankExit":(0,[-23.8])}
    if kind!=0 or name not in cuts or len(indices)<9000:
        return [("",indices)]
    axis,limits=cuts[name]
    centers=points[:,axis][indices].mean(axis=1)
    regions=np.searchsorted(limits,centers)
    return [("-"+str(j),indices[regions==j]) for j in np.unique(regions)]


def save(folder,samples):
    occ=bake(samples)
    count=0
    with (folder/"landing.bin").open("wb") as f:
        f.write(struct.pack("<ii",1805,0))
        written=0;before=after=0
        for key,(p,n,attrs,idx) in groups.items():
            name,kind=key
            faces=np.asarray(idx,"<i").reshape(-1,3)[:,::-1]
            if kind==3:
                a=np.array(p,"<f")
            else:
                a=np.empty((len(p),11),dtype="<f")
                at=np.asarray(attrs,"f")
                a[:,:3]=p;a[:,3:6]=n;a[:,6:10]=at[:,:4]
                col=a.view("uint8").reshape(len(a),44)
                col[:,40:43]=at[:,4:7]
                col[:,43]=occ.get(key,230)
                if clay and kind==0:
                    col[:,40:43]=[196,195,185];a[:,8]=-1
            before+=len(a)
            for suffix,tri in draw_chunks(key,a,faces):
                title=(name+suffix).encode("ascii")
                if kind==3:
                    blob=a.tobytes()
                    indices=tri
                    verts=len(a)
                else:
                    # Weld exact matches only, including paint, occlusion and
                    # lighting UV. Byte comparisons also handle packed NaNs.
                    used,local=np.unique(tri.ravel(),return_inverse=True)
                    records=np.empty((len(used),48),np.uint8)
                    records[:,:44]=a.view('u1').reshape(-1,44)[used]
                    records[:,44:]=daylight.light_uv[key].view('u1').reshape(-1,4)[used]
                    _,first,remap=np.unique(records.view('V48').ravel(),return_index=True,return_inverse=True)
                    order=np.argsort(first)
                    r=records[first[order]]
                    indices=np.argsort(order)[remap.ravel()[local.ravel()]].astype('<i')
                    if not np.array_equal(r[indices],records[local.ravel()]):
                        raise ValueError('Packed vertex mismatch '+name)
                    blob=r[:,:44].tobytes()+r[:,44:].tobytes()
                    verts=len(r)
                f.write(struct.pack("<i",len(title))+title)
                f.write(struct.pack("<3i",kind,verts,tri.size))
                f.write(blob)
                f.write(indices.tobytes())
                count+=len(tri);written+=1;after+=verts
        if count!=sum(len(t)//3 for p,n,attr,t in groups.values()):
            raise ValueError('Dropped geometry in split')
        f.seek(4);f.write(struct.pack("<i",written))
    print("Landing",written,"batches",count,"triangles",samples,"sky samples",before,"to",after,"vertices")
