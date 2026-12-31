"""Build the Jiangwan ferry corner in metres. Blender X,Y,Z = Unity X,Z,Y.
Run with Blender 4.5 --background --factory-startup --python-exit-code 1
--python Tools/jiangwan_ferry.py -- <output folder>.  No imported assets.
"""
import math
from math import sin, cos, pi, radians, hypot
from collections import defaultdict
from pathlib import Path
import sys

# The existing arcade ends at northing 8.82. The two street levels meet
# one building. Changing the rise changes the ramp and BOTH stair flights.
CX, CY, R = 24.6, 34., 5.
DROP = 3.36
LOW = -DROP
RIDGE = 5.32
WEST, EAST = CX-R, CX+R
ZONE = 'Street'
SOLID = 'Ferry_Collision'
parts = defaultdict(lambda: ([], []))


def put(name, points, faces):
    verts, polys = parts[name]
    start = len(verts)
    verts.extend(points)
    polys.extend(tuple(start+i for i in face) for face in faces)


def loft(key, footprint, bottom, top, solid=False):
    # Points wind counterclockwise from above. The top may be a ramp.
    n = len(footprint)
    heights = top if isinstance(top, (list, tuple)) else [top]*n
    assert min(heights) > bottom and len(heights) == n
    assert sum(x*b-y*a for (x,y),(a,b) in zip(footprint, footprint[1:]+footprint[:1])) > 0
    pts = [(x,y,bottom) for x,y in footprint] + [(x,y,z) for (x,y),z in zip(footprint,heights)]
    faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    if key:
        put(ZONE+'_'+key,pts,faces)
    if solid:
        put(SOLID,pts,faces)


def box(key, x0, x1, y0, y1, bottom, top, solid=False):
    assert x1 > x0 and y1 > y0
    loft(key, [(x0,y0),(x1,y0),(x1,y1),(x0,y1)], bottom, top, solid)


def bar(key, p, q, radius, count=8):
    from mathutils import Vector
    p,q = Vector(p),Vector(q)
    d = (q-p).normalized()
    u = d.orthogonal().normalized()*radius
    v = d.cross(u)
    ring = [u*cos(2*pi*i/count)+v*sin(2*pi*i/count) for i in range(count)]
    pts = [tuple(base+offset) for base in (p,q) for offset in ring]
    faces = [(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    faces += [tuple(reversed(range(count))),tuple(range(count,2*count))]
    put(ZONE+'_'+key,pts,faces)


def edge(key, a,b, width,bottom,top,solid=False):
    dx,dy = b[0]-a[0],b[1]-a[1]
    length = hypot(dx,dy)
    u,v = -dy*width/(2*length),dx*width/(2*length)
    loft(key, [(a[0]-u,a[1]-v),(b[0]-u,b[1]-v),(b[0]+u,b[1]+v),(a[0]+u,a[1]+v)],
         bottom,top,solid)


def polar(radius,theta):
    return (CX+radius*sin(theta),CY-radius*cos(theta))


def sector(key, r0, r1, a,b,bottom,top,solid=False):
    footprint = [polar(r0,a),polar(r1,a),polar(r1,b),polar(r0,b)]
    loft(key, footprint, bottom, top, solid)


def balustrade(p,q,z0,z1):
    span = hypot(q[0]-p[0],q[1]-p[1])
    count = max(1,math.ceil(span/.98))
    for i in range(count):
        t=i/count
        x,y,z = p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),z0+t*(z1-z0)
        bar('Jade',(x,y,z-.08),(x,y,z+1.06),.045)
    for h in (.18,.57,1.06):
        bar('Brass' if h>1 else 'Jade', (*p,z0+h), (*q,z1+h), .041 if h>1 else .024)
    edge(None,p,q,.096,min(z0,z1)-.1,max(z0,z1)+1.08,True)


def approaches():
    global ZONE
    ZONE='HighStreet'
    # The first corner is deliberately level for the turn out of the arcade.
    box('Stone',15.35,18.6,8.82,13.32,-.4,0,True)
    box('Stone',15.35,17.6,13.32,34,-3.84,0,True)
    box('Stone',15.35,WEST,34,52,-3.84,0,True)
    box('Lime',11.25,15.35,11.43,21.5,-.32,6.39,True)
    box('Paint',10.3,15.35,21.5,32,-.32,9.02,True)
    box('Tile',9.28,15.35,32,52,-.32,6.06,True)
    box('Lime',15.32,19.63,51.72,52.12,-.38,1.21,True)
    # A tapered shoulder shields the delivery court from the upper lane.
    box('Stone',17.48,17.61,21,33.96,0,.22,True)
    balustrade((17.53,20.9),(17.53,33.96),.19,.19)
    # The previous market mass blocked the entire landmark on approach.
    # Open a raised belvedere above the original quay retaining wall.
    box('Stone',17.6,28.71,13.32,21,LOW-.4,0,True)
    box('Plaster',17.6,28.71,20.94,21.08,LOW,0,True)
    box('Tile',18.6,28.71,13.32,13.5,-1.02,.16,True)
    balustrade((18.68,13.45),(28.67,13.45),.13,.13)
    balustrade((17.62,20.92),(28.7,20.92),0,0)
    # Benches sit flush with the rail, leaving the central path clear.
    for x in (18.22,24.6):
        box('Wood',x,x+2.34,13.83,14.26,.384,.451,True)
        for k in (x+.19,x+2.11):
            box('Jade',k,k+.075,13.86,14.21,0,.4)
    ZONE='LowerMarket'
    # Forty metres of falling street, with a flat turning square halfway.
    loft('Stone',[(18.6,8.82),(38.6,8.82),(38.6,13.32),(18.6,13.32)],
         LOW-.44, [0,LOW/2,LOW/2,0], True)
    box('Stone',38.6,43.1,8.82,13.32,LOW-.44,LOW/2,True)
    loft('Stone',[(38.6,13.32),(43.1,13.32),(43.1,33.32),(38.6,33.32)],
         LOW-.44,[LOW/2,LOW/2,LOW,LOW],True)
    box('Paint',17.59,43.3,7.12,8.82,LOW-.4,5.74,True)
    box('Lime',43.1,46,8.82,38,LOW-.4,7.17,True)
    box('Paint',28.71,38.6,13.32,21,LOW-.4,4.21,True)
    box('Tile',34.4,38.6,21,33.32,LOW-.4,6.37,True)
    box('Stone',17.6,34.4,21,34,LOW-.27,LOW,True)
    box('Stone',34.4,43.1,33.32,34,LOW-.27,LOW,True)
    box('Stone',EAST,43.1,34,52,LOW-.27,LOW,True)
    box('Stone',15.35,43.1,52,56,LOW-.27,LOW,True)
    box('Paint',36.3,43.1,37.8,44.1,LOW-.27,3.83,True)
    box('Tile',37.92,43.1,44.1,51.91,LOW-.27,6.66,True)
    box('Lime',43.05,43.47,37.75,56,LOW-.27,LOW+1.17,True)
    box('Lime',15.13,15.46,52,56,LOW-.27,LOW+1.17,True)
    box('Stone',15.35,43.1,55.65,56,LOW,LOW+.31,True)
    balustrade((15.4,55.8),(43.12,55.8),LOW+.25,LOW+.25)
    # Arcade wall on the inside of the inclined street. Divide by tenancy.
    for j in range(3):
        x=29.03+j*3.25
        z=LOW*(x+1.26-18.6)/40
        box('Jade',x,x+2.55,13.23,13.32,z+.42,z+2.54)
        box('Ink',x+.09,x+2.46,13.16,13.23,z+.55,z+2.45)
        for k in range(1,4):
            u=x+.62*k
            box('Jade',u,u+.07,13.14,13.21,z+.5,z+2.47)
        box('Lime',x-.1,x+2.62,12.91,13.33,z+2.55,z+2.68)
        box('Rose' if j%2 else 'Canvas',x-.1,x+2.62,12.43,13.33,z+2.68,z+2.79)


def stair_and_bow():
    global ZONE
    ZONE='CurvedSteps'
    # The two landings and four short flights share one continuous collision
    # ramp per tread. No change to the walker's step offset or camera height.
    count=48
    offsets = [0]*6 + [1]*6 + [0]*4 + [1]*6 + [0]*4 + [1]*6 + [0]*4 + [1]*6 + [0]*6
    assert sum(offsets)==24 and len(offsets)==count
    z=0
    for i,t in enumerate(offsets):
        a=-pi/2+i*pi/count
        b=a+pi/count
        next_z=z+t*LOW/24
        sector('Stone',5.02,7,a,b,LOW-.22,z)
        sector(None,5.02,7,a,b,LOW-.22,[z,z,next_z,next_z],True)
        if t:
            sector('Lime',5.04,6.96,b-.009,b,z-.036,z+.004)
        for r in (5.14,6.9):
            balustrade(polar(r,a),polar(r,b),z,next_z)
        z=next_z
    assert abs(z-LOW)<1e-5
    # Curved ticket-office end, viewed across the steps. Each radial bay
    # has a recessed steel window above the sill and a real opening behind.
    ZONE='Bow'
    for i in range(32):
        a,b=-pi/2+i*pi/32,-pi/2+(i+1)*pi/32
        sector('Tile',4.78,5.02,a,b,LOW-.21,-.22,True)
        sector('Lime',4.76,5.02,a,b,-.22,.89,True)
        sector('Paint',4.76,5.02,a,b,3.67,5.26,True)
        sector('Lime',4.84,5.36,a,b,.8,.91)
        sector('Lime',4.79,5.49,a,b,3.65,3.84)
        sector('Lime',4.52,5.28,a,b,5.13,5.34)
        sector('Jade',4.89,4.98,a,b,3.01,3.093)
        sector('Jade',4.89,4.99,a,b,.91,1.01)
        if i%2==0:
            sector('Jade',4.87,5.01,a,a+.012,.91,3.674)
        sector('Jade',4.89,4.97,a,b,2.24,2.286)
        # Single face with an outward normal. The shared glazing material is double-sided.
        p,q=polar(4.93,a),polar(4.93,b)
        put('CurvedPane_Glass',[(*p,.902),(*q,.902),(*q,3.676),(*p,3.676)],[(0,1,2,3)])
        if i%4==0:
            sector('Lime',4.66,5.12,a,a+.033,.91,3.674)
        sector(None,4.87,4.95,a,b,.89,3.68,True)
    arc=[polar(R,-pi/2+i*pi/32) for i in range(33)]
    loft('Terrazzo',arc,-.27,0,True)
    loft('Ceiling',arc,5.21,RIDGE,True)
    # Clock housing and nested rim, hands fixed at the 08:00 study time.
    ZONE='Clock'
    axis=CY-5.09
    for r,dy,depth,mat in [(1.49,-.095,.26,'Plaster'),(1.328,-.16,.08,'Brass'),
                           (1.243,-.22,.09,'Dark'),(1.183,-.27,.09,'Porcelain')]:
        bar(mat,(CX,axis+dy,5.32),(CX,axis+dy+depth,5.32),r,56)
    for i in range(60):
        a=i*pi/30
        def pointer(d,y):
            return (CX+d*sin(a),axis-y,5.32+d*cos(a))
        hour=i%5==0
        bar('Dark',pointer(1.003 if hour else 1.076,.296),pointer(1.134,.296),.024 if hour else .012)
    for i,r in [(0,.895),(8,.586)]:
        a=i*pi/6
        bar('Ink',pointer(-.14,.33),pointer(r,.33),.053 if i==0 else .07)
    bar('Brass',(CX,axis-.441,5.32),(CX,axis-.29,5.32),.093,16)


def hall():
    global ZONE
    ZONE='PassengerHall'
    box('Terrazzo',WEST,EAST,34,52,LOW-.3,LOW,True)
    box('Ceiling',WEST,EAST,34,52,RIDGE-.18,RIDGE,True)
    box('Terrazzo',WEST,EAST,34,37,-.26,0,True)
    box('Terrazzo',WEST,22.27,37,52,-.26,0,True)
    # The upper walk crosses the rear end but leaves two storeys of air.
    box('Terrazzo',22.27,EAST,49.18,52,-.26,0,True)
    balustrade((22.25,37),(22.25,49.18),0,0)
    balustrade((22.25,49.18),(29.48,49.18),0,0)
    balustrade((22.25,36.93),(26.51,36.93),0,0)
    balustrade((29.08,36.93),(29.55,36.93),0,0)
    box('Plaster',WEST,WEST+.23,34,52,LOW,-.22,True)
    box('Lime',WEST,WEST+.23,34,38.23,0,5.2,True)
    box('Paint',WEST,WEST+.23,40.81,52,0,5.2,True)
    box('Lime',WEST,WEST+.23,38.23,40.81,3.41,5.2,True)
    box('Jade',WEST-.42,WEST+.2,37.71,41.24,3.34,3.53)
    # Lower street door clears the foot of the internal stair.
    for a,b in [(34,46.32),(48.82,52)]:
        box('Plaster',EAST-.23,EAST,a,b,LOW,1.02,True)
    box('Lime',EAST-.23,EAST,46.32,48.82,LOW+2.94,1.02,True)
    box('Paint',EAST-.23,EAST,34,52,4.26,5.2,True)
    box(None,EAST-.19,EAST-.1,34,52,1.,4.31,True)
    put('EastPane_Glass',[(EAST-.11,y,z) for y,z in [(34,1.02),(52,1.02),(52,4.26),(34,4.26)]],[(0,1,2,3)])
    for lo,hi in [(LOW+.98,-.37),(1.,4.28)]:
        put('RiverPane_Glass',[(x,51.86,z) for x,z in [(EAST,lo),(WEST,lo),(WEST,hi),(EAST,hi)]],[(0,1,2,3)])
    box('Jade',EAST-.23,EAST+.17,34,52,.96,1.056)
    box('Jade',EAST-.21,EAST,34,52,3.43,3.51)
    for i in range(25):
        y=34+.745*i
        box('Jade',EAST-.15,EAST+.01,y,y+.07,1.02,4.27)
    for j in range(6):
        y=34.14+3.48*j
        box('Lime',EAST-.24,EAST+.115,y,y+.29,1.02,4.53)
        box('Lime',WEST+.03,WEST+.44,y,y+.29,-.26,4.72)
        # Shallow steel bow trusses. The tie beam is above the high door.
        bar('Jade',(WEST,y,4.08),(EAST,y,4.08),.065)
        for k in range(10):
            x=WEST+k
            za=4.14+.947*sin(pi*k/10)
            zb=4.14+.947*sin(pi*(k+1)/10)
            bar('Jade',(x,y,za),(x+1,y,zb),.069)
            bar('Jade',(x,y,4.08),(x+1,y,zb),.028)
    # Deep river windows both above and below the landing.
    box('Lime',WEST,EAST,51.73,52,LOW,LOW+.98,True)
    box('Lime',WEST,EAST,51.73,52,-.37,1,True)
    box('Lime',WEST,EAST,51.73,52,4.28,5.2,True)
    box(None,WEST,EAST,51.83,51.91,LOW+.98,4.28,True)
    for j in range(15):
        x=WEST+.701*j
        box('Jade',x,x+.076,51.78,51.935,LOW+.98,4.28)
    for x in (22.1,25.23):
        for y in (36.75,49.43):
            bar('Lime',(x,y,LOW),(x,y,-.24),.194,16)
            bar('Jade',(x,y,LOW),(x,y,LOW+.83),.234,16)
    # 12 risers, a 1.2 m landing, 12 risers. Dedicated ramp hides tread jitter.
    ZONE='InnerStair'
    a,b=26.47,29.13
    for h in (0,1):
        y=37+4.8*h
        z=h*LOW/2
        for i in range(12):
            box('Stone',a,b,y+.30*i,y+.30*(i+1),LOW-.02,z+i*LOW/24)
            box('Brass',a,b,y+.30*(i+1)-.032,y+.30*(i+1),z+i*LOW/24-.04,z+i*LOW/24+.004)
        loft(None,[(a,y),(b,y),(b,y+3.6),(a,y+3.6)],LOW-.06,[z,z,z+LOW/2,z+LOW/2],True)
        for x in (a+.06,b-.06):
            balustrade((x,y),(x,y+3.6),z,z+LOW/2)
            if h==0:
                balustrade((x,y+3.6),(x,y+4.8),LOW/2,LOW/2)
    box('Stone',a,b,40.6,41.8,LOW-.26,LOW/2,True)
    # Waiting rows leave two clear aisles and the sightline to the ticket hall.
    ZONE='Seating'
    for row in range(4):
        for x in (20.42,23.76):
            y=38.61+row*1.63
            for i in range(4):
                box('Wood',x,x+1.97,y+i*.119,y+i*.119+.108,LOW+.413,LOW+.468)
            for i in range(3):
                box('Wood',x,x+1.97,y-.026,y+.041,LOW+.56+i*.139,LOW+.68+i*.139)
            for u in (x+.15,x+1.82):
                box('Dark',u,u+.055,y+.01,y+.076,LOW,LOW+.934)
                box('Dark',u,u+.055,y+.347,y+.42,LOW,LOW+.43)
            box(None,x,x+1.97,y-.024,y+.469,LOW,LOW+.922,True)


def ticket_hall():
    global ZONE
    ZONE='TicketOffice'
    # The old ticket bank sits in the rounded end of the building.
    # The upper gallery projects above the queue. Set the counters back
    # from the first row of seats by over four metres.
    box('Paint',WEST+.18,EAST-.2,33.71,33.93,LOW,LOW+.98,True)
    box('Wood',WEST+.18,EAST-.2,33.69,34.26,LOW+.94,LOW+1.03,True)
    box('Paint',WEST+.18,EAST-.2,33.69,33.97,LOW+2.22,-.25,True)
    box('Jade',WEST+.32,EAST-.31,33.925,34.05,LOW+2.28,LOW+2.91)
    for i in range(5):
        x=CX+(i-2)*1.86
        box('Tile',x-.868,x+.868,33.91,33.971,LOW+.055,LOW+.84)
        box('Jade',x-.94,x-.82,33.67,34.044,LOW+1,LOW+2.264)
        box('Brass',x-.84,x+.91,33.91,33.98,LOW+1.319,LOW+1.369)
        for j in range(-5,6):
            if abs(j)<2: continue
            u=x+j*.153
            bar('Brass',(u,33.954,LOW+1.362),(u,33.954,LOW+2.247),.018,6)
        box('Ink',x-.523,x+.523,32.527,32.71,LOW+1,LOW+1.47)
        box('Wood',x-.452,x+.452,32.11,32.48,LOW+1.01,LOW+1.148)
        box('Lamp',x-.413,x+.413,33.96,34.031,LOW+2.175,LOW+2.226)
    box(None,WEST+.25,EAST-.23,33.72,33.91,LOW+.98,LOW+2.2,True)
    box('Jade',EAST-.375,EAST-.218,33.7,34.044,LOW+1,LOW+2.264)
    for x in (20.739,22.6,24.46,26.318,28.18):
        bar('Brass',(x,34.44,LOW),(x,34.44,LOW+.96),.043)
        bar('Brass',(x,35.91,LOW),(x,35.91,LOW+.96),.043)
        bar('Brass',(x,34.44,LOW+.93),(x,35.91,LOW+.93),.033)
        box(None,x-.047,x+.047,34.4,35.95,LOW,LOW+.97,True)
    # A single cornice and dark tiled foot unify the two entrance elevations.
    for x in (WEST+.233,EAST-.237):
        left=x<CX
        for a,b in ([(34,51.74)] if left else [(34,46.32),(48.82,51.74)]):
            box('Tile',x-.031,x+.031,a,b,LOW+.08,LOW+.91)
            box('Jade',x-.048,x+.048,a,b,LOW+.888,LOW+.956)
            box('Jade',x-.049,x+.049,a,b,LOW,LOW+.141)
        y0,y1=(38.23,40.81) if left else (46.32,48.82)
        z=0 if left else LOW
        for y in (y0,y1):
            box('Jade',x-.255,x+.241,y-.064,y+.063,z,z+2.805)
            box('Brass',x-.281,x+.263,y-.085,y+.084,z+.8,z+.878)
        box('Jade',x-.27,x+.26,y0,y1,z+2.765,z+2.942)
    # Three enamel sailing boards under the gallery.
    for i in range(3):
        y=38.71+3.12*i
        box('Wood',19.839,19.933,y-1.143,y+1.143,LOW+1.226,LOW+2.536)
        box('Dark',19.922,19.952,y-1.065,y+1.065,LOW+1.297,LOW+2.474)
        box('Brass',19.945,19.976,y-1,y+1,LOW+2.046,LOW+2.075)
    # Light housings suspended between the trusses, above the sightline.
    ZONE='Luminaires'
    for x in (21.8,25.9):
        for i in range(4):
            y=35.86+3.48*i
            bar('Dark',(x,y,3.09),(x,y,5.16),.025)
            bar('Jade',(x,y,3.08),(x,y,3.27),.116,12)
            bar('Jade',(x,y,3.021),(x,y,3.098),.357,24)
            bar('Lamp',(x,y,2.938),(x,y,3.024),.221,20)
    # A fan-shaped inlaid compass is the meeting point beneath the clock.
    ZONE='Inlay'
    for i in range(48):
        a,b=i*pi/24,(i+1)*pi/24
        sector('Brass',1.606,1.656,a,b,0,.007)
        sector('Jade',1.66,1.83,a,b,0,.006)
    for i in range(8):
        a=i*pi/4
        length=1.481 if i%2==0 else .948
        pts=[polar(.214,a-pi/4),polar(length,a),polar(.214,a+pi/4)]
        loft('Jade' if i%2 else 'Brass',pts,0,.006)


def export(folder):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder.mkdir(parents=True,exist_ok=True)
    colors=dict(Plaster='e1d8c5',Glass='6799a6',Lamp='fff5d7',Stone='a79d8c',Lime='f0dfbe',Paint='e6d498',Tile='9ac3ba',Terrazzo='d5cbb3',
                Jade='235447',Ink='1a2224',Dark='19312c',Brass='bb8e45',Ceiling='dfd0b3',
                Porcelain='fff3cc',Rose='b34528',Canvas='e5be79',Wood='915530',Collision='7a8890')
    finishes={}
    colors['PlasterTrim']=colors['Plaster']
    for name,hexcode in colors.items():
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
        finishes[name]=mat
    total=0
    for name,(verts,faces) in parts.items():
        # Most of this building is fine washed aggregate, never the coarse rubble finish.
        if name.endswith('_Lime') and name.split('_')[0] in ('Bow','PassengerHall'):
            name=name.replace('_Lime','_PlasterTrim')
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces)
        if mesh.validate(verbose=True):
            raise ValueError('Invalid mesh '+name)
        mesh.update()
        assert min(f.area for f in mesh.polygons)>1e-7,name
        if name!=SOLID:
            uv=mesh.uv_layers.new(name='Surface')
            for poly in mesh.polygons:
                axis=max(range(3),key=lambda a:abs(poly.normal[a]))
                for idx in poly.loop_indices:
                    v=mesh.vertices[mesh.loops[idx].vertex_index].co
                    uv.data[idx].uv=(v[1 if axis==0 else 0],v[1 if axis==2 else 2])
        mesh.materials.append(finishes[name.split('_')[1]])
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        if name==SOLID:
            obj.hide_render=True
            obj.display_type='WIRE'
        total+=len(mesh.loop_triangles)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'JiangwanFerry.blend'))
    bpy.ops.export_scene.fbx(filepath=str(folder/'JiangwanFerry.fbx'),object_types={'MESH'},
                              bake_anim=False,apply_scale_options='FBX_SCALE_UNITS',use_triangles=True)
    print('FERRY_GEOMETRY',len(parts),'meshes',total,'triangles including collision',
          'step',DROP/24,'slope',DROP/40)


if __name__=='__main__':
    approaches()
    stair_and_bow()
    hall()
    ticket_hall()
    export(Path(sys.argv[sys.argv.index('--')+1]))
