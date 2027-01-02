"""Bake diffuse sky, first-hit colour and sun visibility on independent planar charts.
RGB stores linear diffuse fill / 1.55. Alpha is visibility of a finite solar disc.
UV(0,0) is reserved for small, curved or distant surfaces using vertex lighting.
"""
import math
import numpy as np

SIZE=2048
SUN=np.array([.565,-.568,1.0],"f")
SUN/=np.linalg.norm(SUN)
charts=[]
light_uv={}

def register(key,first,quad,n):
    if len(quad)!=4 or key[0].startswith("Far"):return
    p,a,b,c=quad
    if key[0]!="BankLane" and max(abs(a[k]+c[k]-b[k]-p[k]) for k in range(3))>.003:return
    w=math.dist(a,p)
    h=math.dist(c,p)
    if min(w,h)<.066 or w*h<.053 or max(w,h)>64:return
    if min(z for x,y,z in quad)>14 or max(z for x,y,z in quad)<-.05:return
    if n[2]<-.98 and p[2]<1.5:return
    # Prioritize the fork, shop counters, colonnade and gate piers.
    d=1
    if key[0] in ("Fork","Landing","Court-home","Breakfast","Ice","Watch","Lane","Bindery","Arc","Tea","Garden","Lodging"):
        d=1.69
    if key[0]=="Uphill" and max(w,h)<5.1:d=1.84
    if max(w,h)>14 or p[2]>9:d=.72
    # Resolve contact under the press, near the till and along the first flight.
    # Keep large hidden undersides and distant walls at the previous density.
    if n[2]>.94 and ((key[0]=="Bindery" and 2.35<p[2]<3.38) or
                     (key[0]=="Fork" and min(w,h)<.34 and 0<p[1]<3.01) or
                     (key[0]=="Uphill" and 4.35<p[2]<4.65 and max(w,h)<1.63) or
                     (key[0]=="Breakfast" and 4.12<p[2]<4.68 and max(w,h)<2)):
        d=4.31
    charts.append((key,first,quad,n,w*d,h*d))

def pack():
    rows=sorted(charts,key=lambda item:-min(item[-2:]))
    for density in (23,20,18,16,14,12,10,8):
        out=[]
        x=y=1
        row=0
        for key,first,quad,n,w,h in rows:
            flip=w<h
            W=max(3,math.ceil(max(w,h)*density))
            H=max(3,math.ceil(min(w,h)*density))
            if x+W+2>=SIZE:
                x=1;y+=row+2;row=0
            if y+H+2>=SIZE:break
            out.append((key,first,quad,n,W,H,x+1,y+1,flip))
            row=max(row,H);x+=W+2
        if len(out)==len(rows):
            print("Daylight",len(out),"charts",density,"texels/m;",sum(v[4]*v[5] for v in out),"samples per ray")
            return out
    raise RuntimeError("Daylight atlas full")

def illuminate(world,basecol,pos,nrm,count):
    # Interleave a cosine hemisphere about the actual face normal. Rays are offline only.
    tangent=np.zeros_like(nrm)
    tangent[:,2]=1
    tangent[np.abs(nrm[:,2])>.95]=[0,1,0]
    tangent=np.cross(tangent,nrm)
    tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
    other=np.cross(nrm,tangent)
    col=np.zeros_like(nrm)
    direct=np.zeros(len(pos),'f')
    origin=pos+.008*nrm
    contact=np.zeros(len(pos),'f')
    for j in range(count):
        t=(j+.5)/count
        a=2.399963*j+.31
        u=math.sqrt(t)*math.cos(a);v=math.sqrt(t)*math.sin(a)
        ray=(math.sqrt(1-t)*nrm+u*tangent+v*other).astype('f')
        # The nearest surface contributes its own diffuse tint, with contact falloff.
        hits=world.run(origin,ray,output=1)
        dist=np.clip(hits["tfar"],0,60)
        contact+=np.exp(-dist*8.3)
        surf=hits["primID"]
        free=(surf<0)|(surf>=len(basecol))|(dist>=58)
        sky=np.clip(.37+.67*ray[:,2:3],0,1)
        env=np.float32([.52,.44,.36])+np.float32([.18,.418,.74])*sky
        color=basecol[np.where(free,0,surf)]
        value=env*(.12+.29*(1-np.exp(-.115*dist[:,None])))+.71*color
        bounce=value*(.38+.62*(1-np.exp(-3.65*dist[:,None])))
        col+=np.where(free[:,None],env,bounce)
    col/=count
    # Small electric light pools, integrated once into diffuse fill.
    for px,py,pz,power in [(-11.26,9.88,6.302,2.26),(-15.24,9.88,6.302,2.42),
                           (-23.931,21.127,2.69,3.58),(-19.269,21.127,2.69,3.41),
                           (-29.95,11.37,5.21,2.66),(-.916,9.214,5.657,1.749),(-11.362,2.14,5.782,5.92),(-13.51,2.153,5.847,4.346),
                           (-10.46,3.353,5.925,2.27),(-12.786,.733,5.495,1.47),
                           *[(-9.94,y,5.94,1.75) for y in (-13.33,-11.87,-10.41,-8.95,-7.49)],
                           *[(-5.898,y,6.11,1.12) for y in (-18.14,-14.69,-11.24,-7.79,-4.34)],
                           *[(8.123,y,5.817,4.96) for y in (7.934,4.973,2.06,-.924)],
                           *[(x,12.763,1.96,1.39) for x in (21.16,18.85,15.8)],
                           *[(x,20.614,2.358,2.87) for x in (27.338,30.162,32.969)],
                           (1.148,17.354,2.126,1.797),(2.39,18.365,2.122,1.421),
                           (-3.017,17.279,2.181,2.092),(-4.046,17.279,2.181,1.584),(-4.344,17.977,6.235,1.586),
                           (-8.26,9.633,6.216,2.493),(-1.603,11.96,3.948,1.344),
                           (-7.56,-11,5.49,1.35),(-7.51,-5.85,5.21,1.12),(2.61,8.75,3.82,1.34),(2.496,10.285,3.085,1.38),
                           (-2.25,7.93,3.39,.59),(-9.012,1.212,5.452,2.14),(-8.717,2.188,5.1,1.413),(1.35,7.908,3.94,.55)]:
        vec=np.float32([px,py,pz])-pos
        d2=np.sum(vec*vec,axis=1)
        use=(d2<6.25)&(d2>.012)&(np.sum(vec*nrm,axis=1)>0)
        if not np.any(use):continue
        r=np.sqrt(d2[use])
        l=vec[use]/r[:,None]
        hit=world.run(origin[use],l,query="DISTANCE")
        light=(hit>r-.052)*np.sum(nrm[use]*l,axis=1)*power*(1-r/2.5)**2/(.48+d2[use])
        col[use]+=light[:,None]*np.float32([1.25,.739,.343])
    # Keep this local darkening off directly sunlit patches. Only baked fill
    # receives the extra contact term, including the light pools above.
    col*=1-.68*(contact[:,None]/count)
    count=max(3,min(10,count//2))
    facing=np.sum(nrm*SUN,axis=1)>0
    start=origin[facing]
    for i in range(count):
        theta=i*2.399963
        r=.019*math.sqrt((i+.5)/count)
        v=SUN+np.float32([r*math.cos(theta),r*math.sin(theta),0])
        direct[facing]+=(world.run(start,np.broadcast_to(v,start.shape).copy())<0)/count
    return np.column_stack((col/1.55,direct))

def bake(folder,world,colors,groups,samples):
    image=np.zeros((SIZE,SIZE,4),np.uint8)
    for k,(p,n,attr,idx) in groups.items():
        if k[1]!=3:light_uv[k]=np.zeros((len(p),2),'<u2')
    if samples:
        atlas=pack()
        points=[];normal=[];boxes=[];count=0
        for j,(key,first,quad,n,w,h,x,y,flip) in enumerate(atlas):
            source=np.float32(quad)
            order=[0,3,2,1] if flip else [0,1,2,3]
            origin,a,opposite,b=source[order]
            v,u=np.mgrid[:h,:w].astype('f')
            t=(u.ravel()[:,None]+.5)/w
            r=(v.ravel()[:,None]+.5)/h
            samples_xyz=origin+(a-origin)*t+(b-origin)*r
            # Match the diagonal shared by triangles 012 and 023 on bends.
            if key[0]=="BankLane":
                samples_xyz+=np.minimum(t,r)*(opposite+origin-a-b)
            points.append(samples_xyz)
            normal.append(np.broadcast_to(np.float32(n),(w*h,3)))
            uv=np.float32([(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
            light_uv[key][first:first+4]=np.rint(uv[order]*65535/SIZE)
            boxes.append((x,y,w,h))
            count+=w*h
            if count<170000 and j+1<len(atlas):continue
            values=illuminate(world,colors,np.vstack(points),np.vstack(normal),samples)
            i=0
            for x,y,w,h in boxes:
                block=values[i:i+h*w].reshape(h,w,4)
                # A replicated border prevents colour from unrelated neighbours bleeding in.
                pad=np.pad(block,((1,1),(1,1),(0,0)),mode='edge')
                rgb=pad[:,:,:3]
                rgb[1:-1,1:-1]=.62*block[:,:,:3]+.095*(rgb[1:-1,2:]+rgb[1:-1,:-2]+rgb[2:,1:-1]+rgb[:-2,1:-1])
                image[y-1:y+h+1,x-1:x+w+1]=np.uint8(255*np.clip(pad,0,1))
                i+=h*w
            points.clear();normal.clear();boxes.clear();count=0
    (folder/"daylight.bin").write_bytes(image.tobytes())
