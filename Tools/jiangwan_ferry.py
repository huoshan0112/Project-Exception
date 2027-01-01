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
# Four existing households on the east quay. X moves inland between
# successive party walls. Keep shop fittings and collision in agreement.
QUAY_HOMES = ((36.30,37.80,40.95,2,1),(37.42,40.95,44.10,2,2),
              (38.54,44.10,48.004,3,3),(39.65,48.004,51.91,3,4))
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


def tower_mark():
    # Shared print motif only. It assigns no in-world position to the tower.
    yield 'Porcelain',0,[(-.426,0),(.426,0),(.263,.18),(-.263,.18)]
    yield 'Porcelain',0,[(-.248,.181),(.248,.181),(.095,1.229),(-.095,1.229)]
    yield 'Jade',1,[(-.066,.003),(.066,.003),(.016,.99),(-.016,.99)]
    for i in range(30):
        a,b=.713+5.461*i/30,.713+5.461*(i+1)/30
        def loop(t,r):
            return r*cos(t),1.193+r*sin(t)
        yield 'Porcelain',2,[loop(a,.307),loop(a,.493),loop(b,.493),loop(b,.307)]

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
    # Fold the terrace back into the corner shop. This opens a pocket
    # at quay level, far enough from the clock to see its base as well.
    box('Stone',17.6,28.71,13.32,15.26,LOW-.4,0,True)
    loft('Stone',[(17.6,15.26),(25.123,15.26),(23.364,21),(17.6,21)],LOW-.4,0,True)
    loft('Stone',[(25.123,15.26),(28.71,15.26),(28.71,21),(23.364,21)],LOW-.27,LOW,True)
    for p,q in [((17.6,21),(23.364,21)),((23.364,21),(25.123,15.26)),((25.123,15.26),(28.71,15.26))]:
        edge('Plaster',p,q,.162,LOW,-.104,True)
        edge('Stone',p,q,.237,-.179,.021,True)
        edge('Lime',p,q,.19,LOW,LOW+.418)
        edge('Jade',p,q,.182,-.489,-.394)
        # Leave the workshop end open to its new gallery. The low
        # retaining wall carries the full landing below the guard.
        balustrade(p,(27.04,15.26) if q==(28.71,15.26) else q,0,0)
        box('Plaster',p[0]-.115,p[0]+.115,p[1]-.115,p[1]+.115,0,1.127)
        box('Stone',p[0]-.143,p[0]+.143,p[1]-.143,p[1]+.143,1.103,1.189)
    # A cast curb with a drip below the coping and weep holes on the
    # falling side. The top rail follows the level of the terrace.
    # The exposed terrace face below grade used to share the exact
    # y=13.32 plane with the render. Keep the original concrete collision,
    # apply 8 mm of plaster and leave the drip proud of the new face.
    box(None,18.6,28.71,13.32,13.5,-1.02,.135,True)
    box('Plaster',18.6,28.71,13.312,13.5,-1.02,.135)
    box('Plaster',18.59,28.72,13.276,13.532,.097,.163)
    box('Jade',18.618,28.698,13.298,13.328,.048,.081)
    for j in range(1,10):
        x=18.68+.999*j
        box('Plaster',x-.025,x+.025,13.282,13.327,-.081*j,.1)
        box('Plaster',x-.089,x+.089,13.254,13.544,.163,.205)
        if j%2==0:
            box('Dark',x-.306,x-.132,13.299,13.337,-.081,-.016)
    balustrade((18.68,13.45),(28.67,13.45),.13,.13)
    # Old slatted seat facing the wharf. The second, lower seat has no
    # back, so the shop is visible over it. Retain a simple solid for
    # each seat and leave the path between the stone post and the boards.
    for x in (18.22,23.52):
        box(None,x,x+2.34,13.83,14.26,.384,.451,True)
        for j in range(4):
            y=13.83+j*.111
            box('Wood',x,x+2.34,y,y+.097,.392,.451)
        for k in (x+.212,x+2.128):
            box('Plaster',k-.123,k+.123,13.857,14.228,0,.075)
            box('Plaster',k-.079,k+.079,13.898,14.191,.067,.339)
            box('Jade',k-.096,k+.096,13.847,14.249,.326,.393)
            for y in (13.879,14.211):
                bar('Brass',(k,y,.449),(k,y,.456),.015,6)
        if x<20:
            for k in (x+.212,x+2.128):
                bar('Jade',(k,13.912,.258),(k,13.727,.872),.041,6)
            for j in range(3):
                y=13.849-.037*j
                h=.556+.117*j
                box('Wood',x,x+2.34,y,y+.049,h,h+.092)
            box(None,x,x+2.34,13.704,13.89,.36,.886,True)
    ZONE='LowerMarket'
    # Forty metres of falling street, with a flat turning square halfway.
    loft('Stone',[(18.6,8.82),(38.6,8.82),(38.6,13.32),(18.6,13.32)],
         LOW-.44, [0,LOW/2,LOW/2,0], True)
    box('Stone',38.6,43.1,8.82,13.32,LOW-.44,LOW/2,True)
    loft('Stone',[(38.6,13.32),(43.1,13.32),(43.1,33.32),(38.6,33.32)],
         LOW-.44,[LOW/2,LOW/2,LOW,LOW],True)
    box('Plaster',17.59,30.94,7.12,8.82,LOW-.4,5.113,True)
    box('Plaster',30.94,43.1,7.12,8.82,LOW-.4,3.997,True)
    box('Plaster',43.1,46,8.82,21.252,LOW-.4,3.74,True)
    box('Plaster',43.1,46,21.252,38,LOW-.4,.435,True)
    # The freight shed occupies the first 83 cm of this warehouse.
    from jiangwan_sailmaker import BACK
    box('Plaster',BACK,38.6,14.15,21,LOW-.4,4.12,True)
    box('Tile',34.4,38.6,21,33.32,LOW-.4,5.477,True)
    box('Stone',17.6,34.4,21,34,LOW-.27,LOW,True)
    box('Stone',34.4,43.1,33.32,34,LOW-.27,LOW,True)
    box('Stone',EAST,43.1,34,52,LOW-.27,LOW,True)
    box('Stone',15.35,43.1,52,56,LOW-.27,LOW,True)
    for x,a,b,levels,_ in QUAY_HOMES:
        assert 43.1-x>=3.44
        box(None,x,43.1,a,b,LOW-.27,
            2.564 if levels==2 else 5.421,True)
    box('Lime',43.05,43.47,37.75,56,LOW-.27,LOW+1.17,True)
    box('Lime',15.13,15.46,52,56,LOW-.27,LOW+1.17,True)
    box('Stone',15.35,43.1,55.65,56,LOW,LOW+.31,True)
    balustrade((15.4,55.8),(43.12,55.8),LOW+.25,LOW+.25)
    # Lofts facing the terrace turn onto the inclined street. Keep the
    # face coordinates local so the downhill lintels all remain level.
    ZONE='Incline'
    def frontage(x,y,z,dx,dy,half,style,loft_floor=False):
        def pos(u,d,h):
            return x+u*dx-d*dy,y+u*dy+d*dx,z+h
        def panel(mat,l,r,a,b,h,k,solid=False):
            p,q=pos(l,a,h),pos(r,b,k)
            box(mat,min(p[0],q[0]),max(p[0],q[0]),min(p[1],q[1]),max(p[1],q[1]),p[2],q[2],solid)
        def tube(mat,p,q,rad):
            bar(mat,pos(*p),pos(*q),rad,6)
        s=half-.156
        timber=('Wood','Dark','Jade','Rose')[style%4]
        # Raised stone landing absorbs the gradient under each threshold.
        panel('Stone',-half,half,.003,.31,-.382,.209)
        # Door, sill and plinth are one obstruction. A steerable capsule
        # must not be able to balance on the 12 cm lip above a steep grade.
        panel(None,-half,half,-.021,.316,-.382,2.514,True)
        panel('Tile',-half,half,.009,.075,.199,.783)
        panel('Plaster',-half,half,-.019,.091,.771,2.93)
        panel(timber,-s,s,.091,.116,.207,2.684)
        panel('Ink',-s+.076,s-.076,.115,.139,.261,2.623)
        if style%3!=1:
            for j in range(4):
                a=-s+.085+(2*s-.166)*j/4
                put('Incline_Glass',[pos(a,.159,1.046),pos(a+(2*s-.166)/4,.159,1.046),
                                      pos(a+(2*s-.166)/4,.159,2.596),pos(a,.159,2.596)],[(3,2,1,0)])
        if style%3==0:
            # Timber folding screens and an openwork transom.
            for j in range(6):
                a=-s+j*2*s/6
                panel('Wood',a+.021,a+s/3-.013,.136,.171,.244,1.079)
                panel(timber,a,a+.055,.13,.192,.267,2.646)
                panel('Brass',a+.072,a+.131,.173,.202,.812,.893)
            panel(timber,-s,s,.146,.179,2.134,2.211)
        elif style%3==1:
            # One reinforced loading door replaces two shop windows.
            for j in range(12):
                a=-s+j*s/6
                panel('Jade',a,a+s/6-.019,.14,.166,.245,2.147)
            for h in (.328,1.615,2.079):
                panel('Dark',-s,s,.165,.206,h,h+.079)
            for u in (-.076,.076):
                tube('Brass',(u,.236,.91),(u,.236,1.23),.021)
                for h in (.916,1.22):
                    tube('Dark',(u,.155,h),(u,.24,h),.023)
            for j in range(7):
                u=(j-3)*s*.28
                panel(timber,u-.024,u+.024,.14,.166,2.11,2.642)
        else:
            panel('Wood',-s,s,.134,.19,.225,1.018)
            panel('Stone',-s-.03,s+.035,.111,.326,.943,1.044)
            for j in range(5):
                a=-s+.091+j*(2*s-.21)/4
                panel(timber,a,a+.059,.127,.195,1.026,2.669)
            panel(timber,-s,s,.133,.186,2.057,2.124)
            for j in range(9):
                a=-s+.262+j*(2*s-.644)/9
                h=1.15+(j*j+style)%5*.038
                tint=('Canvas','Rose','Wood','Porcelain')[(j*j+j//3+style)%4]
                if (j+style)%3==0:
                    panel('Wood',a-.083,a+.081,.17,.302,1.044,1.187)
                    panel('Canvas',a-.049,a+.047,.302,.309,1.056,1.154)
                else:
                    tube(tint,(a,.24,1.044),(a,.24,h),.068)
                    tube('Dark',(a,.24,h),(a,.24,h+.027),.056)
                    tube('Porcelain',(a,.24,1.074),(a,.24,1.127),.071)
            # A hanging scale with twin straps, a deep pan and a brass dial.
            u=.57 if style%2 else -.724
            tube('Dark',(u,.398,2.184),(u,.113,2.184),.024)
            tube('Brass',(u,.376,1.997),(u,.376,2.181),.013)
            tube('Brass',(u,.33,1.859),(u,.446,1.859),.149)
            tube('Porcelain',(u,.445,1.859),(u,.456,1.859),.124)
            tube('Dark',(u,.464,1.859),(u+.056,.464,1.931),.009)
            for i in (-1,1):
                tube('Dark',(u,.373,1.73),(u+i*.135,.373,1.464),.009)
            tube('Brass',(u,.373,1.427),(u,.373,1.474),.151)
            panel(None,u-.158,u+.158,.312,.533,1.41,2.231,True)
        for d in (-half+.08,half-.077):
            panel('Plaster',d-.065,d+.065,.066,.21,.183,2.971)
            panel('Stone',d-.074,d+.079,.147,.224,.22,.669)
        panel('Plaster',-half,half,-.044,.61,2.945,3.074)
        panel(timber,-s,s,.172,.252,2.668,2.95)
        tube('Brass',(-s,.266,2.729),(s,.266,2.729),.015)
        if style%2==0:
            for a in (-s+.11,s-.11):
                tube('Dark',(a,.148,2.25),(a,.933,2.717),.02)
            for i in range(9):
                u=-s+i*2*s/9
                p=[pos(u,.113,3.036),pos(u+2*s/9,.113,3.036),
                   pos(u+2*s/9,1.047,2.714),pos(u,1.047,2.714)]
                m=timber if i%2 else 'Canvas'
                put(ZONE+'_'+m,p+[(a,b,c-.016) for a,b,c in p],[(0,1,2,3),(7,6,5,4)])
                panel(m,u,u+2*s/9,1.025,1.055,2.574,2.715)
        if loft_floor:
            panel('Plaster',-half,half,-.023,.086,3.067,5.564)
            panel('Plaster',-half,half,-.087,.408,5.519,5.697)
            panel('Stone',-s,s,.067,.396,3.516,3.617)
            panel('Dark',-s+.131,s-.132,.081,.142,3.606,5.154)
            put('Incline_Glass',[pos(-s+.14,.146,3.616),pos(s-.14,.146,3.616),
                                  pos(s-.14,.146,5.14),pos(-s+.14,.146,5.14)],[(3,2,1,0)])
            for j in range(5):
                u=(j-2)*(s-.184)*.5
                panel(timber,u-.031,u+.031,.135,.178,3.609,5.193)
            panel(timber,-s+.123,s-.132,.149,.19,4.663,4.726)
            if style%2:
                for a in (-1,1):
                    u=a*(s-.284)
                    for j in range(7):
                        h=3.692+j*.18
                        panel('Jade',u-.213,u+.213,.174,.281,h,h+.128)
            else:
                for j in range(9):
                    u=-s+j*s/4
                    tube('Dark',(u,.334,3.604),(u,.334,4.064),.017)
                tube('Dark',(-s,.334,4.049),(s,.334,4.049),.032)
        if style%2==1:
            tube('Jade',(-s-.054,.271,.136),(-s-.054,.271,5.58 if loft_floor else 3.037),.053)
    for j in range(3):
        x=30.358+j*3.296
        frontage(x,21,LOW,1,0,1.64,j+3,True)
    for j in range(2):
        frontage(15.35,14.14+j*4.9,0,0,-1,2.424,2-j,True)
        frontage(38.6,15.24+j*3.84,-1.68-(1.92+j*3.84)*.084,0,-1,1.914,j+3,True)
    # The party wall drops to the old quay, underneath the raised shop.
    box('Tile',28.559,28.711,15.29,20.996,LOW,-.136,True)
    for j in range(5):
        u=15.612+j*1.187
        box('Plaster',28.426,28.619,u-.111,u+.111,LOW,0,True)
        for h in (LOW+.155,-.452):
            box('Stone',28.419,28.593,u-.137,u+.137,h,h+.211)
    for j in range(6):
        x=20.689+j*4.099
        z=max(LOW/2,LOW*(x-18.6)/40)
        frontage(x,8.82,z,1,0,2.047,(2*j+1)%5,True)
    # The high industrial side drops to a low workshop roof towards the bend.
    for j in range(7):
        y=10.887+j*4.144
        z=LOW*.5 if j==0 else max(LOW,LOW*.5-(y-13.32)*.084)
        frontage(43.1,y,z,0,1,2.067,j+1,j<3)
        if j==0:
            # The painted lintel of the old freight entrance frames the bend.
            panel_y=y-1.657
            box('Rose',42.763,42.951,panel_y,panel_y+3.314,z+2.492,z+2.966)
            box('Brass',42.757,42.786,panel_y+.055,panel_y+3.259,z+2.516,z+2.547)
            for edge_y in (y-1.46,y+1.46):
                bar('Dark',(42.854,edge_y,z+3.015),(42.4,edge_y,z+3.014),.025)
                bar('Jade',(42.429,edge_y,z+2.88),(42.429,edge_y,z+3.012),.139)
                bar('Lamp',(42.429,edge_y,z+2.83),(42.429,edge_y,z+2.886),.113)
    for j in range(3):
        y=23.05+j*4.1
        frontage(38.6,y,LOW*.5-(y-13.32)*.084,0,-1,2.044,j+1,True)


fig_uv=defaultdict(list)
fig_tint=defaultdict(list)

def fig_growth(rng):
    """Shared branching and leaf topology for street and ferry trees."""
    from mathutils import Vector
    def branch(points,radii,sides):
        # Ring orientation is transported along the branch. An irregular
        # section and a swollen collar keep the forks from reading as pipes.
        last=None
        verts=[]
        faces=[]
        for i,p in enumerate(points):
            t=(points[min(len(points)-1,i+1)]-points[max(0,i-1)]).normalized()
            u=t.orthogonal().normalized() if last is None else (last-t*last.dot(t)).normalized()
            v=t.cross(u)
            last=u
            for j in range(sides):
                a=2*pi*j/sides
                r=radii[i]*(1+.079*cos(5*a+i*.28)+.045*sin(3*a))
                verts.append(tuple(p+r*(u*cos(a)+v*sin(a))))
                if i:
                    k=i*sides+j
                    b=i*sides+(j+1)%sides
                    faces.append((k-sides,b-sides,b,k))
        put('Fig_Bark',verts,faces)
        along=0
        # Unwrap a complete ring per segment. Seams are placed in UV space
        # only so the vertex normals remain continuous around each branch.
        for i in range(1,len(points)):
            end=along+(points[i]-points[i-1]).length
            for j in range(sides):
                for k,y in ((j,along),(j+1,along),(j+1,end),(j,end)):
                    fig_uv['Fig_Bark'].append((k/sides,y))
            along=end
    def spray(start,azimuth,count,low=False,compact=False):
        # One terminal extension with two alternating ranks of folded,
        # pointed leaves. Store the midrib coordinate for the game shader.
        shoot=Vector((cos(azimuth),sin(azimuth),rng.uniform(-.75,.25)))*.27
        bud=start+shoot
        branch([start,bud],[.007,.003],3 if compact else 4)
        tone=rng.uniform(.66,1.13)
        for j in range(count):
            t=(j+.5)/count
            p=start+shoot*t
            a=azimuth+(-1 if j%2 else 1)*rng.uniform(.92,1.67)*(1-.49*t)
            direction=Vector((cos(a),sin(a),rng.uniform(-1.46,.197) if low else rng.uniform(-1.14,.56))).normalized()
            across=Vector((-sin(a),cos(a),rng.uniform(-.545,.545))).normalized()
            length=rng.uniform(.182,.31) if low else rng.uniform(.224,.39)
            w=across*length*rng.uniform(.212,.298)
            axis=direction*length
            bow=Vector((0,0,length*.134))
            shoulder=p+.34*axis+.77*bow
            waist=p+.702*axis+.63*bow
            tip=p+axis-.43*bow
            if compact:
                # High foliage uses one folded midrib. Retain the second
                # pair of curved shoulders for sprays above the lower lane.
                centre=p+.483*axis+.86*bow
                points=[p,centre-w,centre+bow*.41,centre+w,tip]
                coords=[(.5,0),(0,.48),(.5,.48),(1,.48),(.5,1)]
                faces=[(0,1,2),(0,2,3),(1,4,2),(2,4,3)]
            else:
                points=[p,shoulder-w,shoulder+bow*.43,shoulder+w,
                        waist-.79*w,waist+bow*.36,waist+.79*w,tip]
                coords=[(.5,0),(0,.34),(.5,.34),(1,.34),(.105,.7),(.5,.7),(.895,.7),(.5,1)]
                faces=[(0,1,2),(0,2,3),(1,4,5),(1,5,2),(2,5,6),(2,6,3),(4,7,5),(5,7,6)]
            put('Fig_Leaf',[tuple(q) for q in points],faces)
            young=rng.random()<.17
            base=(.208,.287,.047) if young else (.081,.169,.037)
            value=tone*rng.uniform(.75,1.26)
            for u,v in coords:
                fig_uv['Fig_Leaf'].append((u,v))
                fig_tint['Fig_Leaf'].append(tuple(c*value*(.64+.42*v) for c in base)+(1,))
    return branch,spray


# The upper fig predates the paving. Its repaired oval border stops just
# short of the retaining wall. The lower root has only a partial apron.
# Coordinates are shared with the ground chart and stay on the right level.
FIG_BEDS=((19.545,19.978,1.184,.846,0,21),(24.667,20.342,.823,.693,LOW,17))


def set_fig_beds():
    import random
    global ZONE
    previous=ZONE
    rng=random.Random(1838)
    for index,(x,y,w,d,z,count) in enumerate(FIG_BEDS):
        ZONE='LowerMarket' if index else 'HighStreet'
        # Broken segments at the base of the root. Each stone is less
        # than 32 mm proud. Keep the play collision at street grade.
        def at(a,r):
            p=x+r*w*cos(a),y+r*d*sin(a)
            if index:assert p[0] > 25.123-(p[1]-15.26)*1.759/5.74+.135
            else:assert p[1]<20.857
            return p
        for i in range(count):
            if i in ((3,4,8,9,10,11,16) if index else (2,14)):continue
            a=(i+.027)*2*pi/count
            b=(i+.978)*2*pi/count
            r=.799+rng.uniform(-.034,.024)
            q=1+rng.uniform(-.015,.008)
            h=z+rng.uniform(.014,.031)
            shape=[at(a,r),at(a,q),at(b,q),at(b,r)]
            loft('Stone',shape,z-.014,h-.007)
            loft('Stone',[at(a+.003,r+.009),at(a+.003,q-.011),at(b-.003,q-.011),
                          at(b-.003,r+.009)],h-.009,[h-.003,h,h-.002,h-.001])
        def leaf(x,y,h,a,l,width,lift,col):
            def tip(u,v,dz):
                return (x+u*l*cos(a)-v*width*sin(a),y+u*l*sin(a)+v*width*cos(a),h+dz)
            if lift>.06:
                vs=[tip(0,0,0),tip(.494,-1,lift*.684),tip(.534,0,lift*.803),
                    tip(.482,1,lift*.734),tip(1,0,lift*.663)]
                icoords=((.5,0),(0,.43),(.5,.43),(1,.43),(.5,1))
                faces=[(0,1,2),(0,2,3),(1,4,2),(2,4,3)]
            else:
                # Curled oval leaves collect by the stone edge, with a
                # shorter petiole and a tip that bends away from the paving.
                bend=rng.uniform(-.39,.44)
                vs=[tip(0,0,0)]
                icoords=[(.5,0)]
                faces=[(0,1,2),(0,2,3)]
                for j,(t,rise,spread) in enumerate(((.211,.45,.723),(.518,.114,1),(.805,.32,.572))):
                    for k in (-1,0,1):
                        vs.append(tip(t,k*spread+bend*t**2,(rise+.309*abs(k))*lift))
                        icoords.append((.5+k*.5*spread,t))
                    if j:
                        for q in (1,2):
                            i=(j-1)*3+q
                            faces.extend([(i,i+3,i+1),(i+1,i+3,i+4)])
                vs.append(tip(1,bend*1.54,lift))
                icoords.append((.5,1))
                faces.extend(((7,10,8),(8,10,9)))
            put('Fig_Leaf',vs,faces)
            for u,v in icoords:
                fig_uv['Fig_Leaf'].append((u,v))
                fig_tint['Fig_Leaf'].append(tuple(c*(.391+.76*v) for c in col)+(1,))
        for i in range(12 if not index else 8):
            a=rng.choice((.21,2.645,4.33,5.84) if not index else (1.49,1.54,3.68,4.312)) + rng.uniform(-.43,.46)
            u,v=at(a,rng.uniform(.583,.746))
            for k in range(rng.randrange(5,12)):
                height=rng.uniform(.069,.291)
                leaf(u,v,z+.004,k*2.4+.81*i,rng.uniform(.104,.251),height*.069,height,
                     rng.choice(((.091,.143,.019),(.16,.21,.035),(.208,.262,.047))))
        for i in range(9 if not index else 5):
            a=rng.uniform(0,2*pi)
            radius=rng.uniform(1.061,1.491 if index else 1.996)
            for j in range(1 if i%3==0 else 4):
                u=x+radius*w*cos(a)+rng.uniform(-.18,.18)
                v=y+radius*d*sin(a)+rng.uniform(-.22,.22)
                if not index and v>20.686:continue
                if index and u < 25.123-(v-15.26)*1.759/5.74+.277:continue
                if ((u-x)/w)**2+((v-y)/d)**2<1.207:continue
                leaf(u,v,z+.003,rng.uniform(-pi,pi),rng.uniform(.085,.172),rng.uniform(.019,.033),
                     rng.uniform(.008,.034),rng.choice(((.258,.098,.014),(.161,.108,.039),
                                  (.293,.239,.033),(.101,.134,.024))))
    ZONE=previous
    print('Two fig soil beds, no new collision',flush=True)


def forecourt_fig():
    """One mature tree rooted in the old wall above the lower turning."""
    import random
    from mathutils import Vector
    global ZONE
    ZONE='Fig'
    rng=random.Random(604)
    origin=Vector((19.58,20.117,0))
    branch,spray=fig_growth(rng)
    # The old trunk leans into the upper square. A second rooted limb
    # carries the riverward crown. Keep both existing footprints fixed.
    bend=origin+Vector((-.626,.315,3.684))
    branch([origin-Vector((0,0,.108)),origin+Vector((-.047,.026,.466)),origin+Vector((.065,.084,1.155)),
            origin+Vector((-.137,.184,2.208)),bend,
            bend+Vector((-.286,.42,1.314)),bend+Vector((-.765,.08,2.32))],
           [.57,.433,.367,.337,.361,.239,.044],14)
    for j in range(11):
        a=j*2.4
        ray=Vector((cos(a),sin(a),0))
        along=Vector((-ray.y,ray.x,0))
        reach=.823+.177*cos(a*2)-max(0,ray.y)*.052
        turn=.118*cos(6.217*a)
        # Buttressed flutes taper and turn before diving into the soil.
        tip=origin+reach*ray+turn*along
        collar=origin+.626*reach*ray+.077*along+Vector((0,0,.166+.077*sin(2.71*j)))
        branch([tip-Vector((0,0,.072)),tip.lerp(collar,.321)+Vector((0,0,.023)),collar,
                origin+.394*ray+Vector((-.023,.029,.547)),
                origin+.314*ray+Vector((.06,.086,1.225)),
                origin+Vector((-.142,.184,2.212))+ray*.288,bend+ray*.304],
               [.017,.073,.133+.038*sin(1.59*j),.16,.117,.054,.032],7)
        if j%3:
            branch([collar,collar.lerp(tip,.529)-along*.142,tip-along*.139-Vector((0,0,.031))],
                   [.073,.046,.009],5)
    box(None,18.965,20.187,19.54,20.701,0,3.91,True)
    # Broadest growth follows the open sky along the lane. On the west,
    # leave a clear gap from the occupied upper storeys of the shops.
    for j in range(14):
        ang=j*2.39+.21
        ray=Vector((cos(ang),sin(ang),0))
        length=rng.uniform(1.43,2.78)
        v=rng.uniform(.65,2.029)+max(0,ray.x)*1.146
        tip=bend+ray*length+Vector((0,0,v))
        tip.x=max(16.988,tip.x)
        elbow=bend.lerp(tip,.46)+Vector((-.261,.186,v*.276))
        collar=(bend+Vector((-.286,.42,1.314))*((j%4)*.187)
                if j%3 else bend+Vector((.375,.147,.737))*.792)
        branch([collar,elbow,tip],[.131+.012*(j%4),.089,.031],8)
        for k in range(5):
            t=ang+1.79*k
            end=tip+Vector((.793*cos(t),.915*sin(t),rng.uniform(-.134,1.07)))
            end.x=max(16.861,end.x)
            mid=elbow.lerp(end,.734)+Vector((0,0,.203))
            fork=elbow.lerp(tip,.52)
            branch([fork,mid,end],[.063,.044,.01],6)
            if k==2:
                for m in range(3):
                    p=mid+Vector((.057*m,0,0))
                    drop=rng.uniform(.524,1.65)
                    if p.x>19.42:drop=min(drop,max(.25,p.z-4.99))
                    branch([p,p+Vector((.021,.053,-drop*.55)),p+Vector((.05,.026,-drop))],
                           [.018,.011,.004],4)
            for group in range(7):
                a=group*2.4+ang
                twig=end+Vector((.308*cos(a),.324*sin(a),rng.uniform(-.21,.315)))
                branch([end,twig],[.011,.006],3)
                spray(twig,a,7,compact=True)
    # Forks grow up out of the main trunk before spanning the old wall.
    # The chord above the forecourt is bowed, with a second crown over
    # the root rather than a straight limb running across the transom.
    join=Vector((23.764,20.942,4.514))
    branch([bend,Vector((19.329,20.579,4.421)),Vector((19.91,20.613,5.046)),
            Vector((20.891,20.93,5.359)),Vector((21.866,21.334,5.298)),
            Vector((22.724,21.168,4.928)),join,Vector((24.227,21.67,4.389)),
            Vector((24.706,21.963,4.206)),Vector((25.355,22.328,4.419)),
            Vector((26.628,22.702,4.735)),Vector((27.18,22.86,4.942))],
           [.287,.246,.216,.19,.211,.225,.304,.219,.154,.112,.085,.028],13)
    branch([join,Vector((23.51,21.978,4.711)),Vector((22.941,22.483,5.214)),
            Vector((22.611,22.803,5.436))],[.197,.161,.103,.025],10)
    # A thick centre with independent winding flutes, never a solid wall
    # of identical vertical hanging roots.
    def core(t):
        # The root stays on the low side of the parapet and outside
        # the flower ledge. It turns back into the parent fork above eye level.
        reach=.53+.291*t-.821*max(0,(t-.754)/.246)**1.36
        return Vector((24.025+.174*sin(6.1*t)-.218*t+reach,
                       20.31+.093*sin(8*t)+.522*t,LOW-.032+t*(4.545-LOW)))
    branch([core(i/12) for i in range(13)],
           [.271,.198,.169,.165,.161,.142,.146,.133,.154,.146,.18,.219,.243],11)
    for j in range(13):
        a=2*pi*j/13
        chain=[]
        radii=[]
        width=rng.uniform(.032,.082)
        for k in range(16):
            t=k/15
            phi=a+.47*sin(7*t+a)+.56*t
            flare=(1-t)**10
            span=.191+.056*cos(t*15+a)+.271*flare+.063*t**5
            chain.append(core(t)+Vector((span*cos(phi),span*sin(phi),0)))
            radii.append(width*(.94+.129*cos(t*9)+.62*flare+.32*t**6))
        # Split the last span into a bent foot. End the open ring below
        # grade so the viewer never sees a tubular cut edge.
        toe=chain[0]
        side=Vector((-sin(a),cos(a),0))
        reach=Vector((cos(a)*.144,sin(a)*.111,0))
        mid=toe+side*(.074*sin(1.2*j))+Vector((0,0,.098+.054*cos(3*j)))
        chain[0]=toe+reach-Vector((0,0,.049))
        radii[0]=.011
        chain.insert(1,mid)
        radii.insert(1,width*1.493)
        branch(chain,radii,6)
        if j%3==1:
            branch([mid,mid.lerp(chain[0],.424)+side*.134,chain[0]+side*.212],[width*.811,.037,.009],5)
    box(None,24.058,25.021,19.987,20.966,LOW,2.49,True)
    for j in range(8):
        # A second strand takes an independent path into the old masonry.
        x=rng.uniform(.096,.238)
        phase=rng.uniform(0,2*pi)
        branch([core(k/12)+Vector((.117*cos(phase+k*.36),x+.124*sin(phase+k*.51),0))
                for k in range(13)],[.047,.064,.049,.048,.036,.032,.029,.03,.041,.047,.059,.061,.073],6)
    # A few slim aerial roots have yet to fuse. Leave daylight between
    # them; the little tendrils end at different heights above the paving.
    for n in range(7):
        reach=.324+.068*n
        a=1.7*n
        for m in range(2):
            pts=[]
            for k in range(10):
                t=k/9
                right=reach*sin(pi*t)**.8*min(1,.24+t*t*2.6)
                pts.append(core(t)+Vector((right*.94+.04*cos(9*t+a)+.041*m,
                                            right*.541+.108+.062*m+.035*cos(7*t+a),0)))
            branch(pts,[.061,.058,.041,.039,.037,.031,.029,.026,.03,.046] if m==0 else
                       [.027,.024,.021,.017,.016,.016,.014,.011,.019,.023],5)
    for j in range(19):
        a=j*2.399
        anchor=join.lerp(Vector((24.227,21.67,4.389)),rng.uniform(.42,.88))
        anchor+=Vector((rng.uniform(-.03,.03),0,-.069))
        last=rng.uniform(.489,2.557)
        for count in range(rng.randint(2,4)):
            p=anchor+Vector((.04*count,0,0))
            d=last*rng.uniform(.66,1.24)
            branch([p,p+Vector((.039*cos(a),.038*sin(a),-d*.34)),
                    p+Vector((.043*sin(a),.015,-d*.68)),
                    p+Vector((.023,-.017,-d))],[.019,.015,.009,.003],4)
    # Spur, tip of the spur, reach and number of sprays. Keep a gap above
    # the curved transom, between two distinct lobes of the crown.
    for start,tip,reach,count in [
        ((20.891,20.93,5.359),(20.746,21.304,6.661),1.16,13),
        ((21.866,21.334,5.298),(21.206,22.731,6.323),.97,13),
        ((22.941,22.483,5.214),(21.886,22.803,5.991),.88,12),
        ((22.724,21.168,4.928),(22.596,20.516,5.837),.94,12),
        ((23.51,21.978,4.711),(23.774,22.396,6.172),1.03,13),
        ((24.227,21.67,4.389),(24.881,22.194,3.685),.77,11),
        ((24.706,21.963,4.206),(24.962,21.826,4.921),1.11,13),
        ((25.355,22.328,4.419),(25.769,22.084,5.074),1.2,11),
        ((26.628,22.702,4.735),(27.18,22.86,5.082),1.053,12),
        ((26.628,22.702,4.735),(28.216,22.776,3.885),1.034,12),
        ((27.18,22.86,4.942),(27.672,23.192,3.994),.912,12)]:
        start=Vector(start)
        tip=Vector(tip)
        branch([start,start.lerp(tip,.55)+Vector((0,.081,.127)),tip],[.073,.048,.023],6)
        for j in range(count):
            a=j*2.4
            side=Vector((cos(a),sin(a),rng.uniform(-.82,.44)))
            end=tip+side*reach*rng.uniform(.51,1)
            elbow=tip.lerp(end,.638)+Vector((0,0,.108))
            branch([tip,elbow,end],[.026,.014,.006],4)
            for m in (-1,1):
                base=elbow.lerp(end,.44+.31*m)
                spray(base,a+.94*m,7,True,compact=tip.z>4.72)
    # Old prop roots carry their own upright leaders. Spread their weight
    # across the outside of the fork. The low air below the runner stays open.
    for start,knee,fan in [
        ((21.866,21.334,5.298),(22.115,20.941,6.234),(22.774,20.537,6.924)),
        ((23.764,20.942,4.514),(24.13,20.66,5.877),(24.203,20.856,7.132)),
        ((24.706,21.963,4.206),(25.281,21.811,5.187),(25.461,21.907,6.159)),
        ((25.355,22.328,4.419),(26.454,21.492,5.549),(27.144,21.181,5.814))]:
        knee,fan=Vector(knee),Vector(fan)
        branch([Vector(start),knee,fan],[.162,.093,.031],8)
        for j in range(6):
            a=2.4*j+rng.uniform(-.32,.32)
            p=knee.lerp(fan,.14+.157*j)
            q=p+Vector((cos(a)*1.082,sin(a)*1.23,rng.uniform(-.12,.743)))
            branch([p,p.lerp(q,.558)+Vector((0,0,.176)),q],[.051,.038,.009],5)
            for k in range(5):
                t=2.4*k+a
                bud=q+Vector((.263*cos(t),.247*sin(t),rng.uniform(-.194,.264)))
                branch([q,bud],[.014,.006],3)
                spray(bud,t,7,compact=True)

def clock_clearance():
    """Keep the dial legible from both street levels, at walking eye height."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    trees=[BVHTree.FromPolygons(*parts[name]) for name in ('Fig_Bark','Fig_Leaf')]
    for zone,x,y,z in [('approach',16.44,7.95,1.62),('fork',16.47,11.08,1.62),
                       ('terrace',22.65,18.94,1.62),('square',27.277,17.142,LOW+1.62),
                       ('street',27.412,21.587,LOW+1.62)]:
        hidden=0
        total=0
        for dx in [-.08,0,.08]:
            eye=Vector((x+dx,y,z))
            for row in range(-10,11):
                for col in range(-10,11):
                    if row*row+col*col>100:continue
                    ray=Vector((CX+.118*col,CY-5.36,RIDGE+.118*row))-eye
                    total+=1
                    if any(tree.ray_cast(eye,ray.normalized(),ray.length)[0] is not None for tree in trees):
                        hidden+=1
        print('Fig clearance',zone,hidden,total,flush=True)
        assert hidden==0,zone

def arcade_return():
    global ZONE
    ZONE='PierTenancies'
    # A deep-set row on the raised embankment, an inhabited wall facing
    # it at quay level and workshops to the rear. Keep their floor datums
    # independent. Project only roofs and balconies over the walking lane.
    def bay(x,v,base,s,half,style,levels):
        def slab(mat,lo,hi,u,w,z,h):
            a,b=x+lo*s,x+hi*s
            box(mat,min(a,b),max(a,b),v+u,v+w,base+z,base+h)
        def rod(mat,d,a,b,h,k,r):
            bar(mat,(x+s*d,v+a,base+h),(x+s*d,v+b,base+k),r)
        def cover(y,h,w,depth,tint):
            # Folded canvas, two side stays and a scalloped edge.
            for i in range(11):
                a=y-w+i*(w*2)/11
                b=a+w*2/11
                m=tint if i%2==0 else 'Canvas'
                u=x+s*.081
                t=x+s*depth
                points=[(u,v+a,base+h),(t,v+a,base+h-.329),
                        (t,v+b,base+h-.329),(u,v+b,base+h)]
                # A single sloped sheet has a separate underside.
                gkey=ZONE+'_'+m
                gfaces=[(0,1,2,3)] if s>0 else [(3,2,1,0)]
                gpts=points+[(p,q,z-.017) for p,q,z in points]
                put(gkey,gpts,gfaces+[tuple(j+4 for j in reversed(gfaces[0]))])
                slab(m,depth-.02,depth+.016,a,b,h-.473,h-.33)
                verts=[(t+.017*s,v+a,base+h-.468),(t+.017*s,v+b,base+h-.468)]
                for j in range(1,6):
                    verts.append((t+.017*s,v+b-(b-a)*j/6,base+h-.468-.069*sin(j*pi/6)))
                put(gkey,verts,[tuple(reversed(range(7))) if s>0 else tuple(range(7))])
            for t in (y-w+.09,y+w-.09):
                bar('Dark',(x+s*.038,v+t,base+h-.843),(x+s*depth,v+t,base+h-.367),.018)
            rod('Brass',depth-.042,y-w,y+w,h-.381,h-.381,.019)
        color=('Jade','Rose','Wood','Jade')[style%4]
        slab('Plaster',-.031,.028,-half,half,0,levels*2.824+.291)
        slab('Tile',.018,.052,-half,half,0,.749)
        slab('Jade',.038,.071,-half,half,.747,.823)
        slab('Wood',.018,.081,-half+.102,half-.09,.055,2.557)
        slab('Ink',.079,.094,-half+.183,half-.171,.147,2.452)
        # Different frontage rhythms for a repair shutter, louvred door
        # and a glazed shopfront. Brass letter strip sits above the opening.
        if style%3==1:
            for j in range(16):
                h=.129+.139*j
                slab('Jade',.095,.146,-half+.157,half-.156,h,h+.125)
        else:
            slab('Wood',.097,.134,-half+.142,half-.132,.114,.847)
            for i in range(7):
                u=(i-3)*(half-.17)/3
                slab(color,.094,.152,u-.034,u+.034,.12,2.481)
            slab(color,.106,.169,-half+.151,half-.148,.77,.889)
            slab(color,.104,.144,-half+.151,half-.148,2.086,2.162)
            for i in range(4):
                u=-half+.28+i*.193
                slab('Canvas' if i%3 else 'Rose',.097,.103,u,u+.151,.96,1.108+i*.034)
            rod('Brass',.172,.173,.173,.923,1.184,.019)
        slab(color,.055,.171,-half+.064,half-.079,2.46,2.906)
        slab('Brass',.168,.181,-half+.097,half-.118,2.492,2.516)
        if style%4!=2:cover(0,2.998,half-.035,1.183,color)
        else:
            slab('Plaster',-.03,.874,-half,half,2.89,3.091)
            slab('Lamp',.559,.643,-.39,.39,2.813,2.896)
        for k in range(1,levels):
            y=2.84*k+.719
            # Alternate an enclosed verandah and a narrow iron balcony.
            shade=('Dark','Jade','Wood')[(style+k)%3]
            u=.22 if style%2 else -.134
            for j in (-1,1):
                a=u+j*.571
                slab('Jade',.031,.097,a-.556,a+.556,y,y+1.816)
                slab('Ink' if (k+j+style)%6 else 'Canvas',.092,.119,a-.49,a+.49,y+.059,y+1.742)
                slab(shade,.116,.164,a-.024,a+.024,y+.047,y+1.759)
                slab(shade,.114,.157,a-.499,a+.497,y+1.102,y+1.164)
                if (style+k)%4==0:
                    for n in range(9):
                        z=y+.134+n*.179
                        slab('Jade',.163,.227,a-.537,a+.537,z,z+.105)
            slab('Plaster',-.033,.284,u-1.209,u+1.202,y-.103,y+.039)
            if (k+style)%3!=0:
                depth=.697 if (k+style)%2 else .492
                slab('Plaster',-.031,depth,-half+.06,half-.107,y-.549,y-.394)
                for a in (-half+.091,half-.139):
                    slab('Jade',.023,depth,a-.031,a+.031,y+.458,y+.52)
                for j in range(11):
                    a=-half+.092+(2*half-.231)*j/10
                    rod('Dark',depth-.043,a,a,y-.412,y+.506,.021)
                for h in (y-.079,y+.481):
                    rod('Jade',depth-.043,-half+.091,half-.138,h,h,.032)
                if (style+k)%2:
                    rod('Dark',depth-.105,-half+.097,half-.147,y+1.154,y+1.154,.013)
                    for j in range(3):
                        a=-1.09+j*.638
                        slab(('Canvas','Rose','Tile')[j],depth-.124,depth-.083,a,a+.382,y+.533-.105*j,y+1.162)
                else:
                    for j in range(2):
                        a=-.82+j*.55
                        slab('Rose',depth-.284,depth-.072,a,a+.216,y-.391,y-.173)
                        for k2 in range(5):
                            z=.023*(k2%3)
                            bar('Jade',(x+s*(depth-.167),v+a+.112,base+y-.184),
                                 (x+s*(depth-.116),v+a-.064+k2*.083,base+y+.101+z),.043,6)
            if (style+k)%3==0:cover(u,y+1.953,1.235,.803,'Jade')
            else:slab('Plaster',-.028,.476,u-1.253,u+1.248,y+1.797,y+1.926)
        for h in (levels*2.82+.209,levels*2.82+.43):
            slab('Plaster',-.216,.338,-half,half,h,h+.146)
        for d in (-half+.031,half-.031):
            slab('Plaster',.014,.145,d-.043,d+.043,0,levels*2.82+.368)
        if style%2==0:
            u=half-.113
            rod('Jade',.199,u,u,.172,levels*2.82+.381,.053)
            for j in range(4):
                slab('Dark',.121,.253,u-.068,u+.068,.524+j*1.91,.572+j*1.91)
    for j in range(3):
        bay(15.35,23.25+j*3.5,0,1,1.75,j,3)
        bay(34.4,23.05+j*4.1,LOW,-1,2.05,j+2,3)
    for j in range(4):
        bay(15.35,34.05+j*4.10,0,1,2.05,j+3,2)
    # Ferry office awning follows the arc into the lower street; it
    # clears the lower landing by more than two metres.
    ZONE='LowerOffice'
    for j in range(9):
        a=1.202+j*(pi*.5-1.202)/9
        b=1.202+(j+1)*(pi*.5-1.202)/9
        p,q,r,s=polar(5.015,a),polar(6.12,a),polar(6.12,b),polar(5.015,b)
        loft('Jade' if j%2 else 'Canvas',[p,q,r,s],-.584,[-.167,-.533,-.533,-.167])
        sector('Jade' if j%2 else 'Canvas',6.086,6.131,a,b,-.751,-.532)
        sector('Wood',5.018,5.054,a,b,-2.718,-.584)
        sector('Ink',5.046,5.073,a+.003,b-.003,-2.492,-.912)
        sector('Jade',5.066,5.135,a,a+.007,-2.63,-.732)
    for i in range(3):
        v=34.014+i*3.876
        depth=30.996 if i==0 else 31.862
        for j in range(13):
            y=v+j*.294
            fabric=('Jade','Rose','Wood')[i]
            loft(fabric if j%2 else 'Canvas',[(29.584,y),(depth,y),(depth,y+.295),(29.584,y+.295)],
                 -.546,[-.153,-.493,-.493,-.153])
            box(fabric if j%2 else 'Canvas',depth-.034,depth+.018,y,y+.295,-.753,-.493)
        for y in (v+.15,v+3.64):
            bar('Dark',(29.6,y,-1.053),(depth-.035,y,-.538),.024)
        box('Wood',29.598,29.668,v+.147,v+3.667,LOW+.1,-.352)
        box('Ink',29.666,29.703,v+.211,v+3.618,LOW+.889,-.806)
        box('Plaster',29.596,29.851,v+.157,v+3.691,LOW+.746,LOW+.897)
        for j in range(7):
            y=v+.201+j*.568
            box('Jade',29.692,29.753,y,y+.067,LOW+.894,-.791)
        box('Jade',29.698,29.768,v+.211,v+3.698,-1.305,-1.23)
        box('Lamp',depth-.713,depth-.571,v+1.363,v+2.401,-.628,-.543)

def bow_details():
    global ZONE
    ZONE='FerryTrim'
    # Washed aggregate lips, drip edges and an inset belt course. A warm
    # metal highlight belongs on the narrow bead only, not the whole cornice.
    for i in range(48):
        a=-pi/2+i*pi/48
        b=a+pi/48
        for ri,ro,h,k,m in [(5.011,5.079,.082,.132,'Plaster'),
                            (5.013,5.146,.624,.768,'Plaster'),
                            (5.113,5.227,.721,.812,'Plaster'),
                            (5.291,5.397,.882,.945,'Plaster'),
                            (5.058,5.182,3.492,3.586,'Plaster'),
                            (5.034,5.319,3.582,3.652,'Plaster'),
                            (5.363,5.507,3.788,3.879,'Plaster'),
                            (5.016,5.126,4.816,4.902,'Plaster'),
                            (5.018,5.193,5.044,5.158,'Plaster'),
                            (5.166,5.318,5.211,5.363,'Plaster')]:
            sector(m,ri,ro,a,b,h,k)
        if i%3==1:
            sector('Dark',5.016,5.027,a,a+.0035,3.901,4.807)
            sector('Dark',5.016,5.027,a,a+.0035,.148,.619)
    # Vertical piers rise directly into the projecting roof slab.
    for j in range(9):
        a=-pi/2+j*pi/8
        if j==8:a-=.033
        for r,z,h in [(5.166,.953,1.106),(5.183,3.421,3.49),
                      (5.118,4.012,4.812),(5.167,4.746,4.817)]:
            sector('Plaster',4.859,r,a-.006,a+.039,z,h)
        sector('Plaster',4.773,5.034,a,a+.033,3.814,5.064)
    # The historic steel frames have a row of tilting transoms. Break
    # up the long arc with the darker reveals and the occasional open sash.
    for j in range(16):
        a=-pi/2+j*pi/16
        b=a+pi/16
        sector('Dark',4.878,4.952,a,b,1.649,1.688)
        sector('Jade',4.879,4.971,a,b,2.681,2.714)
        sector('Jade',4.876,4.981,b-.009,b,1,3.678)
        for h in (1.036,2.332,3.113):
            sector('Dark',4.89,4.986,a,b,h,h+.022)
        if j not in (1,4,5,10,13):continue
        p=polar(4.986,a+.014)
        q=polar(4.986,b-.013)
        l=polar(5.361,a+.014)
        r=polar(5.361,b-.013)
        u,v=(*p,3.623),(*q,3.623)
        x,y=(*l,3.151),(*r,3.151)
        for k,m in [(u,x),(x,y),(y,v),(v,u)]:
            bar('Jade',k,m,.031)
        for k,m in [(p,x),(q,y)]:
            bar('Brass',(*k,3.119),m,.014)
        put('Casement_Glass',[x,y,v,u],[(0,1,2,3)])
    # Small fillets brace the clock housing where the coping meets it.
    for s in (-1,1):
        for j in range(4):
            x=CX+s*(1.092+.173*j)
            h=6.081-j*.206
            bar('Plaster',(x,28.934,5.038),(x,28.934,h),.149,12)
            box('Plaster',x-.11,x+.11,28.922,29.839,5.055,h-.064)
            box('Plaster',x-.115,x+.115,28.79,29.841,h-.071,h+.018)
    # Recessed clock housing, concrete voussoirs and a narrow brass lip.
    for j in range(32):
        a=pi*(j/32-.5)
        b=a+pi/32
        def rim(t,r):
            return CX+r*sin(t),28.766,5.32+r*cos(t)
        bar('Plaster',rim(a,1.46),rim(b,1.46),.056)
        if j%2==0:
            bar('Dark',rim(a,1.362),rim(a,1.474),.009,6)
    # A masonry backing continues behind the upper half of the dial.
    # Hide the dial in the clay review without leaving a floating hoop.
    bar('Plaster',(CX,28.962,5.32),(CX,29.754,5.32),1.428,48)
    # Sun blinds in individual bays, clear of the central river view.
    # Fabric ribs are behind the steel, raised to different heights.
    for j,hem in ((2,2.146),(3,2.416),(6,2.574),(11,2.234),(12,1.862),(14,2.722)):
        a=-pi/2+j*pi/16+.036
        b=-pi/2+(j+1)*pi/16-.018
        p,q=polar(4.727,a),polar(4.727,b)
        bar('Wood',(*p,3.043),(*q,3.043),.056)
        for k in range(8):
            r=4.722+.019*(k%2)
            s=a+(b-a)*k/8
            t=a+(b-a)*(k+1)/8
            edge('Ceiling',polar(r,s),polar(9.463-r,t),.011,hem,3.049)
        bar('Dark',(*p,hem),(*q,hem),.016)
        bar('Wood',(*q,hem-.242),(*q,hem+.153),.009,5)
    # Anchor the outer rail in concrete at each landing. The outer
    # edge remains outside the swept body of the walking controller.
    for j,drop in [(0,0),(13,6),(33,18),(48,24)]:
        t=-pi/2+j*pi/48
        x,y=polar(6.908,t)
        h=LOW*drop/24
        for m,r,za,zb in [('Stone',.176,-.19,.192),('Plaster',.137,.149,1.086),
                          ('Plaster',.173,1.081,1.19),('Jade',.152,1.178,1.214)]:
            bar(m,(x,y,h+za),(x,y,h+zb),r,8)
        box(None,x-.141,x+.141,y-.141,y+.141,h-.04,h+1.195,True)

def square_steps():
    """From the foot of the market, meet the existing mid-flight landing."""
    global ZONE
    ZONE='Square'
    # The four level sectors have an outer chord of 1.83 m. The small
    # fan at the head of the flight connects each chord without overlaps.
    end=26.971
    start=24.091
    radius=7.
    half=radius*sin(pi/24)
    for j in range(-2,2):
        a,b=polar(radius,j*pi/48),polar(radius,(j+1)*pi/48)
        loft('Terrazzo',[(a[0],end),(b[0],end),b,a],LOW-.126,LOW*.5,True)
    pitch=(end-start)/12
    for j in range(12):
        y=start+j*pitch
        z=LOW+(j+1)*.14
        box('Plaster',CX-half,CX+half,y,y+pitch,LOW-.152,z)
        box('Stone',CX-half+.083,CX+half-.083,y-.023,y+pitch-.007,z-.034,z+.002)
        box('Dark',CX-half+.136,CX+half-.136,y+.015,y+.037,z-.001,z+.006)
        # Shallow stringers follow the real stair rather than a sloped wall.
        for s in (-1,1):
            x=CX+s*(half-.053)
            box('Plaster',x-.103,x+.103,y,y+pitch,LOW-.081,z+.083)
    loft(None,[(CX-half,start),(CX+half,start),(CX+half,end),(CX-half,end)],
         LOW-.176,[LOW,LOW,LOW*.5,LOW*.5],True)
    for s in (-1,1):
        x=CX+s*(half-.06)
        p,q=(x,start),(x,end)
        edge(None,p,q,.139,LOW-.034,LOW*.5+1.136,True)
        for j in range(13):
            z=LOW+.14*j
            y=start+j*pitch
            if j in (0,12):
                for m,w,a,b in [('Stone',.156,-.037,.213),('Plaster',.136,.213,1.065),
                                ('Stone',.164,1.065,1.139),('Plaster',.145,1.139,1.177)]:
                    box(m,x-w,x+w,y-w,y+w,z+a,z+b)
            else:
                bar('Jade',(x,y,z+.074),(x,y,z+1.046),.032)
                if j%4==0:
                    bar('Brass',(x,y,z+.173),(x,y,z+.299),.057)
        for h,r in [(.307,.024),(.798,.03),(1.043,.052)]:
            bar('Wood' if h>1 else 'Jade',(*p,LOW+h),(*q,LOW*.5+h),r,12)
    # The two old Frontage pots on the cut-back terrace now sit on a
    # shallow steel-braced ledge. Their bases are at -4 mm in the street FBX.
    loft('Plaster',[(24.38,18.026),(25.727,18.026),(25.727,19.627),(23.897,19.627)],
         -.146,-.004,True)
    for y in (18.134,19.503):
        x=25.123-(y-15.26)*(25.123-23.364)/5.74
        bar('Dark',(x+.058,y,-.86),(25.618,y,-.138),.054)
        box('Jade',x+.02,25.725,y-.041,y+.041,-.217,-.144)
    box('Jade',25.655,25.717,18.026,19.623,-.126,.111)
    for y in (18.052,19.595):
        box('Jade',24.438,25.671,y-.024,y+.024,-.104,.103)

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
            if r>6 and 22<=i<26:continue
            balustrade(polar(r,a),polar(r,b),z,next_z)
        z=next_z
    assert abs(z-LOW)<1e-5
    # Curved ticket-office end, viewed across the steps. Each radial bay
    # has a recessed steel window above the sill and a real opening behind.
    ZONE='Bow'
    for i in range(32):
        a,b=-pi/2+i*pi/32,-pi/2+(i+1)*pi/32
        sector('Plaster',4.78,5.02,a,b,LOW-.21,-.22,True)
        sector('Jade',5.011,5.057,a,b,-.578,-.502)
        if i>=14 and i<28:
            # Recessed metal maintenance shutters face the turn of the stair.
            h=-1.38-.12*(i-14)
            sector('Jade',5.011,5.043,a+.002,b-.002,h,-.624)
            for t in range(5):
                y=h+.095+t*(-.679-h)/5
                sector('Dark',5.043,5.053,a+.014,b-.014,y,y+.034)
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
        cap=3.09 if i//2 in (1,4,5,10,13) else 3.676
        put('CurvedPane_Glass',[(*p,.902),(*q,.902),(*q,cap),(*p,cap)],[(0,1,2,3)])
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


def quay_trades():
    """Three counters below the gallery, set back from the cart route."""
    global ZONE
    ZONE='Shop'
    def cub(m,x,y,w,d,a,b,hit=False):
        if m and w>.17 and d>.185 and b-a>.025:
            # An eased timber lip catches light from the shop canopy. Do
            # not bevel the collision volume or the narrow tile grout.
            bevel=min(.012,(b-a)*.17)
            points=[]
            faces=[]
            for k,(z,inset) in enumerate(((a,0),(b-bevel,0),(b,bevel))):
                for i,(s,t) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
                    points.append((x+s*(w*.5-inset),y+t*(d*.5-inset),LOW+z))
                    if k:
                        j=4*k+i
                        n=4*k+(i+1)%4
                        faces.append((j-4,n-4,n,j))
            put(ZONE+'_'+m,points,faces+[(3,2,1,0),(8,9,10,11)])
            if not hit:return
            m=None
        box(m,x-w*.5,x+w*.5,y-d*.5,y+d*.5,LOW+a,LOW+b,hit)
    def pin(m,x,y,z,h,r,n=10):
        bar(m,(x,y,LOW+z),(x,y,LOW+z+h),r,n)
    def disk(m,x,y,z,r,d=.021,n=20):
        bar(m,(x,y,LOW+z),(x+d,y,LOW+z),r,n)
    for j in range(3):
        y=35.95+j*3.876
        theme=('Dark','Jade','Wood')[j]
        cub(theme,29.882,y,.133,3.442,2.103,2.486)
        for z in (2.126,2.443):
            cub('Brass',29.953,y,.026,3.358,z,z+.016)
        for sign in (-1,1):
            p=y+sign*1.692
            cub('Wood',29.891,p,.198,.091,.014,2.539)
            cub('Brass',29.991,p,.024,.102,.037,.166)
            pin('Jade',30.079,p-sign*.32,2.227,.573,.014,6)
            pin(theme,30.079,p-sign*.32,2.218,.087,.128,12)
            pin('Lamp',30.079,p-sign*.32,2.192,.035,.077)
        dx=(0,1.192,1.176)[j]
        cub('Dark',29.869+dx,y,.289,3.228,0,.094)
        cub('Wood',29.874+dx,y,.311,3.283,.059,.896)
        cub(None,29.858+dx,y,.461,3.402,0,1.017,True)
        cub('Dark',29.959+dx,y,.398,3.357,.874,.954)
        cub('Wood',29.963+dx,y,.416,3.373,.948,.985)
        for k in range(5):
            p=y-1.296+k*.647
            cub(theme,30.033+dx,p,.027,.621,.124,.799)
            if j==1:
                for h in (.287,.52):
                    cub('Ink',30.048+dx,p,.013,.584,h,h+.025)
            else:
                cub('Ink',30.051+dx,p,.015,.56,.133,.154)
                cub('Dark',30.051+dx,p,.011,.562,.721,.735)
                for sign in (-1,1):
                    disk('Brass',30.045+dx,p+.098*sign,.66,.022,.043,8)
                    cub('Brass',30.093+dx,p+.098*sign,.017,.018,.608,.663)
                bar('Brass',(30.093+dx,p-.104,LOW+.611),(30.093+dx,p+.104,LOW+.611),.012,7)
    # A watch bench. The faces are individually set. The heavy pendulum
    # clock and a group of smaller clocks share their brass bezels.
    def clock(x,y,z,r,hour,minutes,case):
        disk(case,x,y,z,r,.073,24)
        disk('Brass',x+.071,y,z,r*.944,.017,24)
        disk('Porcelain',x+.088,y,z,r*.843,.009,24)
        for k in range(12):
            t=k*pi/6
            disk('Ink',x+.097,y+sin(t)*r*.706,z+cos(t)*r*.706,.014*r+.004,.006,6)
        for value,length in ((hour/12+minutes/720,.461),(minutes/60,.668)):
            t=value*2*pi
            bar('Dark',(x+.107,y,LOW+z),
                (x+.107,y+sin(t)*length*r,LOW+z+cos(t)*length*r),.008,6)
        disk('Brass',x+.114,y,z,.016,.007,8)
    cy=35.95
    cub('Wood',29.815,cy-.961,.227,.549,1.062,2.079)
    cub('Ink',29.932,cy-.961,.025,.436,1.118,1.744)
    pin('Brass',29.944,cy-.961,1.249,.51,.014)
    disk('Brass',29.958,cy-.961,1.263,.101)
    clock(29.933,cy-.961,1.808,.266,7,57,'Wood')
    for k in range(4):
        p=cy-.383+.54*k
        x=29.866
        disk('Dark',29.702,p,1.81,.094,.168,8)
        clock(x,p,1.81,.158+(k%2)*.061,8-k,k*9,('Rose','Wood','Jade','Dark')[k])
    cub('Jade',29.961,cy+.317,.241,1.752,.985,1.121)
    for k in range(7):
        p=cy-.413+k*.241
        cub('Wood',29.966,p,.214,.218,1.114,1.209)
        cub('Porcelain',30.076,p,.009,.108,1.145,1.182)
        disk('Brass',30.081,p,1.162,.015)
    # A jeweller's lamp and a stack of repair books.
    pin('Dark',30.002,cy+.84,1.209,.028,.094)
    bar('Brass',(30.002,cy+.84,LOW+1.218),(30.019,cy+.96,LOW+1.535),.014)
    bar('Brass',(30.019,cy+.96,LOW+1.535),(30.066,cy+.612,LOW+1.471),.014)
    pin('Jade',30.066,cy+.612,1.393,.089,.089,14)
    pin('Lamp',30.066,cy+.612,1.384,.01,.079,14)
    for k in range(3):
        cub('Canvas' if k!=1 else 'Rose',29.981,cy-.729+k*.014,.247,.301,.985+k*.038,1.023+k*.038)
    # Spin a profile with shared edges. Keep undercut lips on bowls and
    # steamers instead of stacking capped cylinders on top of each other.
    def turned(m,x,y,z,profile,n=12):
        points=[]
        faces=[]
        for i,(r,h) in enumerate(profile):
            for j in range(n):
                t=2*pi*j/n
                points.append((x+cos(t)*r,y+sin(t)*r,LOW+z+h))
                if i>0:
                    a=i*n+j
                    b=i*n+(j+1)%n
                    faces.append((a-n,b-n,b,a))
        faces.extend([tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))])
        put(ZONE+'_'+m,points,faces)

    # Citrus and wax apples in worn delivery crates with individual labels.
    fy=39.826
    def crate(x,y,h,idx,packed=False):
        m=('Jade','Wood','Rose')[idx%3]
        cub('Wood',x,y,.487,.752,h,h+.037)
        for s in (-1,1):
            for q in (-1,1):
                cub(m,x+s*.228,y+q*.352,.038,.045,h,h+.213)
            for k in range(3):
                a=h+.022+.067*k
                cub(m,x+s*.238,y,.024,.736,a,a+.049)
                cub(m,x,y+s*.371,.498,.028,a,a+.049)
        if packed:
            cub('Dark',x,y,.428,.682,h+.025,h+.185)
            return
        for j in range(4):
            for k in range(6):
                a=x-.157+j*.105+.008*cos(k*9+j)
                b=y-.266+k*.107+.007*sin(8*k+j)
                r=.053+.004*sin(3*k+idx+j)
                tone=('Orange','Apple','Shoot')[idx%3]
                if j==3 and (k+idx)%3==0:continue
                lift=.038+.013*sin(j+4*k)**2
                shape=[(.47*r,0),(.93*r,r*.59),(r,r*1.21),(.63*r,r*1.87),(.19*r,r*1.834)]
                if tone=='Apple':shape=[(.67*r,0),(r,.32*r),(.75*r,1.43*r),(.44*r,2.18*r),(.139*r,2.08*r)]
                turned(tone,a,b,h+lift,shape,8)
                if j%2 and k%2 and (k+idx+2*j)%5:
                    offset=.018*sin(1.82*j+idx+k)
                    top=h+.121+abs(offset)*.61
                    turned(tone,a-.054+offset,b-.047,top,shape,10)
                    if (k+j+idx)%3:
                        tip=top+r*(2.1 if tone=='Apple' else 1.81)
                        tx=a-.055+offset
                        pin('Leaf',tx,b-.047,tip-.012,.022,.005,5)
                        angle=2.394*(k+j*3+idx)
                        bar('Leaf',(tx,b-.046,LOW+tip+.006),
                            (tx+.04*cos(angle),b-.046+.04*sin(angle),LOW+tip+.016),.009,5)
        cub('Dark',x+.254,y-.135,.016,.226,h+.044,h+.152)
    cub('Wood',31.284,fy,.599,2.991,.694,.984,True)
    for j in range(3):
        crate(31.309,fy-.817+.818*j,.985,j)
    cub(None,31.419,fy,.326,2.485,.98,1.286,True)
    for j in range(2):
        crate(31.653,fy+.996,.214*j,j+1,j==0)
    cub(None,31.653,fy+.996,.491,.762,0,.471,True)
    for j in range(3):
        y=fy-.846*j+.908
        cub('Wood',29.841,y,.293,.801,1.446,1.494)
        for z in (1.418,1.483):
            cub('Jade',29.979,y,.037,.814,z,z+.028)
        for k in range(4):
            p=y-.277+k*.183
            if (k,j) in ((3,0),(0,2)):continue
            pin('Porcelain',29.938,p,1.494,.171,.066)
            pin('Rose' if j==1 else 'Wood',29.938,p,1.614,.041,.071)
            pin('Brass',29.938,p,1.665,.024,.071)
    # Breakfast counter. One open steamer exposes buns, the next one is
    # tied with bamboo, a glass case holds two trays beside the tea urn.
    by=43.702
    for j in range(2):
        y=by-1.235+.542*j
        x=31.183
        cub('Wood',x,y,.541,.535,.91,.984)
        for k in range(4-j*2):
            h=.984+.137*k
            turned('Bamboo',x,y,h,[(.207,0),(.225,.014),(.227,.029),(.221,.032),(.225,.117),
                   (.233,.121),(.232,.139),(.213,.139),(.208,.038)],20)
            pin('Wood',x,y,h+.028,.009,.227,20)
            for a in range(9):
                t=pi*2*a/9
                pin('Wood',x+.224*cos(t),y+.224*sin(t),h+.047,.056,.006,5)
        if j==0:
            turned('Wood',x,y,1.531,[(.237,0),(.238,.035),(.196,.051),(.082,.069)],20)
            bar('Canvas',(x,y-.06,LOW+1.596),(x,y-.035,LOW+1.652),.013)
            bar('Canvas',(x,y+.06,LOW+1.596),(x,y+.035,LOW+1.652),.013)
            bar('Canvas',(x,y-.035,LOW+1.651),(x,y+.035,LOW+1.651),.013)
        else:
            for i in range(7):
                a=x+(.128 if i else 0)*sin(i*pi/3)
                b=y+(.128 if i else 0)*cos(i*pi/3)
                turned('Bun',a,b,1.16,[(.042,0),(.056,.021),(.049,.069),(.028,.087),(.015,.086)],12)
    cub(None,31.348,by-.951,.266,1.121,.885,1.578,True)
    # A small display case with folded shelves and separate brass rails.
    for s in (-1,1):
        for q in (-1,1):
            pin('Dark',31.167+s*.174,by+.113+q*.467,.985,.786,.019,6)
    for j in range(4):
        z=.985+j*.252
        cub('Porcelain' if j<3 else 'Jade',31.167,by+.113,.408,.989,z,z+.031)
        cub('Brass',31.381,by+.113,.019,.995,z,z+.033)
        if j<3:
            for k in range(5):
                y=by-.228+k*.164
                if (j,k) in ((0,2),(1,1),(2,3)):continue
                if j==0:
                    turned('Dough',31.221,y,z+.031,[(.045,0),(.074,.026),(.069,.055),(.035,.058)],11)
                    pin('Custard',31.221,y,z+.085,.009,.057,12)
                elif j==1:
                    turned('Bun',31.223,y,z+.031,[(.055,0),(.071,.031),(.058,.076),(.028,.106),(.015,.102)],12)
                    pin('Rose',31.223,y,z+.127,.012,.011,6)
                else:
                    cub('Dough',31.220,y,.151,.134,z+.031,z+.101)
                    cub('Custard',31.220,y,.152,.135,z+.099,z+.125)
                    cub('Rose',31.220,y,.156,.032,z+.031,z+.129)
    put('Shop_Glass',[(31.367,y,LOW+z) for y,z in [(by-.352,1.023),(by+.578,1.023),
                     (by+.578,1.732),(by-.352,1.732)]],[(0,1,2,3)])
    x,y=31.135,by+1.053
    turned('Jade',x,y,.985,[(.167,0),(.176,.027),(.162,.049),(.164,.46),(.131,.502),(.117,.526)],18)
    pin('Brass',x,y,1.463,.033,.154,18)
    pin('Dark',x,y,1.511,.047,.041)
    disk('Brass',x+.132,y,1.137,.026,.143,8)
    pin('Brass',x+.262,y,1.082,.113,.022,8)
    pin('Rose',x+.262,y,1.193,.032,.042,8)
    # Cloth drying over the counter. A curved hem and two bands follow
    # the same fold. The textile only takes a few rows of triangles.
    def towel(u,v,pattern):
        points=[]
        for j,(dx,z) in enumerate(((-.131,.994),(-.03,.994),(.006,.975),(.025,.915),
                                   (.035,.823),(.023,.702),(.011,.62),(.02,.591),(.014,.557))):
            for k in range(13):
                f=k/12
                wave=sin(5*pi*f+.2*j)
                points.append((u+dx+.015*wave*min(1,j/3),v+.292*f,
                               LOW+z+.023*f-.007*wave))
            if j:
                m=pattern if j in (6,8) else 'Porcelain'
                put(ZONE+'_'+m,points[-26:],[(k,k+13,k+14,k+1) for k in range(12)])
    towel(31.35,by+.616,'Rose')
    for k in range(4):
        x=31.093+.017*k
        y=by+1.362
        pin('Porcelain',x,y,.984+.031*k,.049,.082,12)
    # A tile dado, work surface and staggered shelves behind each vendor.
    # The inside edge of the public counters leaves a continuous staff aisle.
    for j in (1,2):
        p=35.95+3.876*j
        cub('Jade',29.771,p,.042,3.258,.062,1.454)
        for k in range(7):
            cub('Canvas',29.796,p,.009,3.253,.151+k*.21,.159+k*.21)
        for k in range(16):
            a=p-1.616+k*.216
            cub('Canvas',29.796,a,.009,.007,.141,1.41)
        cub('Wood',29.875,p,.239,3.205,0,.876)
        cub('Porcelain',29.898,p,.287,3.267,.873,.914)
        cub(None,29.847,p,.438,3.388,0,.943,True)
        for k in range(3):
            a=p-1.036+k*1.032
            cub('Wood',29.795,a,.073,.968,1.457,2.053)
            cub('Dark',29.834,a,.031,.908,1.497,2.009)
            for i in range(4):
                cub('Jade',29.864,a,.047,.89,1.554+i*.12,1.629+i*.12)
        for sign in (-1,1):
            b=p+sign*1.529
            bar('Dark',(29.839,b,LOW+2.019),(31.535,b,LOW+2.712),.028)
            pin('Jade',31.431,b,0,2.697,.041)
            pin('Brass',31.431,b,.116,.184,.056)
            cub(None,31.431,b,.093,.093,0,2.673,True)
    for i in range(4):
        p=by+.879+i*.186
        for j in range(3+i%2):
            h=.915+.04*j
            turned('Porcelain',29.935,p,h,[(.038,0),(.041,.015),(.077,.069),(.082,.087),
                                        (.076,.087),(.044,.033)],12)
    cub('Wood',29.863,by-.38,.212,1.694,1.879,1.927)
    for i in range(5):
        p=by-.996+i*.314
        pin('Brass',29.932,p,1.634,.248,.009,6)
        disk('Porcelain' if i%2 else 'Brass',29.919,p,1.623,.078,.032,12)
    for j in range(4):
        x=29.935
        y=fy+.501+j*.201
        pin('Jade',x,y,.914,.173,.069)
        pin('Dark',x,y,1.086,.074,.034)
        pin('Rose',x,y,1.159,.018,.04)
    pin('Porcelain',29.933,fy-.711,.914,.043,.108)
    pin('Jade',29.933,fy-.711,.954,.196,.097)
    for k in range(9):
        bar('Wood',(29.934,fy-.71,LOW+1.115),
            (29.936+.094*cos(k*2.4),fy-.708+.092*sin(k*2.4),LOW+1.331+.053*sin(k)),.009,5)
    # The display is a repair bench. Watches waiting for collection
    # hang from a separate strip above the drawers.
    cub('Wood',29.813,cy+.559,.118,1.973,1.524,1.572)
    for j in range(5):
        p=cy-.332+j*.182
        cub('Canvas',29.91,p,.021,.039,1.279,1.547)
        disk('Brass',29.929,p,1.376,.052,.019,12)
        disk('Ink',29.948,p,1.376,.044,.009,12)
        disk('Porcelain',29.957,p,1.376,.034,.008,12)
        disk('Brass',29.859,p,1.541,.014,.068,8)

def clock_headhouse():
    """Alternate silhouette study. Enclosed stair head over the east
    truss, connected to the centre of the dial by an enclosed drive.
    Roof access has not yet been opened to the player."""
    global ZONE
    ZONE='WestPlatform'
    start={m:len(data[0]) for m,data in parts.items()}
    box('Plaster',25.816,29.112,32.764,38.681,5.205,7.968)
    box('Plaster',25.718,29.281,32.667,38.827,7.815,8.108)
    box('Plaster',25.634,29.358,32.57,38.894,8.109,8.181)
    for x in (25.967,26.894,27.818,28.747):
        box('Plaster',x-.096,x+.096,32.531,32.864,5.262,8.209)
        box('Plaster',x-.124,x+.124,32.493,32.786,8.166,8.371)
    for j in range(3):
        x=26.122+.927*j
        box('Dark',x,x+.608,32.731,32.799,5.711,7.658)
        for k in range(10):
            z=5.746+k*.189
            box('Jade',x,x+.607,32.641,32.804,z,z+.046)
    for j in range(3):
        y=33.42+j*1.682
        box('Dark',29.066,29.152,y,y+1.08,5.857,7.297)
        for s in (0,.519,1.031):
            box('Jade',29.129,29.24,y+s,y+s+.05,5.857,7.323)
        box('Plaster',29.066,29.392,y-.114,y+1.214,7.292,7.417)
    box('Plaster',24.212,25.01,29.011,33.69,5.187,5.956)
    box('Plaster',24.191,25.892,33.212,34.013,5.173,6.121)
    box('Plaster',24.066,25.128,29.071,33.57,5.91,6.092)
    for j in range(4):
        x=25.875+j*.745
        box('Plaster',x,x+.739,38.629,39.762+j*.159,5.311,7.47-j*.419)
    # Service ladder on the rear wall, off the skyline.
    for y in (36.7,37.272):
        bar('Dark',(25.401,y,5.24),(25.401,y,8.667),.032)
        for z in (5.631,7.721,8.047):
            bar('Dark',(25.401,y,z),(25.872,y,z),.022)
    for j in range(12):
        z=5.509+j*.254
        bar('Dark',(25.399,36.7,z),(25.399,37.272,z),.021)
    if '--headhouse' not in sys.argv:
        # Leave the circular coping above the silhouette of the rear wing.
        # Shorten the stair head about its bearing level. Carry the drive
        # all the way back to the gearbox on the new line.
        for m,(verts,_) in parts.items():
            for i in range(start.get(m,0),len(verts)):
                x,y,z=verts[i]
                verts[i]=(x,y+.735*min(1,max(0,(y-29.82)/2.6)),5.29+.839*(z-5.29))

def landing_portico():
    """The west approach is covered from the head of the stair to the gate.
    The apron folds round two bays only, leaving the clock and lower street
    open. Its sea-facing piers straddle the retaining wall and the stairs.
    """
    global ZONE
    ZONE='WestPlatform'
    # Extend the existing eyebrow out to the landing. Haunched beams run
    # both along and across the pier line, picking up the curve tangentially.
    box('Plaster',17.061,18.395,34.001,51.973,3.46,3.729)
    box('Plaster',17.053,17.49,34.001,51.973,3.664,4.119)
    box('Plaster',16.942,17.541,34.001,51.973,4.076,4.201)
    box('Dark',17.018,17.183,34.001,51.973,3.429,3.476)
    # No column between the two sides of the public door (38.23..40.81).
    posts=(34.14,35.638,41.762,45.078,48.351,51.489)
    for i,y in enumerate(posts):
        x=17.401
        for m,w,h,k in [('Plaster',.173,.072,3.19),('Stone',.213,0,.518),
                        ('Plaster',.226,.493,.602),('Plaster',.204,2.81,3.034),
                        ('Plaster',.226,3.026,3.417)]:
            box(m,x-w,x+w,y-w,y+w,h,k)
        box(None,x-.217,x+.217,y-.217,y+.217,0,3.47,True)
        box('Plaster',x-.186,WEST-.182,y-.171,y+.171,3.245,3.488)
        box('Dark',x+.041,WEST-.164,y-.097,y+.097,3.198,3.249)
        for side in (-1,1):
            if (side<0 and not i) or (side>0 and i==len(posts)-1):continue
            q=y+side*.756
            bar('Plaster',(x,y,2.786),(x,q,3.466),.16,8)
        # Small round rainwater pipe tucked against every other pier.
        if i%2:
            bar('Dark',(x-.213,y+.112,.057),(x-.213,y+.112,3.549),.041)
            for h in (.679,2.678):
                bar('Brass',(x-.213,y+.112,h),(x-.213,y+.112,h+.049),.048)
    for a,b in zip(posts,posts[1:]):
        box('Plaster',17.222,17.59,a,b,3.289,3.511)
        box('Plaster',17.142,17.249,a+.158,b-.158,3.114,3.348)
        # Gaps between the balusters frame the river for arriving passengers.
        box('Plaster',17.132,17.369,a,b,4.591,4.687)
        for j in range(11):
            y=a+(b-a)*j/11
            box('Plaster',17.168,17.319,y,y+.092,4.186,4.62)
    # Return towards the clock. Arc divisions align with the existing ribs.
    for i in range(12):
        a=-pi/2+i*pi/48
        b=a+pi/48
        for ri,ro,h,k in [(5.069,7.56,3.462,3.724),(7.272,7.574,3.616,4.121),
                          (7.213,7.669,4.091,4.209),(7.039,7.399,3.266,3.499)]:
            sector('Plaster',ri,ro,a,b,h,k)
        sector('Dark',7.429,7.586,a,b,3.421,3.478)
        sector('Plaster',7.24,7.463,a,b,4.594,4.689)
        sector('Plaster',7.296,7.41,a,a+.014,4.174,4.611)
        if i in (0,5,11):
            sector('Plaster',5.036,7.474,a,b,3.218,3.492)
    sector('Plaster',5.22,7.551,-pi/4-.024,-pi/4,3.461,4.105)
    sector('Plaster',5.222,7.634,-pi/4-.032,-pi/4+.004,4.086,4.205)
    sector('Plaster',5.226,7.47,-pi/4-.028,-pi/4,4.594,4.689)
    for j in range(6):
        r=5.283+.399*j
        sector('Plaster',r,r+.093,-pi/4-.025,-pi/4,4.171,4.621)
    for h in (3.52,3.99):
        sector('Plaster',5.243,7.523,-pi/4-.014,-pi/4+.003,h,h+.066)
    # From below, these two supports have real foundations on the quay.
    # Radius 7.35 clears the 7 m stair sweep, including the plinth.
    for i in (5.43,11.43):
        a=-pi/2+i*pi/48
        x,y=polar(7.35,a)
        for m,w,h,k in [('Plaster',.171,LOW,3.36),('Stone',.219,LOW,-2.64),
                        ('Plaster',.225,-2.66,-2.542),('Plaster',.224,-.25,.11),
                        ('Plaster',.216,2.811,3.099),('Plaster',.233,3.057,3.418)]:
            box(m,x-w,x+w,y-w,y+w,h,k)
        box(None,x-.219,x+.219,y-.219,y+.219,LOW,3.403,True)
        for t in (-.104,.104):
            if a+t> -pi/4:continue
            q=polar(7.3,a+t)
            bar('Plaster',(x,y,2.767),(*q,3.44),.151,8)
        bar('Dark',(x+.08,y+.08,3.194),(*polar(5.063,a),3.264),.066)
    # Warm pendants under the covered landing. The existing lamp material
    # supplies their glow, with no extra realtime lights or shadow passes.
    for i in (2.611,8.52):
        x,y=polar(6.036,-pi/2+i*pi/48)
        bar('Dark',(x,y,3.013),(x,y,3.575),.022)
        bar('Dark',(x,y,2.99),(x,y,3.118),.215,16)
        bar('Lamp',(x,y,2.928),(x,y,2.993),.149,16)

def ferry_verandah():
    """Join the curve to the public door and open the west wall of the gallery."""
    global ZONE
    ZONE='WestPlatform'
    # A steel sash stands inside a deep masonry reveal. The continuous
    # invisible glass collider stops a capsule at the line of the sash.
    for a,b in [(34.,38.23),(40.81,52.)]:
        box('Plaster',WEST,WEST+.23,a,b,0,.94,True)
        box('Plaster',WEST,WEST+.23,a,b,3.428,5.2,True)
        box(None,WEST+.061,WEST+.168,a,b,.92,3.447,True)
        box('Plaster',WEST-.176,WEST+.292,a,b,.83,.963)
        box('Plaster',WEST-.064,WEST+.231,a,b,.582,.701)
        bays=1 if a<38 else 3
        width=(b-a)/bays
        for j in range(bays):
            lo=a+j*width
            hi=lo+width
            for p in (lo,hi-.175):
                box('Plaster',WEST-.105,WEST+.272,p,p+.175,.939,3.511)
            t,u=lo+.174,hi-.174
            put('WestPlatform_Glass',[(WEST+.122,y,z) for y,z in
                [(u,.96),(t,.96),(t,3.438),(u,3.438)]],[(0,1,2,3)])
            for k in range(6):
                p=t+(u-t-.068)*k/5
                box('Jade',WEST+.04,WEST+.194,p,p+.068,.954,3.448)
            for h in (.967,1.431,2.72,3.377):
                box('Jade',WEST+.028,WEST+.207,t,u,h,h+.064)
            # Thin concrete eyebrows are braced by chamfered timber knees.
            for p in (lo+.126,hi-.126):
                bar('Dark',(WEST-.046,p,2.749),(WEST-1.031,p,3.394),.054)
                box('Jade',WEST-.198,WEST+.031,p-.065,p+.065,2.654,3.457)
            p=(lo+hi)*.5
            bar('Dark',(WEST-.613,p,3.416),(WEST-.613,p,3.085),.018)
            bar('Jade',(WEST-.613,p,3.046),(WEST-.613,p,3.146),.164,14)
            bar('Lamp',(WEST-.613,p,3.008),(WEST-.613,p,3.049),.114,14)
    # Lintel and awning span the public door but leave the upper walk open.
    box('Plaster',WEST,WEST+.23,38.23,40.81,3.41,5.2,True)
    box('Jade',WEST-.087,WEST+.22,38.209,38.311,0,3.425,True)
    box('Jade',WEST-.087,WEST+.22,40.718,40.831,0,3.425,True)
    box('Plaster',WEST-1.24,WEST+.09,34.012,51.975,3.416,3.603)
    box('Plaster',WEST-1.266,WEST-.943,34.002,51.987,3.334,3.529)
    box('Dark',WEST-1.279,WEST-1.208,34.006,51.983,3.336,3.394)
    box('Plaster',WEST-.263,WEST+.114,34.,52.,4.893,5.074)
    box('Plaster',WEST-.371,WEST+.228,34.,52.,5.114,5.321)
    # Recess the lettering over the actual doorway. Its lower edge
    # remains above head height when read from the opposite shop.
    box('Jade',WEST-.253,WEST+.073,38.183,40.858,2.891,3.401)
    box('Dark',WEST-.272,WEST-.241,38.239,40.804,2.934,3.357)
    for h in (2.958,3.305):
        box('Brass',WEST-.284,WEST-.269,38.269,40.771,h,h+.024)
    for y in (38.301,40.731):
        for h in (3.014,3.266):
            bar('Brass',(WEST-.311,y,h),(WEST-.269,y,h),.024)
    # A low wall fan above each side of the entry.
    for y in (37.119,41.942):
        x=WEST-.411
        bar('Dark',(x,y,3.418),(x,y,2.881),.024)
        bar('Jade',(x,y,2.786),(x,y,2.924),.11,12)
        for j in range(3):
            angle=j*2*pi/3+.4
            p=(x+.081*cos(angle),y+.081*sin(angle))
            q=(x+.508*cos(angle),y+.508*sin(angle))
            edge('Wood',p,q,.106,2.796,2.828)
    # A bench against the wall leaves the line to the doorway unobstructed.
    for y in (42.84,47.63):
        for j in range(5):
            x=WEST-.711+j*.094
            box('Wood',x,x+.077,y,y+2.042,.406,.464)
        for j in range(3):
            z=.568+.117*j
            box('Wood',WEST-.307,WEST-.241,y,y+2.042,z,z+.091)
        for p in (y+.177,y+1.84):
            box('Jade',WEST-.721,WEST-.254,p,p+.059,.351,.421)
            box('Dark',WEST-.308,WEST-.266,p,p+.051,.384,.948)
            for x in (WEST-.673,WEST-.352):
                box('Jade',x,x+.059,p,p+.064,0,.389)
        box(None,WEST-.703,WEST-.242,y,y+2.042,0,.464,True)
        box(None,WEST-.304,WEST-.254,y,y+2.042,.462,.934,True)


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
    # The west arcade is assembled separately, with real openings.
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


def bake_trades():
    # Bake the contact between the small articles into the corners of the
    # display mesh. These objects never move, and only see one another.
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    swatches={'Wood':'955f43','Bamboo':'d2954e','Ink':'182827','Dark':'243938',
              'Rose':'ac4732','Porcelain':'ffeed2','Jade':'2e7165','Brass':'c69d58',
              'Canvas':'d8aa6b','Shoot':'94b143','Orange':'ec8d1d','Apple':'c53632',
              'Custard':'f8bd47','Dough':'ffdfac','Bun':'f7e5cf','Leaf':'55733b'}
    verts,polys,paint=[],[],[]
    for name in list(parts):
        if not name.startswith('Shop_') or name in ('Shop_Glass','Shop_Lamp'):continue
        key=name.split('_')[1]
        pts,faces=parts.pop(name)
        offset=len(verts)
        verts.extend(pts)
        rgb=tuple((int(swatches[key][i:i+2],16)/255)**2.2 for i in (0,2,4))
        for face in faces:
            polys.append(tuple(v+offset for v in face))
            paint.append((key,rgb))
    parts['Shop_Counter']=(verts,polys)
    tree=BVHTree.FromPolygons(verts,polys)
    # Cosine-weighted sample directions on the outward hemisphere.
    rays=[]
    for i in range(18):
        r=math.sqrt((i+.5)/18)
        rays.append((r*cos(i*2.39996),r*sin(i*2.39996),math.sqrt(1-r*r)))
    def tint(mesh):
        data=mesh.color_attributes.new(name='Goods',type='FLOAT_COLOR',domain='CORNER').data
        for f in mesh.polygons:
            key,rgb=paint[f.index]
            curvy=key in ('Orange','Apple','Shoot','Custard','Bun','Dough','Bamboo')
            if len(f.vertices)==4 and curvy:f.use_smooth=True
        mesh.update()
        for f in mesh.polygons:
            key,rgb=paint[f.index]
            rough=.13 if key=='Brass' else .34 if key in ('Jade','Porcelain','Apple') else .65
            normal=f.normal
            a=normal.orthogonal().normalized()
            b=normal.cross(a)
            dirs=[x*a+y*b+v*normal for x,y,v in rays]
            for idx in f.loop_indices:
                vertex=mesh.vertices[mesh.loops[idx].vertex_index]
                point=vertex.co.lerp(f.center,.047)+normal*.002
                blocked=0.
                for direction in dirs:
                    dist=tree.ray_cast(point,direction,.26)[3]
                    if dist is not None:blocked+=1-dist/.26
                ao=max(.28,1-.842*blocked/len(dirs))
                data[idx].color=tuple(min(1,c*ao) for c in rgb)+(rough,)
        print('Baked counter',len(mesh.vertices),'vertices',len(mesh.loop_triangles),'triangles')
    return tint

def fig_attributes(name,mesh,uv,verts,faces):
    import math
    if name=='Fig_Bark':
        assert len(fig_uv[name])==len(mesh.loops)
        for poly in mesh.polygons:poly.use_smooth=True
        for i,coord in enumerate(fig_uv[name]):uv.data[i].uv=coord
        # Bark at the junction of independent aerial roots otherwise
        # receives the same ambient light as an exposed tip.
        from mathutils.bvhtree import BVHTree
        tree=BVHTree.FromPolygons(verts,faces)
        tint_layer=mesh.color_attributes.new(name='RootShade',type='BYTE_COLOR',domain='POINT')
        for v in mesh.vertices:
            n=v.normal
            a=n.orthogonal().normalized()
            b=n.cross(a)
            start=v.co+n*.001
            light=0
            for k in range(12):
                t=2.39996*k
                u=(k+.5)/12
                ray=n*math.sqrt(u)+(a*cos(t)+b*sin(t))*math.sqrt(1-u)
                d=tree.ray_cast(start,ray,.304)[3]
                light+=1 if d is None else d/.304
            tint_layer.data[v.index].color=(.212+.788*light/12,)*3+(1,)
    if name=='Fig_Leaf':
        assert len(fig_tint[name])==len(verts)==len(fig_uv[name])
        tint_layer=mesh.color_attributes.new(name='Growth',type='BYTE_COLOR',domain='POINT')
        for i,col in enumerate(fig_tint[name]):tint_layer.data[i].color=col
        for loop in mesh.loops:uv.data[loop.index].uv=fig_uv[name][loop.vertex_index]


def export(folder,stem='JiangwanFerry',court=None,surfaces=None):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder.mkdir(parents=True,exist_ok=True)
    colors=dict(Plaster='e1d8c5',Glass='6799a6',Lamp='fff5d7',Stone='a79d8c',Lime='f0dfbe',Paint='e6d498',Tile='9ac3ba',Terrazzo='d5cbb3',
                Jade='235447',Ink='1a2224',Dark='19312c',Brass='bb8e45',Ceiling='dfd0b3',
                Porcelain='fff3cc',Rose='b34528',Canvas='e5be79',Wood='915530',Collision='7a8890')
    finishes={}
    tint=bake_trades() if 'Shop_Wood' in parts else None
    colors.update(Counter='ffe5bf',PlasterTrim=colors['Plaster'],Leaf='386733',Shoot='7c974a',Bark='574135')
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
        if name in ('Fig_Bark','Fig_Leaf'):
            fig_attributes(name,mesh,uv,verts,faces)
        if name=='Shop_Counter':tint(mesh)
        if name=='Court_Wood':court(mesh)
        if surfaces and name in surfaces:surfaces[name](mesh)
        mesh.materials.append(finishes[name.split('_')[1]])
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        if name==SOLID:
            obj.hide_render=True
            obj.display_type='WIRE'
        total+=len(mesh.loop_triangles)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(stem+'.blend')))
    bpy.ops.export_scene.fbx(filepath=str(folder/(stem+'.fbx')),object_types={'MESH'},
                              bake_anim=False,apply_scale_options='FBX_SCALE_UNITS',use_triangles=True,colors_type='LINEAR')
    print(stem,len(parts),'meshes',total,'triangles including collision')


if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    approaches()
    stair_and_bow()
    square_steps()
    bow_details()
    arcade_return()
    quay_trades()
    forecourt_fig()
    set_fig_beds()
    ferry_verandah()
    clock_clearance()
    if '--portico' not in sys.argv:clock_headhouse()
    if '--headhouse' not in sys.argv:landing_portico()
    hall()
    ticket_hall()
    from jiangwan_sailmaker import verify
    from jiangwan_quay import street
    from jiangwan_paving import bake
    from jiangwan_freight import shed
    target = Path(sys.argv[sys.argv.index('--')+1])
    model = sys.modules[__name__]
    surfaces = {'Quay_Wood':street(model), 'Freight_Wood':shed(model)}
    verify(model)
    surfaces.update(bake(model, target))
    export(target, surfaces=surfaces)
