"""P1-05B public circulation, in metres. World XY ground, Z up."""
import argparse
import geometry, street, alterations
from geometry import *

H,M,U=3.36,1.68,6.72

def floor(x,X,y,Y,h,mat=paving,lo=-.6,top=None):
    if not geometry.clay and (top is not None or mat in (paving,stone,limestone)):
        # Omit the hidden lid, with a separate top for running joints and contact shadows.
        clip(x,X,y,Y,lo,h)
        poly=[(x,y,h),(X,y,h),(X,Y,h),(x,Y,h)]
        if top and top[1]==16:
            # Hand-set borders meet the field without a decal or a second lid.
            # Each narrow strip has its own finish, the collision is continuous.
            side=(.713 if y==3 else .878)
            for l,r,tint in ((x,x+side-.109,'938880'),(x+side-.109,x+side-.076,'645c51'),
                             (x+side-.076,x+side,'b9ab91'),(x+side,X-side,None),
                             (X-side,X-side+.076,'b9ab91'),(X-side+.076,X-side+.109,'645c51'),
                             (X-side+.109,X,'928981')):
                m=top if tint is None else finish(tint,16,.827,top[3])
                face(m,[(l,y,h),(r,y,h),(r,Y,h),(l,Y,h)])
        else:face(top or finish(mat[0],22,mat[2],mat[3]),poly)
        base=[(u,v,lo) for u,v,_ in poly]
        face(mat,base[::-1])
        for j in range(4):
            face(mat,[base[j-1],base[j],poly[j],poly[j-1]])
    else:
        box(mat,x,X,y,Y,lo,h,True)

def ramp(x,X,y,Y,z,Z,m=None,base=-.44):
    prism(m,[(x,y),(X,y),(X,Y),(x,Y)],base,[z,z,Z,Z],True)
def return_bend(path,r,metal=zinc):
    # A welded pipe uses the same ring at adjacent segments, including the inside radius.
    axis=(1,0,0)
    for j,p in enumerate(path):
        tangent=norm(sub(path[min(len(path)-1,j+1)],path[max(0,j-1)]))
        side=cross(tangent,axis)
        normals=[add(mul(axis,cos(i*pi/6)),mul(side,sin(i*pi/6))) for i in range(12)]
        ring=[add(p,mul(n,r)) for n in normals]
        if j:
            for k in range(12):
                face(metal,[last[k-1],last[k],ring[k],ring[k-1]],
                     normals=[previous[k-1],previous[k],normals[k],normals[k-1]])
        last,previous=ring,normals

def stair(x,X,y,n,z,drop=.168,run=.30):
    Y=y+run*n
    main=y==0 and z==H
    metal=finish("d8b079",-2) if main else zinc
    ramp(x,X,y,Y,z,z-drop*n)
    # The ramp above is collision only. A closed, inset masonry core stops
    # sky being visible through the exposed flanks above the quay.
    depth=.66*drop
    lo=z-n*drop-.25
    prism(stone,[(x+.009,y),(X-.009,y),(X-.009,Y),(x+.009,Y)],
          lo,[z-depth,z-depth,z-n*drop-depth,z-n*drop-depth])
    for i in range(n):
        top=z-drop*(i+.5)
        a=y+run*i
        if not main or geometry.clay:
            edge(stone,x,X,a,a+run+.001,top-drop-.013,top,.012)
            box(limestone,x+.008,X-.008,a+run-.025,a+run+.012,top-.048,top-.012)
            continue
        # Ten granite treads above the original, continuous collision ramp.
        # A recessed dark bed is visible only in the joints. All noses finish
        # flush with the tread, so no thin overlapping stripes cross the flight.
        bed=finish("635d53",2,.49,1.24)
        box(bed,x,X,a+.011,a+run-.017,top-drop-.009,top-.054)
        cuts=[x]+[x+(X-x)*(j+.38*(i%2))/5 for j in range(1,5)]+[X]
        for j,(l,r) in enumerate(zip(cuts,cuts[1:])):
            tone=("777875","81807a","787974","7c7b75","777974")[(3*j+i)%5]
            m=finish(tone,17,.96,1.69)
            edge(m,l+.003,r-.003,a+.002,a+run-.003,top-drop-.008,top,.006)
            edge(finish("a9a599",2,.73,1.31),l+.004,r-.004,a+run-.002,a+run+.013,top-.038,top-.004,.004)
    for u in (x+.127,X-.127):
        # Bend the ends back into the post rather than leaving a cut pipe at the approach.
        for i in range(0,n+1,5):
            p=y+run*i
            v=z-drop*i
            tube(metal,(u,p,v-.102),(u,p,v+.88),.027,12)
            tube(brass,(u,p,v+.007),(u,p,v+.069),.046,12)
            if i in (0,n):
                side=-1 if i==0 else 1
                path=[(u,p,v+.888),(u,p+side*.124,v+.888)]
                path.extend((u,p+side*(.124+.067*sin(k*pi/9)),v+.821+.067*cos(k*pi/9)) for k in range(1,10))
                path.append((u,p,v+.754))
                return_bend(path,.032,metal)
                tube(brass,(u,p,v+.698),(u,p,v+.728),.031,12)
                tube(metal,(u,p,v+.814),(u,p,v+.892),.034,12)
        tube(metal,(u,y,z+.888),(u,Y,z-n*drop+.888),.033,12)
        if n>10:tube(steel,(u,y,z+.47),(u,Y,z-n*drop+.47),.021,9)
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
    # Separate the tree shadow and narrow shop threshold from the large
    # square. Equal heights across all joints, no stacked ground surfaces.
    if geometry.clay:floor(-18,23,-25,0,H)
    else:
        floor(-18,23,-25,-6.04,H)
        floor(-18,-6.35,-6.04,0,H)
        floor(4.97,23,-6.04,0,H)
        zone("Fork")
        floor(-6.35,4.97,-6.04,0,H,top=finish("aaa097",16,.92,2.347))
    # One-storey split: the right bypass stays at street level.
    zone("Fork")
    stair(-2.86,2.88,0,10,H)
    floor(-2.86,7.8,3,8,M,top=finish('9f9384',16,.96,2.347))
    box(stone,5.116,5.19,3.042,10.821,M-.019,3.032,True)
    floor(-2.86,-1.85,8,11,M)
    floor(1.081,7.8,8,11,M)
    floor(1.05,1.081,8,8.495,M)
    stair(-1.85,1.05,8,10,M)
    stair(3.31,7.173,11,10,M)
    floor(-1.85,1.05,11,14.4,0)
    floor(1.05,3.31,11,14.4,0)
    floor(3.31,7.8,14,14.4,0)
    floor(-6.35,-1.85,11,14.4,0)
    floor(-6.35,-2.86,0,11,H,stone)
    floor(2.88,7.8,0,3,H)
    # 2.4 m low tunnel, walls carry the brick dwelling independently of the bridge.
    for left,right,base in [(-6.33,-1.85,0),(1.05,3.31,0),(-1.85,1.05,4.32)]:
        if geometry.clay:
            box(brick,left,right,8.5,14.4,4.34 if left>0 else base,U-.07,True)
        elif left<0:
            box(brick,left,right,8.5,14.4,base,4.333,True)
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
    # Both handrails already follow the flight, including the exposed side.
    clip(-6.47,-6.34,10.87,18.1,0,5)
    # The top of the uphill sewing room carries the original flats.
    # Both the clay and detailed build share the doorway and walkable floor.
    alterations.shell()
    import hillside
    hillside.reach()
    zone("UpperLane")
    prism(stone,[(-6.35,0),(-6.13,0),(-6.13,10),(-6.35,10)],H,[H+.09,H+.09,4.4,4.4],True)
    # Keep the curb cap at a constant depth along the slope, including its exposed end.
    a=[(-6.372,-.019,H+.116),(-6.102,-.019,H+.116),(-6.102,10.024,4.456),(-6.372,10.024,4.456)]
    b=[(x,y,z-.058) for x,y,z in a]
    face(limestone,a);face(limestone,b[::-1])
    for i in range(4):face(limestone,[b[i-1],b[i],a[i],a[i-1]])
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
    # Preserve the original west boundary except at the two passages.
    for a,b in ((-25,8.548),(11.126,19.426),(22.963,25.7)):
        clip(-18,-17.86,a,b,-1,10)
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
    import waterside
    waterside.slip_stair()
    rail((5.13,3),(5.13,10.77),H)
    rail((5.13,10.76),(7.74,10.76),H)
    rail((2.84,0),(2.84,3),H)
    rail((2.84,2.93),(5.1,2.93),H)
    rail((10.55,10.78),(22.85,10.78),H)
    # Keep the pale soffit at street level. Split only the top finish at
    # the approach so sunlit floors retain joints and the stair stays open.
    deck=finish("918477",22,.75,2.391)
    walkway=finish("89918b",22,.62,2.373)
    floor(5.045,9.45,-3.55,11.06,U,limestone,6.36,deck)
    floor(12.03,22.81,-3.55,11.06,U,limestone,6.36,deck)
    floor(9.45,12.03,2.96,11.06,U,limestone,6.36,deck)
    floor(9.45,12.03,-3.55,-3.04,U,limestone,6.36,deck)
    if geometry.clay:box(plaster,7.63,9.1,-2.571,9.404,H,6.36,True)
    if geometry.clay:box(limestone,10.52,21.72,11.13,17.21,3.015,H,True)
    box(limestone,10.52,21.72,10.82,11.13,3.015,H)
    if geometry.clay:box(plaster,10.52,21.72,11,17.21,H,9.85,True)
    if geometry.clay:box(limestone,10.08,12.02,16.96,17.99,0,13.4,True)
    if geometry.clay:box(steel,10.66,18.26,10.85,13.22,0,2.95,True)
    for y in ((-1.78,3.28,9.88) if geometry.clay else ()):
        box(limestone,5.21,5.65,y,y+.5,H,6.37,True)
    # Bridge reach over the court. Store landing is on the west, separated from the flats.
    zone("Concourse")
    floor(-9.84,5.045,8.52,10.77,U,steel,6.405,walkway)
    box(glass,-9.63,7.714,10.77,10.8,U,U+2.72,True)
    # Standing bay. Recess the jambs so the bench is visible through the lower pane.
    for l,r in ((-9.63,-1.89),(1.39,5.146)):
        box(glass,l,r,8.5,8.53,U,U+2.72,True)
    floor(-1.9,1.39,7.81,8.52,U,steel,6.405,walkway)
    for x in (-1.91,1.366):
        box(steel,x,x+.03,7.81,8.534,U,U+2.72,True)
    box(glass,-1.9,1.39,7.81,7.838,U,U+2.72,True)
    box(steel,-1.912,1.409,7.79,8.42,U+2.71,U+2.84)
    for h in (6.688,8.999,9.365):
        box(steel,-1.89,1.391,7.766,7.92,h,h+.078)
    tube(brass,(-1.89,7.89,7.811),(1.39,7.89,7.811),.034)
    clip(-9.68,-9.54,8.5,10.85,U,U+2.8)
    box(steel,-9.76,7.766,8.42,10.86,U+2.71,U+2.84)
    # Upper public stair leads onto the bridge independently from staff rooms.
    ramp(9.45,12.03,-3.04,2.96,H,U,None,3.13)
    for i in range(20):
        edge(stone,9.45,12.03,-3.04+i*.3,-2.74+i*.3,3.33,H+.168*(i+.55))
    for x in (9.443,12.043):
        # A low continuous terrazzo upstand cuts the stair silhouette against
        # the sky. Fewer brackets, each anchored into the cap instead of air.
        rail_y=-3.04
        for lo,hi,w,m in ((-.119,.674,.077,limestone),(.674,.716,.086,stone),
                          (.559,.612,.083,finish("aa5d37",4,.31,1.45))):
            base=[(x-w,rail_y,H+lo),(x+w,rail_y,H+lo),(x+w,2.96,U+lo),(x-w,2.96,U+lo)]
            top=[(a,b,c+hi-lo) for a,b,c in base]
            face(m,top)
            face(m,base[::-1])
            for i in range(4):face(m,[base[i-1],base[i],top[i],top[i-1]])
        tube(zinc,(x,-3.14,H+.877),(x,3.07,U+.994),.042,12)
        for j in range(0,21,4):
            h=H+j*.168
            y=-3.04+j*.30
            tube(steel,(x,y,h+.702),(x,y,h+.932),.034)
            tube(brass,(x,y,h+.699),(x,y,h+.759),.05,10)
        clip(x-.032,x+.032,-3.039,2.955,H,U+.81)
    rail((9.42,-3.06),(9.42,2.94),U)
    rail((12.07,-3.06),(12.07,2.94),U)
    rail((5.14,-3.43),(22.8,-3.43),U)
    rail((7.74,10.91),(22.85,10.91),U)
    rail((5.14,-3.4),(5.14,5.421),U)
    waterside.bridge_turn(geometry.clay)

    rail((22.763,-3.46),(22.763,10.9),U)
    # Ice cafe frontage and station
    zone("Arcade")
    box(plaster,-16,-7.32,-20.2,-2.1,H+3.58,14.01,True)
    if geometry.clay:
        import arcade,turning
        arcade.restaurant_structure()
        turning.shop_structure()
    box(plaster,-7.32,-4.54,-20.2,-2.1,H+3.58,14.01,True)
    for j in range(6):
        y=-20+j*3.45
        box(jade if geometry.clay else None,-4.9,-4.56,y,y+.39,H,H+3.595,True)
    box(plaster,8.6,23,-25,-6,H,14.23,True)
    if geometry.clay:
        box(plaster,-18,23,-25,-23.1,H,11.71,True)
    else:
        box(plaster,-18,-4.53,-29.81,-23.1,H,11.71,True)
        box(plaster,5.23,8.606,-29.81,-23.1,H,11.71,True)
        box(plaster,-4.53,5.23,-29.81,-23.1,H+4.763,11.71,True)
        floor(-18,-9.6,0,.061,H)
        box(steel,-17.86,-17.68,-22.96,.071,H,6.444,True)
        box(plaster,-20.47,-17.818,-23.04,.081,6.438,12.271,True)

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
        alterations.furnish(data)
        import turning
        turning.shop_shell(data)
        turning.flats(data)
        import living
        living.home()
        ferry.terminal(data)
        import river
        river.shore(data)
        living.paper_rack()
        import arcade
        arcade.arcade(data)
        import quayside
        quayside.port()
        quayside.arcade_side()
        import bank_house
        bank_house.dress(data)
        import printworks
        printworks.dress(data)
        import west_bank
        west_bank.dress(data)
    from indirect import bake_views
    import river_field
    river_field.bake(a.out)
    bake_views(a.out,a.samples)
    save(a.out,a.samples)
