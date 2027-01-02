"""Details seen looking back from the gangway towards 12 and 05B."""
from geometry import *

iron=finish("49504a",4,.31,.59)
alloy=finish("a7aaa3",-2)
rope=finish("be9f69",3,.44,.36)
rubber=finish("383833",0,.27,.791)
paint=finish("dd9d36",4,.14,.8)


def hoop(x,y,z,r,t,m,rings=22,buoy=False):
    for i in range(rings+1):
        a=i*2*pi/rings
        center=(x+cos(a)*r,y,z+sin(a)*r)
        normals=[(cos(a)*cos(j*pi/4),sin(j*pi/4),sin(a)*cos(j*pi/4)) for j in range(8)]
        row=[add(center,mul(v,t)) for v in normals]
        if i:
            mat=cream if buoy and (i+1)%(rings//4)<2 else m
            for j in range(8):
                face(mat,[prev[j-1],prev[j],row[j],row[j-1]],normals=[pn[j-1],pn[j],normals[j],normals[j-1]])
        pn,prev=normals,row


def turns(x,y,z,n):
    # A continuous helical line wound around the bollard.
    for i in range(n*17+1):
        a=i*2*pi/17
        c=(x+.163*cos(a),y+.163*sin(a),z+.00271*i)
        row=[add(c,(.022*cos(a)*cos(j*pi/3),.022*sin(a)*cos(j*pi/3),.022*sin(j*pi/3))) for j in range(6)]
        if i:
            for j in range(6):
                face(rope,[last[j-1],row[j-1],row[j],last[j]])
        last=row


def wall():
    zone("WharfNorth")
    # Shorter, darker repairs along the tidal zone. Backing steps in behind
    # every joint. Keep the walking surface and handrail collision unchanged.
    stonework=("958e80","9e9481","a79d89","8d8977","989688","a2998b")
    rng=random.Random(107)
    for j in range(3):
        top=-.017-.365*j
        for i in range(34):
            a=max(-18,-18.59+1.301*i+.554*(j%2))
            b=min(24,-18.59+1.301*(i+1)+.554*(j%2)-.012)
            if b-a>.052:
                edge(finish(rng.choice(stonework),2,.89,1.162),a,b,25.625,
                     25.802+rng.uniform(-.011,.009),top-.356,top,.007)
    for i in range(21):
        x=-17.99+i*2
        edge(finish("a09888",2,.84,1.01),x,x+1.991,25.661,25.876,-.137,.017,.009)
    tube(iron,(-17.91,25.848,-.242),(23.954,25.848,-.242),.026,9)
    for j in range(20):
        x=-17.7+j*2.125
        box(iron,x,x+.064,25.76,25.9,-.304,-.176)
    for i,x in enumerate((-16.07,-11.742,-8.39,-3.5,2.3,7.98,14,19.7,23.41)):
        edge(finish("69523b",3,.83,1.356),x-.157,x+.157,25.743,25.996,-1.45,-.029,.034)
        for h in (-.173,-.61):
            box(iron,x-.168,x+.168,25.773,26.013,h-.049,h+.042)
            for s in (-.08,.08):tube(zinc,(x+s,26.013,h),(x+s,26.034,h),.018,6)
        if i%2==0:
            hoop(x+.593,25.945,-.535,.201,.072,rubber)
            for s in (-1,1):
                tube(iron,(x+.593+s*.154,25.862,-.082),(x+.593+s*.081,25.957,-.342),.018,7)
    for x in (-8.39,2.3,14):
        turns(x,24.86,.072,4)
    for x in (14.813,19.623):
        box(iron,x-.25,x+.25,25.769,25.904,-.814,-.162)
        edge(stone,x-.218,x+.218,25.903,25.939,-.78,-.2)
        tube(steel,(x+.127,25.939,-.475),(x+.127,25.964,-.475),.027,8)


def gangway():
    zone("WharfNorth")
    # Walk deck ends meet the original ramp at the same elevations.
    def h(y):return -.154*(y-25.65)/4.97
    def strip(x,X,y,Y,z,m):
        face(m,[(x,y,h(y)+z),(X,y,h(y)+z),(X,Y,h(Y)+z),(x,Y,h(Y)+z)])
    for i in range(8):
        y=25.884+i*.553
        strip(16.034,17.928,y,y+.546,.004,finish("767974",6,.29,.847))
    for x,d in ((15.88,1),(18.07,-1)):
        a=x+d*.169
        strip(a-.033,a+.033,25.886,30.402,.011,paint)
        for z,r in ((.112,.051),(.541,.021),(1.007,.049)):
            tube(alloy,(x,25.764,z),(x,30.621,z-.154),r,12)
        for j in range(9):
            y=25.793+j*.595
            dz=h(y)
            near=.11 if j%2==0 else 1.007
            if j<8:
                step=.89 if j%2==0 else -.89
                tube(alloy,(x,y,near+dz),(x,y+.595,near+dz+step-.0184),.052,8)
            for z in (.111,1.006) if j in (0,8) else (near,):
                tube(iron,(x-.06,y,z+dz),(x+.06,y,z+dz),.084,10)
                tube(zinc,(x-.074,y,z+dz),(x+.074,y,z+dz),.038,8)
        for y in (25.787,30.552):
            tube(alloy,(x,y,h(y)+.047),(x,y,h(y)+1.),.048,10)
            edge(iron,x-.085,x+.085,y-.122,y+.125,h(y)-.042,h(y)+.102)
            tube(zinc,(x-.104,y,h(y)+.07),(x+.104,y,h(y)+.07),.061,12)
    for y in (25.944,30.254):
        strip(16.122,17.834,y,y+.054,.012,paint)
    # Edge nosing, riveted rub strip and hanging fenders at the floating platform.
    box(iron,9.734,27.917,30.399,30.449,-.318,-.189)
    for i in range(44):
        x=9.872+i*.412
        tube(zinc,(x,30.374,-.247),(x,30.403,-.247),.024,7)
    for a,b in ((9.823,15.758),(18.213,27.855)):
        box(paint,a,b,30.693,30.759,-.166,-.158)
    for x in (10.36,13.77,20.4,23.72,27.342):
        hoop(x,30.321,-.608,.257,.086,rubber)
        for s in (-1,1):tube(iron,(x+s*.17,30.412,-.223),(x+s*.119,30.327,-.423),.015,6)
    for x in (14,18,22):
        turns(x,31.39,-.121,3)
        tube(iron,(x,31.39,.048),(x,31.39,.133),.185,16)
    for x in (14.825,19.254):
        hoop(x,30.699,.391,.311,.074,"d95828",32,True)
        for u in (x-.159,x+.159):
            tube(iron,(u,30.548,.825),(u,30.739,.623),.021,7)
    for x in (10,14,18,22,26):
        box(steel,x-.056,x+.147,31.516,34.482,2.129,2.342)
        box(iron,x-.039,x+.131,31.703,31.912,-.161,.124)
        for d in (-1,1):
            tube(steel,(x+.047,31.812,1.809),(x+.047+.592*d,31.812,2.318),.038,8)
    box(steel,9.695,26.916,31.413,31.567,2.267,2.564)
    for i in range(8):
        x=10.56+i*2.001
        box(iron,x,x+.981,32.021,32.318,2.186,2.318)
        box(finish("ffdf9f",-5,1.36),x+.042,x+.932,32.051,32.283,2.168,2.19)
