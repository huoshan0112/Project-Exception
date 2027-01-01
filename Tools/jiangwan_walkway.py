"""Bake diffuse colour and local occlusion, never the direction of sunlight.
In metres, front of the original Shell_Stone sidewalk extends to Y = -8 m.
Blender 4.5, from the same bmeshes that produce the street FBX.
"""
from math import pi, cos, sin
import numpy as np
from mathutils.bvhtree import BVHTree
from jiangwan_paving import noise, grid, interpolate

W,H=4096,1024


def contact(parts,px,py):
    # Use the actual street objects before their meshes are split into
    # street and interior exports. Exclude the old solid shopfront.
    vertices,faces=[],[]
    for (group,m),bm in parts.items():
        if group not in ('Trees','Pavement','Frontage','Cycle','Arcade'):
            continue
        for f in bm.faces:
            if min(v.co.z for v in f.verts)>1.23:continue
            k=len(vertices)
            vertices.extend(tuple(v.co) for v in f.verts)
            faces.append(tuple(range(k,len(vertices))))
    assert len(faces)>100
    tree=BVHTree.FromPolygons(vertices,faces)
    rays=[]
    for i in range(16):
        a=i*pi/6 if i<12 else (i+.42)*pi/2
        h=.294 if i<12 else .72
        r=(1-h*h)**.5
        rays.append((r*cos(a),r*sin(a),h))
    light=np.ones((H//8+2,W//8+2),np.float32)
    cast=tree.ray_cast
    for i,j in np.ndindex(light.shape):
        origin=(j*8*36/W-18,i*8*8/H-8,-.007)
        blocked=0
        for ray in rays:
            d=cast(origin,ray,1.16)[3]
            if d is not None:blocked+=(1-d/1.16)**1.6
        light[i,j]=max(.226,1-1.54*blocked/len(rays))
    assert .22<light.min()<.39 and light.max()>.98
    print('Pavement contact',len(faces),round(float(light.min()),3),flush=True)
    return interpolate(light,px/8,py/8)


def course(x,y,w,d,flake):
    # Split granite with staggered joints, a rounded arris and chipped edges.
    i=np.floor(y/d)
    u=x/w+(i%2)*.5
    j=np.floor(u)
    a,b=(u-j)*w,y-d*i
    edge=np.minimum(np.minimum(a,w-a),np.minimum(b,d-b))+.0036*flake
    joint=np.clip((.014-edge)*93,0,1)
    lip=np.clip(1-abs(edge-.018)*106,0,1)
    batch=np.sin(j*821+i*472)*.51+np.cos(i*11-j*78)*.49
    return 13*batch-joint*43+lip*7


def bake(parts,dest):
    import bpy
    # One colour map for one continuous surface. It uses the original
    # metric UVs and the original URP lighting, detail and shadow passes.
    px,py=grid(W,H)
    rng=np.random.default_rng(97156)
    light=contact(parts,px,py)
    x,y=px*(36/W)-18,py*(8/H)-8
    grain=noise(rng,px,py,1)
    flake=noise(rng,px,py,3)
    clouds=noise(rng,px,py,59,36)
    stain=noise(rng,px,py,17)
    def box(cx,cy,w,d):
        u,v=np.abs(x-cx)-w*.5,np.abs(y-cy)-d*.5
        return np.hypot(np.maximum(0,u),np.maximum(0,v))

    # Stone carts use the central strip. Inside the arcade the smaller
    # setts follow the shop wall. Near the gutter the bond turns across it.
    warp=flake*.0027+grain*.0016
    u,v=x+warp,y+warp
    t=course(u,v+5.03,.755,.375,grain)
    small=course(u,v+3.155,.319,.319,grain)-9
    t=np.where(v>-3.155,small,t)
    t=np.where(v<-7.31,course(v+7.31,u,.65,.288,grain)-17,t)
    for centre in (-3.165,-7.31):
        t=np.where(abs(v-centre)<.054,course(u,v-centre+.054,.72,.108,grain)-28,t)
    # Shoulders of the cross-drains. Preserve the original metal gratings.
    rust=np.zeros_like(x)
    for s in (-1,1):
        gap=box(s*3.41,-7.737,.684,.326)
        t=np.where(gap<.076+warp,grain*5-44,t)
        rust+=np.exp(-gap*5.42)
        pier=box(s*3.6,-1.86,.636,.628)
        light*=1-.48*np.exp(-pier*7)
        lane=box(s*6.09,-1.07,.447,2.828)
        light*=1-.41*np.exp(-lane*6)
    for cx,cy in ((-6.049,-5.813),(6.386,-5.827)):
        gap=box(cx,cy,1.217,1.217)
        t=np.where(gap<.093+warp,grain*4-8,t)
        rim=np.exp(-gap*6.12)
        rust+=rim
        light*=1-.209*rim
        # Diffuse attenuation of skylight, kept separate from the
        # directional sun and its real-time moving shadows.
        shade=np.exp(-((x-cx)**2*.28+(y-cy)**2*.52))
        light*=1-shade*(.303+.061*clouds+.021*stain)
    for cx in (-5.34,7.12,-7.13,-4.263,4.561,6.289):
        large=cx in (-5.34,7.12)
        d=np.hypot(x-cx,y+(7.311 if large else 7.589))
        light*=1-.62*np.exp(-np.maximum(0,d-(.184 if large else .143))*10.6)
    runoff=abs(y+7.92+.027*stain)
    t-=np.exp(-runoff*3.52)*(26+8*flake)
    t+=16*grain+8*flake+6*clouds+4*stain
    rust*=14+5*stain+3*grain
    # Ease back into the original neutral paving at both street ends.
    end=np.clip((abs(x)-13)/4.8,0,1)
    t=t*(1-end*.54)-19*end
    rgb=np.stack([t+152+rust,t+143+rust*.28,t+126-rust*.49],axis=-1)
    data=np.ones((H,W,4),np.float32)
    data[:,:,:3]=np.clip(rgb/255,0,1)**2.2*np.clip(light,.105,1)[:,:,None]
    assert np.isfinite(data).all()
    for cx,cy in ((-6.049,-5.813),(6.386,-5.827)):
        def lum(a,b):return data[int((b+8)*H/8),int((a+18)*W/36),:3].mean()
        # Sample the ground beside the curb, not below the soil block.
        assert lum(cx+.633,cy)<lum(cx+1.52,cy)
    image=bpy.data.images.new('Arcade stone',width=W,height=H,alpha=False,float_buffer=True)
    image.pixels.foreach_set(data.ravel())
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.dither_intensity=0
    image.save_render(filepath=str((dest/'JiangwanFootway.png').resolve()),scene=scene)
