"""Three-sided news counter between the stairs and the quay."""
from street import *
from living import blind

enamel=finish("386867",4,.27,1.64)
oak=finish("a2653c",3,.59,1.38)
light=finish("e7d4af",2,.22,1.1)
paper=("d8c9a9","e6dfcd","c4bba2","c9c6b3","e7d9bf")
tones=("904538","447074","c78336","365265","688069","6d3941")

def imprint(corners,k):
    u,v=(k%4)*256,(k%12//4)*336
    uv=[((u+x)/1024,(v+y)/1024) for x,y in ((6,6),(250,6),(250,330),(6,330))]
    face(finish(tones[k%6],-13),corners,uv=uv)

def cover(f,x,X,d,z,h,k):
    imprint([(*f.xy(a,d),b) for a,b in ((x,z),(X,z),(X,h),(x,h))],k)

def bundle(f,u,d,z,n,kind):
    # Folded broadsheet bundles with thumbed edges, ink blocks and string.
    b=f.B
    for j in range(n):
        h=z+.018*j
        x=u+.012*sin(j*4)
        b(paper[j%5],x,x+.371,d,d+.247,h,h+.016)
    h+=.016
    imprint([(*f.xy(x+i,d+j),h+.0015) for i,j in
             ((.012,.237),(.356,.237),(.356,.011),(.012,.011))],kind+6)
    if n>4:
        for s in (.083,.291):
            b("866443",u+s,u+s+.01,d-.003,d+.25,z,h+.006)

def editions(f,u,d,z,n,k):
    b=f.B
    for i in range(n):
        x=u+i*.291
        h=z+.38+.034*cos(i+k)
        b(paper[(i+2*k)%5],x,x+.264,d,d+.068,z,h)
        cover(f,x,x+.264,d+.071,z+.004,h,(i*5+k*7)%12)
    f.pipe(brass,u-.033,d+.098,z+.109,u+n*.291,d+.098,z+.109,.012)

def open_counter():
    clip(.32,3.18,16.63,18.98,0,2.76)
    box(dark,.32,3.18,16.63,18.98,0,.099)
    for x,X,y,Y in ((.32,3.18,16.63,17.128),(.32,3.18,18.535,18.98),
                     (.32,.773,17.128,18.535),(2.712,3.18,17.128,18.535)):
        box(enamel,x,X,y,Y,.099,.854)
    # The backing board stops at the soffit. Extending to the roof made two
    # coplanar colours at x=3.18 and flickered from across the gangway.
    box(oak,3.06,3.18,16.63,18.98,.854,2.564)
    box(cream,.32,3.18,16.63,18.98,2.564,2.782)
    edge(limestone,.179,3.31,16.29,19.22,2.747,2.932)
    edge(jade,.121,3.375,16.23,19.258,2.915,3.024)
    # One plywood counter carrying the window tracks on three sides.
    pad(oak,.103,3.201,16.352,17.193,.849,.931,.072)
    pad(oak,.103,3.201,18.457,19.186,.849,.931,.072)
    for x,X in ((.103,.87),(2.677,3.201)):
        box(oak,x,X,17.193,18.457,.849,.931)
    # An iron screw stool sits in the clear 1.80 by 1.26 m well.
    for i in range(4):
        a=i*pi/2+.22
        tube(ink,(1.92,17.95,.468),(1.92+.27*cos(a),17.95+.27*sin(a),.093),.019)
    tube(zinc,(1.92,17.95,.395),(1.92,17.95,.624),.046,12)
    tube(teak,(1.92,17.95,.619),(1.92,17.95,.673),.22,24)
    front=Front(.32,16.63)
    alley=Front(.32,18.98,-pi/2)
    water=Front(3.18,18.98,pi)
    for f,width in ((front,2.86),(alley,2.35),(water,2.86)):
        b=f.B
        b(dark,-.02,width+.02,-.02,.046,.048,.147)
        for i in range(5):
            u=.048+width*i*.2
            b(steel,u,u+width*.2-.096,0,.019,.198,.767)
            b(enamel,u+.03,u+width*.2-.127,.016,.03,.236,.735)
        b(brass,.071,width-.071,.084,.122,.927,.948)
        b(steel,.074,width-.074,-.109,.043,2.118,2.175)
        b(enamel,.069,width-.069,-.103,.049,2.517,2.603)
        b(glass,.076,width-.076,-.043,-.023,2.171,2.52)
        for j in range(1,5):
            u=j*width/5
            b(enamel,u-.023,u+.023,-.068,.023,2.166,2.524)
    for x in (.316,3.055):
        for y in (16.626,18.855):
            box(enamel,x,x+.132,y,y+.132,.929,2.565)
            for z in (.931,2.053):
                box(brass,x-.009,x+.141,y-.009,y+.141,z,z+.042)
    # Stacked sliding panes, leaving the service openings uncovered.
    for f,u,w in ((front,1.907,.794),(alley,.143,.598),(water,.166,.717)):
        for j in range(2):
            d=-.051*j
            x=u-.079*j if f==front else u+.081*j
            f.B(glass,x,x+w,d-.026,d-.013,.953,2.133)
            for p in (x,x+w):
                f.B(steel,p,p+.039,d-.043,d,.941,2.14)
            for h in (.941,2.081):
                f.B(enamel,x,x+w,d-.044,d,h,h+.041)
            f.pipe(brass,x+w-.041,d+.015,1.244,x+w-.041,d+.015,1.481,.015)
    # Shelves are visible past the point of sale and through the lane.
    wall=Front(3.06,18.951,-pi/2)
    for k in range(3):
        h=.953+.484*k
        wall.B(teak,.065,2.253,.019,.248,h,h+.047)
        editions(wall,.128,.081,h+.047,7,k)
    for i in range(3):
        bundle(alley,.93+.428*i,-.084,.933,(3,5,9)[i],i)
    front.B(oak,1.661,2.754,.046,.257,.322,.378)
    editions(front,1.756,.087,.378,3,4)
    bundle(front,1.014,-.105,.934,6,0)
    bundle(water,1.173,-.146,.933,5,3)
    # A green tea flask, porcelain cups and a small till with brass pulls.
    for r,s,z,h,m in ((.097,.097,.931,.99,zinc),(.094,.094,.99,1.252,enamel),
                       (.094,.065,1.252,1.304,enamel),(.065,.065,1.304,1.374,cream)):
        tube(m,(.593,16.878,z),(.593,16.878,h),r,14,s)
    for x in (.698,.795):
        tube(light,(x,16.653,.932),(x,16.653,1.061),.041,12,.054)
        tube("7d4228",(x,16.653,1.059),(x,16.653,1.064),.044,12)
    pad(steel,1.881,2.238,16.793,17.185,.934,1.041)
    pad(oak,1.906,2.215,16.82,17.151,1.041,1.148)
    for j in range(3):
        tube(brass,(1.963+.095*j,16.829,1.087),(1.963+.095*j,16.784,1.087),.021)
    for x,y in ((1.148,17.354),(2.39,18.365)):
        tube(ink,(x,y,2.565),(x,y,2.382),.013)
        tube(enamel,(x,y,2.215),(x,y,2.395),.193,20,.046)
        tube(shine,(x,y,2.178),(x,y,2.213),.102,16,.173)
    alley.awning(.025,2.32,2.652,.452,steel)
    blind(water,1.759,.947,2.557,.832,.063)
    front.awning(-.025,2.93,2.684,.816,"ad5737")
    # Porcelain sign set into the fascia, readable in the shadow of the passage.
    front.B(enamel,.481,2.379,.831,.867,2.197,2.434)
    sign(front,"江湾报刊亭",.916,.886,2.425,.216)
    water.B(steel,.525,2.35,.047,.103,2.182,2.531)
    sign(water,"江湾报刊亭",.674,.125,2.502,.294)
