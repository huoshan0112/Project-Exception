"""The view beyond the 05B aperture. Render-only scenery, in metres."""
from geometry import *

def crown(rng,x,y,z,w,shade):
    # Low-cost overlapping crowns at 100 m or more. Smooth normal fan and
    # irregular silhouette, no intersecting alpha cards on the horizon.
    n=7
    c=(x,y,z)
    radii=[rng.uniform(.79,1.21)*w for j in range(n)]
    phase=rng.uniform(0,2*pi)
    for i,(s,h) in enumerate(((.49,-.49),(1.,-.09),(.816,.47),(.281,.745))):
        ring=[]; normals=[]
        for j,r in enumerate(radii):
            t=phase+2*pi*j/n+.153*i
            v=(cos(t)*s,sin(t)*s,h+rng.uniform(-.108,.108))
            ring.append(add(c,mul(v,r)))
            normals.append(norm((v[0],v[1],v[2]*1.44+.12)))
        if i:
            for j in range(n):
                face(shade,[prev[j-1],prev[j],ring[j],ring[j-1]],
                     normals=[pn[j-1],pn[j],normals[j],normals[j-1]])
        prev,pn=ring,normals
    face(shade,ring,normals=normals)


def ridge():
    zone("FarHills")
    rng=random.Random(510)
    for layer,(y,color,base) in enumerate(((346,"778b96",61),(298,"536e79",42),(247,"405e60",24))):
        for i in range(347):
            x=-518+i*3.
            u=x+61*layer
            h=base+13*sin(u*.044)+9*cos(u*.091)+5*sin(u*.17)+rng.uniform(-2,2)
            if layer==2:h+=5*sin(x*.34)
            if i:
                face(color,[(x-3,y,-2),(x,y,-2),(x,y,h),prev])
            prev=(x,y,h)
    # Silt wall and the low transport promenade, interrupted by the landing.
    box("424e4e",-326,323,151,243,-1.52,2.08)
    box("918a79",-310,315,150.67,152,1.96,2.56)
    for x in range(-272,280,7):
        box("4e5553",x,x+.56,150.48,151.34,-1.31,2.33)
    tones=("335932","354c31","4a612f","30523c","446136","586f39")
    for i in range(110):
        x=-272+4.95*i
        if 18<x<44:continue
        h=rng.uniform(4.15,8.46)
        y=rng.uniform(155,162)
        tube("584535",(x,y,2.),(x+.23,y,h),.42,5)
        for j in range(2):
            crown(rng,x+2*j,y-1.79*j,h-1.37*j,rng.uniform(2.93,5.14),rng.choice(tones))
    # A ragged fringe projects outside the broad masses. Leave light
    # showing between crowns at the ferry opening rather than a hedge.
    fine=random.Random(5930)
    for j in range(59):
        x=-157+j*5.6+fine.uniform(-1.9,1.9)
        if 17<x<45:continue
        y=fine.uniform(152.1,155)
        h=fine.uniform(4.67,8.37)
        tube("484136",(x,y,2.31),(x+.34,y+.46,h),.191,5)
        for i in range(3):
            crown(fine,x+fine.uniform(-1.281,1.319),y+fine.uniform(-.66,.74),
                  h+fine.uniform(-1.362,1.381),fine.uniform(1.421,2.371),fine.choice(tones))
    # Different depths of commercial, residential and civic skyline. Leave
    # a notch above the ferry bow, and a low interval between office clusters.
    zone("FarOffices")
    def block(x,y,z,h,w,b,color,chamfer=0):
        mat=finish(color,-12)
        if chamfer:pad(mat,x-w*.5,x+w*.5,y,y+b,z,h,chamfer)
        else:box(mat,x-w*.5,x+w*.5,y,y+b,z,h)
    for j in range(32):
        x=-292+j*18.72+rng.uniform(-4,4)
        h=20+27*(.5+.5*sin(x*.072+1.8))+rng.uniform(-6,11)
        if -14<x<36:h*=.66
        w=rng.uniform(11,17)
        y=205+rng.uniform(0,27)
        tone=rng.choice(["7191a1","887f71","a3a299","98a6a5","577487"])
        block(x,y,2,h,w,12,tone)
        box("716e65",x-w*.43,x+w*.23,y+1.18,y+7.46,h,h+2.27)
    for j in range(25):
        x=-243+j*20+rng.uniform(-1.4,1.4)
        y=rng.uniform(170,187)
        w=rng.uniform(12,17)
        h=rng.uniform(13.3,27)+(.5+.5*sin(.127*x))*11
        if -38<x<28 or 56<x<74:continue
        block(x,y,2,h,w,12.6,rng.choice(["b7987f","777765","928a7d","b8ae8e","6a8e9d"]),1.1)
        pad("d0c9ab",x-.51*w,x+.51*w,y-.26,y+12.95,h-.36,h+.37,1.22)
        if j%3==1:
            for k in range(4):
                a=x-w*.41+w*.26*k
                box("b5ab95",a,a+.51,y-.37,y+.02,3,h-.375)
        else:
            for z in np.arange(8,h-1,6.37):
                box("92897b",x-.49*w,x+.49*w,y-.56,y+.3,z,z+.416)
        block(x-1,y+1.7,h+.37,h+2.1,w*.67,7,"706b5f")
    # Three deliberate profiles: paired slab / chamfered glass / stepped top.
    for x,y,h,w,style in ((-121,195,58,19,2),(-75,219,66,22,1),(-27,182,51,18,0),
                           (-6,193,68,15,1),(61,181,52,17,2),(108,197,71,20,0),(164,194,65,21,2)):
        if style==0:
            for side in (-1,1):
                a=x+side*w*.243
                v=y+side*2.3
                height=h+side*3.35
                block(a,v,2,height,w*.524,15,"7b9ca9" if side>0 else "667f87")
                box("bcb8a7",a-.24*w,a-.24*w+.84,v-.38,v+.38,2,height+1.38)
                box("b4b2a3",a-.27*w,a+.27*w,v-.18,v+14,height,height+.75)
        elif style==1:
            block(x,y,2,h,w,16,"41667b",2.86)
            block(x,y+1.74,h,h+3.7,w*.73,12,"516a76",1.21)
            for k in range(3):
                a=x-w*.26+k*w*.26
                box("96a89d",a,a+.36,y-.51,y+.1,2,h+.84)
            for z in (h*.47,h-.66):
                pad("87999a",x-w*.5-.31,x+w*.5+.31,y-.56,y+16.31,z,z+.59,2.94)
        else:
            for j in range(3):
                block(x+j*.84,y+j*1.88,2 if j==0 else h-18+9*(j-1),h-18+9*j,w-3.37*j,
                      17-2*j,"718b8a",1.13)
    # Paired, shallow viaduct arcs leave the centre of the landing visible.
    zone("FarBridge")
    for i in range(22):
        def centre(t):
            return (-220+20*t,138+7*sin(t*.386),6.+1.65*cos(t*.502))
        a,b=centre(i),centre(i+1)
        for m,r,h,H in (("616564",2.45,-.684,0),("a1a298",3.12,0,.444),("777c7a",3.13,.444,.83)):
            def chord(pt):
                x,y,z=pt
                return [(x,y-r,z+h),(x,y-r,z+H),(x,y+r,z+H),(x,y+r,z+h)]
            left,right=chord(a),chord(b)
            for k in range(4):
                face(m,[left[k-1],right[k-1],right[k],left[k]])
        x,y,z=a
        tube("757e78",(x,y,-1.11),(x,y,z-2),.67,8,.84)
        for s in (-1,1):
            tube("757e78",(x,y,z-2.6),(x+2.6*s,y,z-.55),.46,6,.58)
    for j in range(4):
        x=17.2+j*6.69
        box("486367",x,x+6.66,146.1,155,2.45,8.03)
        box("a86d54",x,x+6.65,145.86,146.32,5.87,6.47)
        beam("beae91",(x+3.34,145.91),(x+3.34,155.4),6.68,8.02,8.58)
        tube("bbb299",(x+.3,145.81,8.61),(x+3.35,145.81,10.59),.19,6)
        tube("bbb299",(x+6.39,145.81,8.61),(x+3.35,145.81,10.59),.19,6)
