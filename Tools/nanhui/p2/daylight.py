"""Bake diffuse sky, first-hit colour and sun visibility on independent planar charts.
RGB stores linear diffuse fill / 1.55. Alpha is visibility of a finite solar disc.
UV(0,0) is reserved for small, curved or distant surfaces using vertex lighting.
"""
import math
import numpy as np

SIZE=3072
SUN=np.array([.673,-.382,1.0],"f")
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
    # At player height reserve sampling density for the sun flecks,
    # the shop sill and individual leaves over the approach.
    if key[0]=="Fork" and n[2]>.93 and max(w,h)<11:d=max(3.625,d)
    if key[0] in ("Loggia","Printworks","Landing") and min(w,h)>.17:d=max(d,2.35)
    if key[0] in ("BankWest","HillCourt","BankLane") and max(w,h)<8:d=max(d,1.45)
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

def sun_disc(world,shade,origin,direction):
    # Only foliage leaks light. Rays that also cross a roof, blind or
    # lintel must stay fully occluded, even below a tree.
    ray=np.broadcast_to(direction,origin.shape).copy()
    open_sky=world.run(origin,ray)<0
    through=(shade.run(origin,ray)<0)&~open_sky
    return open_sky.astype('f')+np.float32(.205)*through


def illuminate(world,basecol,pos,nrm,count,shade):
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
        env=np.float32([.56,.47,.395])+np.float32([.165,.409,.817])*sky
        color=basecol[np.where(free,0,surf)]
        value=env*(.155+.27*(1-np.exp(-.115*dist[:,None])))+.8*color*np.float32([1.08,.97,.89])
        bounce=value*(.38+.62*(1-np.exp(-3.65*dist[:,None])))
        col+=np.where(free[:,None],env,bounce)
    col/=count
    # Small electric light pools, integrated once into diffuse fill.
    for px,py,pz,power in [(-29.65,16.09,2.923,4.63),(-20.515,2.124,5.278,4.761),
                           (-21.921,2.131,5.281,4.673),(2.63,7.911,6.072,2.38),(-.813,8.891,5.988,2.21),
                           (-8.931,1.635,5.967,2.8),(1.756,8.443,3.986,4.81),(-11.26,9.88,6.302,2.26),(-15.24,9.88,6.302,2.42),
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
                           (-7.56,-11,5.49,1.35),(-7.51,-5.85,5.21,1.12),(2.317,8.683,3.59,4.61),(2.426,10.236,3.206,4.72),
                           (-2.25,7.73,3.57,1.79),(-9.012,1.212,5.452,2.14),(-8.717,2.188,5.1,1.413),(1.35,7.908,3.94,2.24),(2.303,11.753,3.317,3.15)]:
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
    col*=1-.845*(contact[:,None]/count)
    # Reuse the first-hit rays to locate the actual lower edge of a wall
    # and its overhangs. Slight falloff follows runoff below each sill.
    # This lives in the static bounce atlas, with no camera-dependent noise.
    walls=(np.abs(nrm[:,2])<.063)&(pos[:,2]>.1)
    if np.any(walls):
        at=pos[walls]+.036*nrm[walls]
        up=np.tile(np.float32([0,0,1]),(len(at),1))
        head=shade.run(at,up,query="DISTANCE")
        foot=shade.run(at,-up,query="DISTANCE")
        x=at[:,0]+at[:,1]
        patina=np.clip(.61+.21*np.sin(x*5.77)+.183*np.sin(x*19.137)+.239*np.cos(x*9.91),.12,1)
        toe=np.exp(-foot*(6.1-2.67*patina))*patina
        eave=np.exp(-head*(7.72-3.417*patina))*patina
        col[walls]*=1-toe[:,None]*np.float32([.39,.335,.32])-eave[:,None]*np.float32([.22,.261,.29])
    count=max(3,min(10,count//2))
    facing=np.sum(nrm*SUN,axis=1)>0
    start=origin[facing]
    for i in range(count):
        theta=i*2.399963
        r=.0102*math.sqrt((i+.5)/count)
        v=SUN+np.float32([r*math.cos(theta),r*math.sin(theta),0])
        direct[facing]+=sun_disc(world,shade,start,v)/count
    return np.column_stack((col/1.55,direct))

def bake(folder,world,colors,groups,samples,shade):
    image=np.zeros((SIZE,SIZE,4),np.uint8)
    for k,(p,n,attr,idx) in groups.items():
        if k[1]!=3:light_uv[k]=np.zeros((len(p),2),'<u2')
    if samples:
        # Objects without a planar chart store sun visibility per vertex
        # in UV2.y. UV2.x==0 is the selector. Leaves stay two-sided.
        for key,(points,normals,attrib,indices) in groups.items():
            if key[1]==3:continue
            target=light_uv[key]
            if key[0].startswith("Far"):
                target[:,1]=65535
                continue
            if key[1] not in (0,1):continue
            for start in range(0,len(points),100000):
                src=np.array(points[start:start+100000],dtype='f')
                amount=np.zeros(len(src),'f')
                count=min(5,max(2,samples//3))
                for i in range(count):
                    a=2.399963*i
                    d=SUN+np.float32([.010*math.cos(a),.010*math.sin(a),0])
                    amount+=sun_disc(world,shade,src+.008*d,d)/count
                target[start:start+len(src),1]=np.rint(amount*65535)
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
            values=illuminate(world,colors,np.vstack(points),np.vstack(normal),samples,shade)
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
