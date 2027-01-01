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
    for y in (-1.4,3.58,9.75):
        for d in (-1,1):
            p=[(5.235,y-.203,3.36),(5.235,y+.203,3.36),(5.235,y+d*.933+.223,6.36),(5.235,y+d*.933-.223,6.36)]
            q=[(5.765,t,z) for _,t,z in p]
            face(limestone,p[::-1]);face(limestone,q)
            for j in range(4):face(limestone,[p[j],q[j],q[j-1],p[j-1]])
        clip(5.19,5.73,y-.28,y+.28,3.36,6.34)
    for y in (-1.74,3.28,7.9):
        box(shine,6.34,6.57,y-.117,y+.117,6.326,6.361)
    box(orange,5.014,5.061,-3.52,8.45,6.395,6.452)
    hall=Front(7.63,10,-pi/2)
    for j in range(4):hall.window(1.5+2.92*j,2.67,3.74,2.28,3)
    for y in (-1.47,5.695,9.49):pot(7.1,y,3.365,.284)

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
    # Thin vertical fins soften the exposed edge of the stair.
    for i in range(20):
        y=10.85+i*.3
        h=3.36-.168*(i+.5)
        box(limestone,7.58,7.83,y,y+.301,-.041,h+.44)
        edge(stone,7.548,7.851,y,y+.301,h+.44,h+.53)
    clip(7.57,7.827,10.85,16.78,0,3.692)
    box(limestone,10.36,10.56,10.82,16.92,0,3.72,True)
    box(orange,10.316,10.394,10.84,16.89,3.57,3.656)

def counter(data):
    zone("Ticket")
    box(plaster,10.66,22.79,10.865,13.14,0,2.989,True)
    f=Front(22.79,13.14,pi)
    for x in (0,5.36,10.09):
        f.B(limestone,x,x+.35,.028,.252,0,3.042)
        for j in range(6):f.B(plaster,x+.047*j,x+.033+.047*j,.246,.284,.19,2.94)
    f.B("21395b",.53,4.91,.009,.26,2.23,2.88)
    sign(f,"江湾渡口",1.54,.28,2.799,.495)
    for x in (.59,2.94,5.95):
        f.window(x+1,1.91,.91,1.18,2,steel,stone)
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
