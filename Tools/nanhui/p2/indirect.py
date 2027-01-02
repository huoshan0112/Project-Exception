"""Offline raycast environment probes. Calculate from opaque static geometry once per edit."""
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from geometry import groups
import daylight

def bake_views(folder,samples):
    sky=np.load(folder/"sky.npy")
    gamma=np.clip(sky*2.05,0,5)
    def rgba(col):
        return np.ascontiguousarray(np.concatenate([col,np.ones_like(col[...,:1])],axis=-1),dtype='<f2')
    data=np.zeros((1024,1024,4),'<f2')
    data[768:]=rgba(gamma)
    world=EmbreeScene()
    position=[];faces=[];tones=[];solid=[]
    base=0
    for (name,k),(p,n,t,idx) in groups.items():
        if k or name.startswith("Far"):continue
        pp=np.array(p,"f"); ff=np.array(idx,"i").reshape(-1,3)
        normals=np.array(n,'f')[ff[:,0]]
        light=np.maximum(0,(normals*daylight.SUN).sum(axis=1))
        paint=(np.array(t,'f')[ff[:,0],4:7]/255)**2.2
        paint*= (.425+light*1.07)[:,None]
        tones.append(paint)
        if not name.startswith(("Leaves-","Fern-")):solid.append(ff+base)
        position.append(pp);faces.append(ff+base);base+=len(p)
    points=np.vstack(position)
    triangles=TriangleMesh(world,points,np.vstack(faces))
    shade=EmbreeScene()
    buildings=TriangleMesh(shade,points,np.vstack(solid))
    colors=np.vstack(tones)
    daylight.bake(folder,world,colors,groups,samples,shade)
    v,u=np.mgrid[0:256,0:512]
    angle=(u+.5)*np.pi/256
    h=((v+.5)/256-.5)*np.pi
    rays=np.dstack([np.sin(angle)*np.cos(h),np.cos(angle)*np.cos(h),np.sin(h)]).reshape(-1,3).astype('f')
    dome=gamma[np.maximum(0,2*v-256),2*u]
    for i,point in enumerate([(-.3,3.43,3.22),(-5.83,-9.4,4.82),(13.2,19.72,2.52)]):
        hits=world.run(np.broadcast_to(np.float32(point),rays.shape).copy(),rays)
        col=dome.copy().reshape(-1,3)
        mask=hits>=0
        col[mask]=colors[hits[mask]]
        # The original probes only sampled the middle half. Store a
        # second, independent street view across the wrapping seam.
        row=data[i*256:i*256+256]
        row[:]=np.tile(rgba(col.reshape(256,512,3)),(1,2,1))
        if i<2:
            location=((-30.17,5.15,4.14),(-32.31,19.46,2.93))[i]
            local=world.run(np.broadcast_to(np.float32(location),rays.shape).copy(),rays)
            image=dome.copy().reshape(-1,3)
            image[local>=0]=colors[local[local>=0]]
            view=rgba(image.reshape(256,512,3))
            # Keep padding at both cut lines to avoid colour leaks from
            # adjacent mips at the rear-facing longitude.
            row[:,:248]=view[:,:248]
            row[:,776:]=view[:,264:]
    # 9–11 cm contact samples are independent of the density of the floor mesh.
    # Only trace exposed portions. The four slices never share a world height.
    if samples:
        v,u=np.mgrid[0:512,0:512]
        px=(u+.5)*48/512-22
        py=(v+.5)*54/512-26
        for i,(height,x,X,y,Y) in enumerate([(0,-18.5,24.4,-.2,26),(1.68,-3,8,2.9,11.2),
                                              (3.36,-18.5,23.5,-25.3,11.2),(6.72,-10.2,23.5,-4.1,11.6)]):
            mask=(px>x)&(px<X)&(py>y)&(py<Y)
            pos=np.column_stack((px[mask],py[mask],np.full(mask.sum(),height+.032))).astype('f')
            total=np.zeros(len(pos),'f')
            for j in range(samples):
                c=np.sqrt((j+.5)/samples); a=j*2.39996; r=np.sqrt(1-c*c)
                direction=np.float32([np.cos(a)*r,np.sin(a)*r,c])
                dist=world.run(pos,np.broadcast_to(direction,pos.shape).copy(),query="DISTANCE")
                total+=1-.47*np.exp(-dist*2.6)-.41*np.exp(-dist*.18)
            value=np.ones_like(px)
            value[mask]=total/samples
            for axis in [0,1]:
                value=.6*value+.2*(np.roll(value,1,axis)+np.roll(value,-1,axis))
            row=(i//2)*512;col=(i%2)*512
            data[row:row+512,col:col+512,3]=value
    (folder/"ambient.bin").write_bytes(data.tobytes())
