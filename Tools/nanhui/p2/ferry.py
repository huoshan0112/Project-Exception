"""Restored ferry. The clock sits at the tangent of the long curved facade."""
from geometry import *
from street import Front,sign,inject,pot,foliage

def circle(x,y,z,r,depth,mat):
    tube(mat,(x,y,z),(x,y+depth,z),r,48)
def clock():
    zone("Clock")
    a=11.71
    y=18.61
    z=11.98
    pad(limestone,10.49,12.93,16.89,y,0,13.65,.092,True)
    for j in range(16):
        x=10.578+.144*j
        box(plaster,x,x+.103,y-.003,y+.048,.15,13.634)
        for u in (10.48,12.94):
            if j<10:
                v=17.01+j*.15
                box(limestone,u-.037,u+.037,v,v+.098,.151,13.627)
    circle(a,y+.049,z,1.089,.107,teak)
    circle(a,y+.157,z,1.051,.036,ink)
    circle(a,y+.197,z,.996,.035,finish("f7ecdb",-5,.89))
    for j in range(60):
        ang=pi*j/30
        def point(r,v):return a+r*sin(ang),y+v,z+r*cos(ang)
        major=j%5==0
        tube(ink,point(.82 if major else .93,.244),point(.974,.244),.026 if major else .009,5)
    for hour,r,w,d in [(0,.872,.022,.28),(8,.679,.04,.341)]:
        angle=-pi*hour/6
        tube(ink,(a,y+d,z),(a+r*sin(angle),y+d,z+r*cos(angle)),w)
    circle(a,y+.234,z,.087,.145,brass)
    for h in (.05,.45):
        box(stone,10.44,13,16.84,y+.07,h,h+.17)
    for x in (10.6,12.65):pot(x,19.2,.01,.44)

def supports():
    zone("Pier")
    for x in (14.96,20.65):
        for end in (-1,1):
            a=x+end*1.16
            p=[(x-.285,16.89,0),(x+.285,16.89,0),(a+.367,16.89,3.147),(a-.367,16.89,3.147)]
            q=[(xx,17.72,z) for xx,y,z in p]
            face(limestone,p,True);face(limestone,q[::-1],True)
            for j in range(4):face(limestone,[p[j-1],q[j-1],q[j],p[j]],True)
        pad(stone,x-.48,x+.48,16.83,17.79,0,.22,.04,True)
    # The quay post lands next to the model gallery. Its cap carries
    # the inner beam and opens the diagonal view beneath the bridge.
    for x,y in ((5.5,-1.4),(5.5,3.58),(6.972,8.432)):
        for d in (-1,1):
            p=[(x-.265,y-.203,3.36),(x-.265,y+.203,3.36),
               (x-.265,y+d*.933+.223,6.36),(x-.265,y+d*.933-.223,6.36)]
            q=[(x+.265,t,z) for _,t,z in p]
            face(limestone,p[::-1]);face(limestone,q)
            for j in range(4):face(limestone,[p[j],q[j],q[j-1],p[j-1]])
        clip(x-.31,x+.23,y-.28,y+.28,3.36,6.34)
        pad(stone,x-.295,x+.292,y-.243,y+.243,3.359,3.506,.018)
        pad(orange,x-.291,x+.288,y-.244,y+.244,3.496,3.538,.016)
    for y in (7.519,9.363):
        box(limestone,5.033,7.627,y-.242,y+.242,6.163,6.37)
        box(stone,5.071,7.544,y-.204,y+.204,6.127,6.165)
    for x in (5.258,5.436,7.245,7.423):
        box(finish("80634b",3,.444,1.53),x,x+.095,-3.444,7.256,6.279,6.365)
    for y in (-1.74,3.28,7.9):
        box(shine,6.34,6.57,y-.117,y+.117,6.326,6.361)
    box(orange,5.014,5.061,-3.52,8.45,6.395,6.452)
    import waterside
    waterside.gallery()
    waterside.canopy()

def ribbon():
    zone("TerminalHull")
    # Radiused end of a pier projecting over the public arcade.
    def rim(r):
        points=[(10.5,10.86),(21.38+r,10.86)]
        points.extend((21.38+r*cos(a*pi/36),15.82+r*sin(a*pi/36)) for a in range(19))
        points.append((10.5,15.82+r))
        return points
    for radius,mat,z,Z in [(3.55,limestone,3.06,3.38),(3.559,orange,3.074,3.137),(3.49,stone,3.374,3.495),
                             (3.38,limestone,3.496,3.87),(3.53,limestone,9.31,9.72),
                             (3.554,plaster,9.71,9.855),(3.373,teak,9.232,9.309)]:
        prism(mat,rim(radius),z,Z)
    points=rim(2.58)
    for k in range(1,len(points)-1):
        a,b=points[k:k+2]
        length=hypot(a[0]-b[0],a[1]-b[1])
        n=max(1,int(length/1.18))
        for j in range(n):
            x=a[0]+(b[0]-a[0])*j/n;y=a[1]+(b[1]-a[1])*j/n
            tube(steel,(x,y,3.845),(x,y,9.26),.067 if k>=19 else .041,7)
        beam(glass,a,b,.019,3.846,9.261,True)
        for z in (3.88,4.76,7.23,8.79,9.175):beam(steel,a,b,.125,z,z+.066)
    box(steel,10.512,10.62,11.1,18.31,3.37,9.32,True)
    west=Front(10.512,16.84,-pi/2)
    for u in (1.32,4.081):
        west.window(u,2.427,4.195,3.226,3,steel,limestone)
        west.window(u,2.427,7.52,1.341,3,steel,limestone)
    box(plaster,10.48,23.82,10.93,11.065,3.65,9.32,True)
    for i in range(31):
        x=10.66+i*.41
        box(wood,x,x+.111,11.12,18.16,9.02,9.256)
    for i in range(6):
        x=12.64+i*1.6
        box("896741",x,x+.21,11.09,11.294,4.01,8.67)
        tube(ink,(x,14.4,9.2),(x,14.4,7.41),.016,6)
        tube(shine,(x,14.4,7.36),(x,14.4,7.52),.266,12,.093)
        for j in range(4):
            box(wood,x,x+1.47,15.43+j*.13,15.54+j*.13,4.321,4.38)
            box(wood,x,x+1.47,15.41,15.49,4.45+j*.117,4.544+j*.117)
        for u in [x+.22,x+1.24]:
            box(ink,u,u+.042,15.514,15.86,3.85,4.33)
    for x in (12.16,16.84,21.49):pot(x,17.21,3.87,.376)
    for j in range(6):
        box(shine,11.24+2.066*j,11.418+2.066*j,16.1,16.24,3.03,3.066)
    # The continuous parapet now follows the flare of the exterior stair.
    box(limestone,10.36,10.56,10.82,16.92,0,3.72,True)
    box(orange,10.316,10.394,10.84,16.89,3.57,3.656)

def counter(data):
    zone("Ticket")
    f=Front(22.79,13.14,pi)
    # The public service openings occupy the depth of the existing facade only.
    # Leave the future P3 back rooms closed. The counter separates the queue.
    f.B(plaster,0,12.13,-2.275,-.916,0,2.989,True)
    f.B(stone,0,12.13,-.92,.002,0,.922,True)
    f.B(plaster,0,12.13,-.919,.001,2.079,2.989,True)
    for u,U in ((0,.63),(2.543,2.984),(4.894,5.992),(7.901,12.13)):
        f.B(plaster,u,U,-.917,.003,.917,2.085,True)
    for x in (0,5.36,10.09):
        f.B(limestone,x,x+.35,.028,.252,0,3.042)
        for j in range(6):f.B(plaster,x+.047*j,x+.033+.047*j,.246,.284,.19,2.94)
    f.B("21395b",.53,4.91,.009,.26,2.23,2.88)
    sign(f,"江湾渡口",1.54,.28,2.799,.495)
    for index,x in enumerate((.59,2.94,5.95)):
        f.B("a0825a",x+.013,x+1.979,-.915,-.803,1,2.086)
        for h in (1.366,1.737,2.023):
            f.B(wood,x+.032,x+1.969,-.83,-.572,h,h+.036)
            if h<2:
                for j in range(7):
                    if (j+2*index+int(h*7))%6==2:continue
                    u=x+.09+.257*j
                    f.B(("d8c69a","947659","86a397")[(j+int(x))%3],u,u+.23,-.793,-.59,h+.04,h+.238)
                    f.B("f7eccc",u+.065,u+.156,-.597,-.581,h+.137,h+.189)
        f.B(wood,x+.034,x+1.964,-.829,.045,.894,.954)
        # An indirect strip sits behind the timber fascia, clear of the transom.
        f.B(teak,x+.067,x+1.926,-.267,-.191,1.941,2.082)
        f.B(finish("ffdfb3",-5,.89),x+.236,x+1.749,-.48,-.316,2.012,2.059)
        for u in (x+.046,x+1.151,x+1.954):
            f.B(steel,u-.026,u+.024,-.05,.101,.911,2.121)
            f.B(brass,u-.008,u+.008,.088,.107,1.013,2.022)
        for h in (1.113,1.819,2.036):f.B(steel,x+.032,x+1.972,-.043,.089,h,h+.043)
        f.B(glass,x+.072,x+1.929,.031,.049,1.16,2.037)
        f.B(ink,x+.767,x+1.063,-.36,-.069,.947,1.167)
        f.B("cfd2c6",x+1.279,x+1.726,-.421,-.063,.944,1.024)
        # Folded blue timetables in a clear holder, off the sliding tray.
        for j in range(3-index):
            a=x+.209+j*.163
            f.B(cream,a,a+.143,.157,.206,.964,1.179+.041*(j%2))
            f.B("204675",a+.002,a+.141,.204,.212,1.09,1.164+.039*(j%2))
        f.B(glass,x+.175,x+.714,.213,.233,.965,1.071)
        f.B(brass,x+.291,x+1.12,.112,.437,.963,.976)
        if index==1:
            # Mount the closed-window board in front of the bronze mullion.
            f.B(steel,x+.079,x+1.902,.098,.142,1.247,1.752)
            for j in range(4):
                f.B(limestone,x+.224,x+1.194+.113*j,.139,.155,1.337+j*.091,1.364+j*.091)
        elif index==2:
            for i in range(5):
                a=x+.453+i*.062
                f.B(cream,a,a+.052,-.56,-.402,.943,1.149+.038*sin(i))
            f.B(wood,x+1.291,x+1.817,.212,.334,.966,1.199)
            f.B("e3c798",x+1.31,x+1.796,.331,.349,.994,1.156)
            for i in range(3):
                f.B(steel,x+1.38,x+1.703,.341,.352,1.026+i*.043,1.036+i*.043)
        f.B(wood,x-.06,x+2.08,.03,.519,.883,.969,True)
        f.B(stone,x-.065,x+2.09,.003,.12,.018,.81)
    f.light(5.53,.32,1.83)
    f.window(9.1,1.62,.18,2.295,2)
    for x in (12.58,14.56,16.54):
        for y in (14.13,14.97):
            tube(zinc,(x,y,0),(x,y,.939),.048)
            tube(zinc,(x,y,0),(x,y,.067),.112)
        tube(zinc,(x,14.13,.94),(x,14.97,.94),.04)
        clip(x-.051,x+.051,14.11,15,0,.95)
    # Near props come from the reduced P0 glTF pair, rebuilt at this station's ceiling height.
    inject(data,"Prop",(18.34,14.41,0),.945,pi)
    clip(19.43,20.31,14.71,15.54,0,.357)
    for x in (12.79,18.91,22.06):pot(x,13.97,0,.27)

def terminal(data):
    supports()
    counter(data)
    ribbon()
    clock()
