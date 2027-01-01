"""P1-05B public circulation, in metres. World XY ground, Z up."""
import argparse
import geometry, street
from geometry import *

H,M,U=3.36,1.68,6.72

def floor(x,X,y,Y,h,mat=paving,lo=-.6):
    if not geometry.clay and mat in (paving,stone,limestone):
        # Omit the hidden lid, with a separate top for running joints and contact shadows.
        clip(x,X,y,Y,lo,h)
        poly=[(x,y,h),(X,y,h),(X,Y,h),(x,Y,h)]
        face(finish(mat[0],12,mat[2],mat[3]),poly)
        base=[(u,v,lo) for u,v,_ in poly]
        face(mat,base[::-1])
        for j in range(4):
            face(mat,[base[j-1],base[j],poly[j],poly[j-1]])
    else:
        box(mat,x,X,y,Y,lo,h,True)

def ramp(x,X,y,Y,z,Z,m=None,base=-.44):
    prism(m,[(x,y),(X,y),(X,Y),(x,Y)],base,[z,z,Z,Z],True)
def stair(x,X,y,n,z,drop=.168,run=.30):
    Y=y+run*n
    ramp(x,X,y,Y,z,z-drop*n)
    for i in range(n):
        top=z-drop*(i+.5)
        a=y+run*i
        edge(stone,x,X,a,a+run+.001,top-drop-.013,top,.012)
        box(limestone,x+.008,X-.008,a+run-.025,a+run+.012,top-.048,top-.012)
    for u in (x+.104,X-.104):
        tube(zinc,(u,y-.21,z+.84),(u,y+n*run+.21,z-n*drop+.84),.034,10)
        for i in range(0,n+1,5):
            p=y+run*i
            tube(zinc,(u,p,z-drop*i-.12),(u,p,z-drop*i+.842),.024)
def rail(a,b,h,solid=True):
    length=hypot(b[0]-a[0],b[1]-a[1])
    for i in range(int(length/1.45)+2):
        t=i/(int(length/1.45)+1)
        x=a[0]*(1-t)+b[0]*t;y=a[1]*(1-t)+b[1]*t
        tube(steel,(x,y,h),(x,y,h+1),.038)
    for z in (.19,.47,.74,1):
        tube(zinc,(*a,h+z),(*b,h+z),.037 if z==1 else .015)
    if solid:beam(None,a,b,.09,h,h+1,True)

def section():
    zone("Approach")
    floor(-18,23,-25,0,H)
    # One-storey split: the right bypass stays at street level.
    zone("Fork")
    stair(-2.86,2.88,0,10,H)
    floor(-2.86,7.8,3,8,M)
    box(stone,5.08,5.19,3.01,10.853,H-1.74,H-.23,True)
    floor(-2.86,-1.85,8,11,M)
    floor(1.05,7.8,8,11,M)
    stair(-1.85,1.05,8,10,M)
    stair(3.31,7.8,11,10,M)
    floor(-1.85,1.05,11,14.4,0)
    floor(1.05,3.31,11,14.4,0)
    floor(3.31,7.8,14,14.4,0)
    floor(-6.35,-1.85,11,14.4,0)
    floor(-6.35,-2.86,0,11,H,stone)
    floor(2.88,7.8,0,3,H)
    # 2.4 m low tunnel, walls carry the brick dwelling independently of the bridge.
    for left,right,base in [(-6.33,-1.85,0),(1.05,3.31,0),(-1.85,1.05,4.32)]:
        box(brick,left,right,8.5,14.4,base,U-.07,True)
    box(brick,-6.33,3.31,10.81,14.4,U-.07,12.67,True)
    box(brick,-6.33,3.31,8.5,10.81,9.48,12.67,True)
    box(plaster,-2.04,1.23,8.32,8.54,4.16,4.62,True)
    for x in [-2.05,1.04]:
        box(stone,x,x+.21,8.29,8.54,1.25,4.18,True)
    # Low retaining edge below the fig. Bench is recessed off the route.
    box(stone,-3.06,-2.82,.06,8.48,1.51,H+.17,True)
    edge(limestone,-3.09,-2.78,.05,8.51,H+.16,H+.23)

    clip(-2.84,-2.29,4.01,6.12,M,M+.93)
    if geometry.clay:tube(bark,(-4.04,4.24,H),(-3.86,4.71,10),.68,14,.35)
    clip(-5.85,-4.49,3.72,5.13,H,H+4)
    # Continuous side lane on a separate slope. A high court and public return.
    zone("UpperLane")
    ramp(-9.6,-6.35,0,10,H,4.2,asphalt)
    floor(-9.6,-6.35,10,11,4.2,asphalt)
    stair(-9.6,-6.35,11,25,4.2)
    floor(-9.6,-6.35,18.5,20,0)
    rail((-6.42,11),(-6.42,16.1),1.55,False)
    clip(-6.47,-6.34,10.87,18.1,0,5)
    box(plaster,-18,-9.6,.06,8.17,H,13.04,True)
    box(finish("b9c0ae",5,.18,3),-17,-9.6,8.17,18.5,0,14.68,True)
    prism(stone,[(-6.35,0),(-6.13,0),(-6.13,10),(-6.35,10)],H,[H+.09,H+.09,4.4,4.4],True)
    prism(limestone,[(-6.37,0),(-6.1,0),(-6.1,10),(-6.37,10)],H+.041,[H+.116,H+.116,4.456,4.456])
    floor(-18,-9.6,18.5,20,0)
    floor(-6.35,7.8,14.4,20,0)
    # Quay low lane, river wall. No public path depends on a turnstile.
    zone("Wharf")
    floor(-18,24,20,25.7,0)
    rail((-17.9,25.54),(15.88,25.54),0)
    rail((18.07,25.54),(23.94,25.54),0)
    for x in (15.88,18.07):
        clip(x-.053,x+.053,25.52,30.6,-.21,1.05)
    ramp(15.8,18.16,25.65,30.62,0,-.154,dark,-.25)
    clip(9.73,27.92,30.43,34.62,-.36,-.163)
    for a,b in [((9.8,30.55),(15.88,30.55)),((18.07,30.55),(27.82,30.55)),
                ((9.8,30.55),(9.8,34.5)),((27.82,30.55),(27.82,34.5)),((9.8,34.5),(27.82,34.5))]:
        rail(a,b,-.163)
    if geometry.clay:box(stone,9.73,27.92,30.43,34.62,-.36,-.163)
    clip(-18,-17.86,-25,25.7,-1,10)
    clip(22.86,23,-25,20,-1,11)
    clip(23.8,24,20,25.7,-1,10)
    clip(-18,23,-25,-24.85,0,10)
    box(sea,-440,440,25.69,370,-1.19,-1.02)
    box(sea,-440,-17.99,-125,25.69,-1.19,-1.02)
    box(sea,23.99,440,-125,25.69,-1.19,-1.02)
    box(dark,-18,24,25.4,25.69,-1.45,-.01)
    # Station height, lower promenade, free outer stair and gallery facing the landing.
    zone("Terminal")
    floor(7.8,23,0,20,0)
    floor(7.8,23,0,10.85,H,limestone,3.025)
    floor(5.08,7.8,3,10.85,H,limestone,3.023)
    stair(7.8,10.45,10.85,20,H)
    rail((5.13,3),(5.13,10.77),H)
    rail((5.13,10.76),(7.74,10.76),H)
    rail((2.84,0),(2.84,3),H)
    rail((2.84,2.93),(5.1,2.93),H)
    rail((10.55,10.78),(22.85,10.78),H)
    box(limestone,5.045,9.45,-3.55,11.06,6.36,U,True)
    box(limestone,12.03,22.81,-3.55,11.06,6.36,U,True)
    box(limestone,9.45,12.03,2.96,11.06,6.36,U,True)
    box(limestone,9.45,12.03,-3.55,-3.04,6.36,U,True)
    box(plaster,7.63,7.99,-2,9.96,H,6.36,True)
    if geometry.clay:box(limestone,10.52,21.72,11.13,17.21,3.015,H,True)
    box(limestone,10.52,21.72,10.82,11.13,3.015,H)
    if geometry.clay:box(plaster,10.52,21.72,11,17.21,H,9.85,True)
    if geometry.clay:box(limestone,10.08,12.02,16.96,17.99,0,13.4,True)
    if geometry.clay:box(steel,10.66,18.26,10.85,13.22,0,2.95,True)
    for y in ((-1.78,3.28,9.88) if geometry.clay else ()):
        box(limestone,5.21,5.65,y,y+.5,H,6.37,True)
    # Bridge reach over the court. Store landing is on the west, separated from the flats.
    zone("Concourse")
    floor(-9.84,5.045,8.52,10.77,U,steel,6.405)
    box(glass,-9.63,5.09,10.77,10.8,U,U+2.72,True)
    # Standing bay. Recess the jambs so the bench is visible through the lower pane.
    for l,r in ((-9.63,-1.89),(1.39,5.09)):
        box(glass,l,r,8.5,8.53,U,U+2.72,True)
    floor(-1.9,1.39,7.81,8.52,U,steel,6.405)
    for x in (-1.91,1.366):
        box(steel,x,x+.03,7.81,8.534,U,U+2.72,True)
    box(glass,-1.9,1.39,7.81,7.838,U,U+2.72,True)
    box(steel,-1.912,1.409,7.79,8.42,U+2.71,U+2.84)
    for h in (6.688,8.999,9.365):
        box(steel,-1.89,1.391,7.766,7.92,h,h+.078)
    tube(brass,(-1.89,7.89,7.811),(1.39,7.89,7.811),.034)
    clip(-9.68,-9.54,8.5,10.85,U,U+2.8)
    box(steel,-9.76,5.07,8.42,10.86,U+2.71,U+2.84)
    # Upper public stair leads onto the bridge independently from staff rooms.
    ramp(9.45,12.03,-3.04,2.96,H,U,None,3.13)
    for i in range(20):
        edge(stone,9.45,12.03,-3.04+i*.3,-2.74+i*.3,3.33,H+.168*(i+.55))
    for x in (9.443,12.043):
        tube(zinc,(x,-3.14,H+.933),(x,3.07,U+.933),.042,12)
        for j in range(21):
            h=H+j*.168
            y=-3.04+j*.30
            tube(steel,(x,y,h-.051),(x,y,h+.93),.023)
        clip(x-.032,x+.032,-3.039,2.955,H,U+.81)
    rail((9.42,-3.06),(9.42,2.94),U)
    rail((12.07,-3.06),(12.07,2.94),U)
    rail((5.14,-3.43),(22.8,-3.43),U)
    rail((5.14,10.91),(22.85,10.91),U)
    rail((5.14,-3.4),(5.14,8.42),U)
    rail((5.14,10.77),(5.14,10.91),U)
    rail((22.763,-3.46),(22.763,10.9),U)
    # Ice cafe frontage and station
    zone("Arcade")
    box(plaster,-16,-7.32,-20.2,-2.1,H if geometry.clay else H+3.58,14.01,True)
    box(plaster,-7.32,-4.54,-20.2,-2.1,H+3.58,14.01,True)
    for j in range(6):
        y=-20+j*3.45
        box(jade if geometry.clay else None,-4.9,-4.56,y,y+.39,H,H+3.595,True)
    box(plaster,8.6,23,-25,-6,H,14.23,True)
    box(plaster,-18,23,-25,-23.1,H,11.71,True)

if __name__=="__main__":
    arg=argparse.ArgumentParser()
    arg.add_argument("out",type=Path)
    arg.add_argument("--clay",action="store_true")
    arg.add_argument("--samples",type=int,default=0)
    a=arg.parse_args()
    geometry.clay=a.clay
    section()
    if not geometry.clay:
        import ferry
        data=np.load(a.out/"workshop.npz")
        street.finish_street(data)
        ferry.terminal(data)
        import river
        river.shore(data)
        import arcade
        arcade.arcade()
    from indirect import bake_views
    bake_views(a.out,a.samples)
    save(a.out,a.samples)
