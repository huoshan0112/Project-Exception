"""Upper Street to the riverside. Chainage is horizontal, in metres."""
from math import ceil, hypot, cos, sin, pi, atan2, dist, sqrt
from pathlib import Path
from bisect import bisect_right
import numpy as np

# Interpolating spline. Straight ends register to the existing two shell cuts.
knots=[(-9.6,9.88),(-13.4,9.88),(-16.4,9.88),(-19.65,9.36),
       (-23.6,6.18),(-27.4,3.65),(-30.4,3.15),(-33.3,3.82),(-36.94,6.83),
       (-37.03,11.9),(-35.45,16.15),(-32.04,19.44),(-28.02,20.22),
       (-24.4,21.19),(-21.45,21.19),(-18.,21.19)]

def sample():
    p=np.array(knots)
    ext=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    rows=[]
    for j in range(len(p)-1):
        a,b,c,d=ext[j:j+4]
        for t in np.arange(80)/80:
            rows.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d))))
    q=np.vstack([rows,p[-1]])
    return q,np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]

path,stations=sample()
length=stations[-1]
def pos(s):
    return np.array([np.interp(s,stations,col) for col in path.T])
def tangent(s):
    d=pos(s+.075)-pos(s-.075)
    return d/np.linalg.norm(d)
def at(s,r=0,h=0):
    u,v=tangent(s)
    a,b=pos(s)
    return (float(a-v*r),float(b+u*r),float(height(s)+h))

# Ease in at both portals. A short level stretch carries a side court.
gate0,gate1=21.55,24.05
def smooth(x):
    u=np.clip(x,0.,1.)
    return u*u*(3-2*u)
grid=np.linspace(0,length,2001)
rate=(.935-.12*np.cos(grid*.325))*smooth(grid/1.8)*smooth((length-grid)/2.55)
rate*=smooth((gate0-grid)/1.18)+smooth((grid-gate1)/1.21)
fall=np.r_[0,np.cumsum(rate[1:]+rate[:-1])]
levels=4.2*(1-fall/fall[-1])
def height(s):
    return float(np.interp(s,grid,levels))
deck=height(gate0)
def width(s):
    return float(1.13+.44*smooth((s-6.45)/4.3)+.36*smooth((s-17)/4)
                 *smooth((29-s)/4)+.41*smooth((s-37)/5)*smooth((48-s)/3)
                 -.14*smooth((s-46)/5))
breaks=(0.,7.5,14.,gate0,gate1,29.,34.,39.,44.,49.,53.,length)
cut=np.r_[0.,np.concatenate([np.linspace(a,b,ceil((b-a)/.66)+1)[1:]
              for a,b in zip(breaks,breaks[1:])])]
def section(s):
    return [at(s,-width(s)),at(s,width(s))]
def route_points():
    return [at(s) for s in [*cut[::3],length] if s<length-.1]+[at(length)]

# Use existing stations so the new return cannot change any saved route.
stoop0,stoop1=cut[(cut>48)&(cut<50.3)][[0,-1]]


def names():
    a=[(-7.81,9.88,4.19)]+route_points()+[(-15.421,21.19,0),(-15.421,19.76,0),(-7.72,19.76,0)]
    c=[(-7.81,9.88,4.19)]+[at(s) for s in cut[::3] if s<gate0]
    c.extend([at((gate0+gate1)/2),(-30.19,6.911,deck),(-30.19,8.98,deck)])
    b=[at(47),at(49.27),(-27.745,18.561,.73),(-27.745,18.22,.811),
       (-27.745,17.93,.916),(-27.745,17.654,1.021),(-27.745,17.279,1.125)]
    for name,pts in [('hill',a),('court-yard',c),('stoop',b)]:
        for inv,seq in (('',pts),('-back',pts[::-1])):
            f=lambda row:' '.join('%.4f'%x for x in row)
            yield name+inv+' '+f(seq[0])+' 0 0 '+' '.join(f(q) for q in seq[1:])

def curb(s,t,sign,u,v):
    from geometry import face,finish,brick,stone,plaster
    # Break up the edge of the old towing path. The cut bank meets the
    # house plinth, the outer curve has an open guard above a stone sill.
    mid=(s+t)*.5
    outside=sign>0
    street=7.5<mid<49.0
    if street:
        if outside and mid<34:
            top=.317 if mid>14 else .569
        elif outside:top=.334
        elif mid<14:top=.69
        elif mid<29:top=.322 if mid<gate0 else .532
        elif mid<39:top=.392
        else:top=.203
    else:top=.087
    A=at(s,sign*(width(s)+.213))
    B=at(t,sign*(width(t)+.213))
    def lift(p,h):return (p[0],p[1],p[2]+h)
    def strip(p,q,r,b,m,k):
        face(m,[p,q,r,b][::k])
    cap=finish('bcad91',2,.71,1.4)
    bed=finish('766e61',5,.42,1.17)
    U,V=lift(u,top),lift(v,top)
    J,K=lift(A,top),lift(B,top)
    strip(lift(u,-.063),lift(v,-.063),lift(V,-.051),lift(U,-.051),bed,sign)
    strip(lift(U,-.051),lift(V,-.051),V,U,cap,sign)
    strip(U,V,K,J,cap,sign)
    strip(lift(A,-1.6),lift(B,-1.6),K,J,bed,-sign)
    # Close exposed ends once. At a height change only the higher
    # segment owns the end face above the lower cap.
    for p,q,k,d in [(u,A,s,1),(v,B,t,-1)]:
        step={7.5:(1,.087),14.:(-1,.317),
              34.:(1,.317),49.:(-1,.087)} if outside else {
              7.5:(1,.087),14.:(-1,.322),gate0:(-1,-.065),
              gate1:(1,-.065),29.:(-1,.392),39.:(-1,.203),
              stoop0:(-1,-.065),stoop1:(1,-.065)}
        if k not in step or step[k][0]!=d:continue
        bottom=step[k][1]
        strip(lift(p,bottom),lift(q,bottom),lift(q,top),lift(p,top),bed,d*sign)
    face(None,[u,v,lift(v,1.015),lift(u,1.015)][::sign],True)
    # Drain strip follows the slope. Joints turn with the kerb.
    if street:
        dark=finish('685e50',2,.74,.887)
        inner=[at(j,sign*(width(j)-.147),.007) for j in (s,t)]
        strip(inner[0],inner[1],lift(v,.007),lift(u,.007),dark,sign)
        if not outside or mid<34:
            x=at(s,sign*(width(s)+.881),top-.131)
            y=at(t,sign*(width(t)+.881),top-.131)
            strip(lift(J,-.119),lift(K,-.119),y,x,finish("54472e",8,.8,.76),sign)
    if outside and mid>=34:
        strip(lift(A,-2.76),lift(B,-2.76),lift(B,-1.57),lift(A,-1.57),stone,-sign)


def reach():
    """Two cut-throughs, a sloping public lane and a level domestic court."""
    from geometry import zone, box, stone, brick, plaster, finish, face, clip
    zone("Uphill")
    # Preserve the inhabited floor over the opening. Keep a solid wall to
    # the 25-step shortcut. Only the old window bay is removed.
    render=finish("b9c0ae",5,.18,3)
    box(render,-17,-9.6,8.17,18.5,6.672,14.68,True)
    box(render,-17,-9.6,8.17,8.628,0,6.672,True)
    box(render,-17,-9.6,11.142,18.5,0,6.672,True)
    box(stone,-17,-9.6,8.628,11.142,-.201,3.291,True)
    zone("BankExit")
    box(plaster,-26,-17.12,14.53,23.8,3.125,11.9,True)
    box(plaster,-26,-17.12,14.53,19.346,-.1,3.125,True)
    box(plaster,-26,-17.12,22.908,23.8,-.1,3.125,True)
    zone("BankLane")
    road=finish("958a7b",22,.86,1.984)
    # Use a single top skin. Its collision faces share vertices with the
    # strip underfoot even on banking transitions. No invisible stair run.
    for s,t in zip(cut,cut[1:]):
        a,b=section(s)
        c,d=section(t)
        face(road,[a,c,d,b],True)
        for sign,u,v in [(1,b,d),(-1,a,c)]:
            if sign<0 and (gate0<=s<gate1 or stoop0<=s<stoop1):continue
            curb(s,t,sign,u,v)
    # A stone apron leaves the road on the river side of the house.
    apron=[s for s in cut if stoop0<=s<=stoop1]
    def end(s):
        t=(s-stoop0)/(stoop1-stoop0)
        return (-28.465+1.934*t,18.365,.706)
    for s,t in zip(apron,apron[1:]):
        a,b=section(s)[0],section(t)[0]
        face(stone,[a,end(s),end(t),b],True)
    for s in (stoop0,stoop1):
        a,b=section(s)[0],end(s)
        c,d=(*a[:2],a[2]+.224),(*b[:2],.93)
        face(stone,[a,b,d,c],True)
        face(stone,[c,d,b,a])
        clip(b[0]-.045,b[0]+.045,16.764,18.365,.33,1.39)
    for j in range(3):
        clip(-28.465,-26.531,17.508+j*.285,17.795+j*.285,-.38,1.021-.105*j)
    clip(-28.78,-26.21,16.748,17.515,-.412,1.125)
    # Recessed side garden. Link every edge of the curved street exactly.
    spans=[s for s in cut if gate0<=s<=gate1]
    def mouth(s):
        t=(s-gate0)/(gate1-gate0)
        return (-29.208-2.125*t,6.598,deck)
    for s,t in zip(spans,spans[1:]):
        a,b=section(s)[0],section(t)[0]
        face(road,[a,mouth(s),mouth(t),b],True)
    for s in (gate0,gate1):
        a,b=section(s)[0],mouth(s)
        c,d=(*a[:2],deck+1.28),(*b[:2],deck+1.28)
        face(brick,[a,b,d,c],True)
        face(brick,[c,d,b,a])
    box(road,-33.662,-26.361,6.598,10.761,-.42,deck,True)
    box(brick,-33.684,-31.33,6.598,6.84,deck,deck+.932,True)
    box(brick,-29.21,-26.32,6.598,6.84,deck,deck+.932,True)
    box(brick,-33.862,-33.66,6.591,10.782,deck,deck+2.316,True)
    box(plaster,-26.365,-26.19,6.596,10.782,deck,deck+2.219,True)
    # Two stepped wings enclose the water court. The lower apartment
    # meets the descending lane on its far side, a storey below the yard.
    # The lower level recedes behind the upper storey to form a loggia.
    box(brick,-33.691,-25.93,10.761,14.45,5.742,9.28,True)
    box(plaster,-33.691,-25.93,12.15,14.45,-.41,5.742,True)
    box(road,-33.662,-26.361,10.761,12.15,-.42,deck,True)
    box(brick,-33.86,-33.66,10.761,12.15,deck,5.745,True)
    box(plaster,-26.365,-26.19,10.761,12.15,deck,5.745,True)
    # Window recess above the street door. No change to walkable space.
    clip(-31.043,-26.217,14.45,16.764,-.26,6.42)
    box(render,-31.043,-26.217,14.45,16.764,-.26,1.717)
    box(render,-31.043,-26.217,14.45,16.764,3.577,6.42)
    box(render,-28.42,-26.217,14.45,16.764,1.708,3.58)
    box(render,-31.043,-28.402,14.45,14.77,1.704,3.586)
    box(plaster,-25.942,-21.314,10.822,14.54,-.45,10.514,True)
    # A bank beneath the returning lane covers the river plane inside
    # the plot. End the soil at the actual river edge.
    box(stone,-43.7,-17.994,-18.,24.19,-1.62,-.417)
    box(brick,-34.42,-25.616,5.592,13.71,-.43,1.202)
    box(plaster,-24.768,-18.001,-5.1,2.633,-.5,3.5)
    box(plaster,-24.768,-18.001,-5.1,2.633,6.081,10.219)
    box(plaster,-24.768,-18.001,-5.1,-.864,3.469,6.141)
    clip(-24.768,-18.001,-5.1,2.633,-.5,10.219)
    box(render,-34.996,-25.11,-6.12,.644,-.43,8.379)
    box(brick,-42.711,-39.72,1.803,11.04,-.45,9.418,True)
    box(stone,-43.016,-34.84,-10.5,1.761,-.52,4.812,True)
    box(plaster,-42.551,-35.257,-7.51,1.24,4.8,12.07,True)
    box(stone,-40.729,-39.544,10.997,14.23,-.41,4.15)
    box(stone,-39.89,-39.623,1.722,11.3,-.62,3.311)
    box(stone,-26.365,-17.981,-.001,8.111,-.57,1.771)
    box(stone,-34.12,-26.281,-.52,1.92,-.5,1.614)

if __name__=="__main__":
    print("length, plateau, max grade",length,deck,max(-np.diff(levels)/np.diff(grid)))
    for s in [*range(0,60,2),gate0,gate1]:
        print(s,*(round(v,2) for v in at(s)),*[round(v,2) for v in at(s,-width(s))[:2]])
