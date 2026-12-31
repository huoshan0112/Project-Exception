"""Original Jiangwan portrait studio, Blender 4.5. All coordinates in metres.
Shopfront at Y=-2.26, load-bearing walls on either side of a high back shed.
"""
import sys
from pathlib import Path
from math import sin, cos, pi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jiangwan_ferry as g
from jiangwan_ferry import box, bar, loft, edge

LEFT,RIGHT=6.31,10.82
BACK=13.08


def pane(name,a,b,c,d):
    g.put(name+'_Glass',[a,b,c,d],[(0,1,2,3)])


def shop():
    g.ZONE='PhotoShop'
    box('Terrazzo',LEFT,RIGHT,-2.29,BACK,-.16,0,True)
    for x in (LEFT,RIGHT-.17):
        box('Plaster',x,x+.17,-2.238,2.52,0,11.17,True)
    box('Ceiling',LEFT,RIGHT,-2.27,2.52,3.768,3.98,True)
    box('Plaster',LEFT,RIGHT,-2.095,2.52,3.98,11.34,True)
    # A recessed, permanently open entrance. Bent timber transom over a
    # large display window. The striped awning and enamel name survive.
    box('Jade',LEFT,RIGHT,-2.454,-2.043,3.061,3.827,True)
    for h in (3.126,3.767):
        box('Brass',LEFT+.05,RIGHT-.05,-2.481,-2.418,h,h+.026)
    for a,b in [(LEFT,6.814),(8.26,8.429),(10.475,RIGHT)]:
        box('Wood',a,b,-2.41,-2.052,0,3.091,True)
        box('Jade',a-.028,b+.028,-2.435,-2.031,0,.391)
    box('Wood',6.814,10.503,-2.364,-2.179,2.382,2.482,True)
    box('Wood',8.378,10.506,-2.364,-2.179,0,.672,True)
    box('Brass',8.374,10.507,-2.409,-2.125,.61,.673)
    pane('ShopWindow',(8.392,-2.27,.674),(10.502,-2.27,.674),
         (10.502,-2.27,2.386),(8.392,-2.27,2.386))
    box(None,8.392,10.502,-2.32,-2.21,.64,2.42,True)
    for i in range(10):
        x=6.812+.371*i
        box('Wood',x,x+.028,-2.37,-2.208,2.466,3.066)
        box('Jade' if i%3==1 else 'Canvas',x+.028,x+.371,-2.318,-2.25,2.476,3.055)
        bar('Brass',(x+.025,-2.347,2.482),(x+.37,-2.347,3.041),.012)
    box('Plaster',LEFT,6.872,2.356,2.516,0,3.78,True)
    box('Plaster',8.476,RIGHT,2.356,2.516,0,3.78,True)
    box('Wood',6.852,8.496,2.336,2.527,2.466,3.784,True)
    # An old curved parapet with a brass lens motif rises above arched
    # specimen windows. No repeated slatted balcony above this shop.
    g.ZONE='PhotoFront'
    for h in (4.18,7.38,10.547):
        box('Plaster',LEFT-.042,RIGHT+.051,-2.427,-1.931,h,h+.194)
        box('Jade',LEFT-.064,RIGHT+.073,-2.452,-2.041,h+.031,h+.074)
    for i in range(3):
        x=7.219+i*1.35
        for h in (4.806,7.994):
            box('Jade',x-.498,x+.498,-2.189,-2.082,h,h+1.48)
            box('Ink',x-.445,x+.445,-2.198,-2.151,h+.073,h+1.48)
            box('Tile',x-.591,x+.591,-2.399,-2.06,h-.088,h+.032)
            bar('Jade',(x,-2.104,h+1.48),(x,-2.19,h+1.48),.498,32)
            bar('Ink',(x,-2.194,h+1.48),(x,-2.205,h+1.48),.438,32)
            for dx in (-.154,.154):
                box('Jade',x+dx-.023,x+dx+.023,-2.227,-2.18,h+.026,h+1.481)
            for k in range(7):
                t=k*pi/6
                bar('Jade',(x,-2.231,h+1.48),(x+.473*cos(t),-2.231,h+1.48+.473*sin(t)),.02)
            box('Jade',x-.46,x+.46,-2.235,-2.19,h+.88,h+.926)
            box('Jade',x-.46,x+.46,-2.235,-2.19,h+1.45,h+1.493)
    for i in range(4):
        x=6.544+1.347*i
        box('Tile',x-.116,x+.116,-2.326,-2.028,4.35,10.567)
        for j in range(3):
            u=x-.079+j*.07
            box('Plaster',u,u+.022,-2.344,-2.311,4.37,10.558)
    bar('Plaster',(8.57,-2.046,11.008),(8.57,-2.401,11.008),1.178,32)
    for i,(mat,r) in enumerate([('Jade',.731),('Brass',.654),('Dark',.604),('Jade',.437),('Ink',.367)]):
        bar(mat,(8.57,-2.32,11.098),(8.57,-2.421-i*.023,11.098),r,32)
    bar('Porcelain',(8.41,-2.52,11.27),(8.41,-2.537,11.27),.068,12)


def shed():
    g.ZONE='PhotoShed'
    # Sawtooth daylight roof. Glazing faces the river, never the street.
    for x in (LEFT,RIGHT-.17):
        box('Plaster',x,x+.17,2.515,10.035,0,6.184,True)
        box('Plaster',x,x+.17,10.033,BACK,0,4.481,True)
    box('Plaster',LEFT,RIGHT,BACK-.18,BACK,0,4.48,True)
    box('Plaster',LEFT,RIGHT,9.896,10.067,2.336,6.18,True)
    box('Ceiling',LEFT,RIGHT,10.063,BACK,4.252,4.489,True)
    for i in range(2):
        front=2.52+i*3.76
        rear=front+3.76
        y=6.17
        ridge=7.987
        def roof(key,x0,x1,bottom,top):
            loft(key,[(x0,front),(x1,front),(x1,rear),(x0,rear)],
                 bottom,[y+top,y+top,ridge+top,ridge+top])
        for x in (LEFT,RIGHT-.17):
            roof('Plaster',x,x+.17,y-.01,0)
        g.put('PhotoShed_Ceiling',[(LEFT,front,y),(RIGHT,front,y),(RIGHT,rear,ridge),(LEFT,rear,ridge)],
              [(3,2,1,0)])
        g.put('PhotoShed_Jade',[(LEFT,front,y+.08),(RIGHT,front,y+.08),(RIGHT,rear,ridge+.08),
                                (LEFT,rear,ridge+.08)],[(0,1,2,3)])
        box('Jade',LEFT,RIGHT,rear-.085,rear+.042,ridge-.112,ridge+.106)
        box('Jade',LEFT,RIGHT,rear-.094,rear+.06,y-.044,y+.094)
        pane('Clerestory',(LEFT,rear,y),(LEFT,rear,ridge),(RIGHT,rear,ridge),(RIGHT,rear,y))
        for j in range(8):
            x=LEFT+.103+j*.615
            box('Jade',x-.032,x+.032,rear-.057,rear+.052,y,ridge)
            bar('Jade',(x,front,y-.035),(x,rear,ridge-.035),.052)
            if j%2==0:
                bar('Jade',(x,front,y-.104),(x,rear,y-.104),.047)
                bar('Jade',(x,front+1.886,y-.104),(x,front+1.886,y+.834),.024)
        bar('Jade',(LEFT,rear,y+.73),(RIGHT,rear,y+.73),.031)
    # A crooked path past the portrait camera. The film store sits behind
    # the opaque end wall, with no second entrance through the public lane.
    box('Wood',LEFT+.17,9.194,9.896,10.067,0,2.338,True)
    box('Wood',10.438,RIGHT,9.896,10.067,0,2.338,True)
    for x in (9.182,10.446):
        box('Brass',x-.036,x+.036,9.842,10.107,0,2.117)
    box('Wood',9.134,10.504,9.862,10.117,2.17,2.363,True)
    box('Rose',9.315,10.318,9.805,9.873,2.497,2.847)
    box('Lamp',9.521,10.109,9.748,9.804,2.934,3.044)
    for s in (-1,1):
        x=8.565+s*2.051
        box('Wood',x-.046,x+.046,2.538,9.88,.018,1.07)
        box('Jade',x-.071,x+.071,2.538,9.88,1.037,1.093)
        for i in range(4):
            z=2.639+i*2.356
            box('Jade',x-.054,x+.054,z,z+.123,0,6.127)
            box('Brass',x-.067,x+.067,z-.022,z+.146,.158,.28)
    # A seamless canvas rising behind the posing chair.
    for i in range(9):
        a=i*pi/18
        b=(i+1)*pi/18
        def curve(t):
            return 8.57+.632*sin(t),.659-.632*cos(t)
        g.put('Portrait_Canvas',[(x,*curve(t)) for x,t in ((6.688,a),(9.021,a),(9.021,b),(6.688,b))],
              [(0,1,2,3)])
    box('Canvas',6.688,9.021,7.074,8.573,.008,.027)
    box('Canvas',6.688,9.021,9.196,9.225,.647,3.617,True)
    box(None,6.688,9.021,8.827,9.218,0,.652,True)
    bar('Wood',(6.604,9.212,3.64),(9.087,9.212,3.64),.062,16)
    for x in (6.676,9.038):
        box('Wood',x-.044,x+.044,9.159,9.279,0,3.653,True)
    x,y=7.842,7.781
    bar('Wood',(x,y,.466),(x,y,.537),.311,28)
    bar('Jade',(x,y,.038),(x,y,.466),.074,16)
    bar('Dark',(x,y,0),(x,y,.073),.256,18)
    box(None,x-.303,x+.303,y-.303,y+.303,0,.535,True)
    for i in range(5):
        z=2.751+1.512*i
        bar('Ink',(6.516,z,5.432),(10.617,z,5.432),.041)
        for u in (6.701,10.427):
            bar('Ink',(u,z,5.409),(u,z,6.29),.019)


def camera():
    g.ZONE='PlateCamera'
    x,y=7.788,5.077
    # The lens looks towards the sitter. An articulated wooden tripod and
    # an upside-down ground glass form the silhouette on the entry axis.
    for j in range(3):
        a=pi/2+j*2*pi/3
        u,v=cos(a),sin(a)
        foot=(x+.522*u,y+.522*v,.014)
        knee=(x+.329*u,y+.329*v,.637)
        top=(x+.122*u,y+.122*v,1.248)
        bar('Wood',foot,knee,.026)
        for s in (-1,1):
            offset=(s*.044*v,-s*.044*u,0)
            bar('Wood',tuple(a+b for a,b in zip(knee,offset)),tuple(a+b for a,b in zip(top,offset)),.019)
        bar('Brass',(knee[0]-.068*v,knee[1]+.068*u,.642),
                    (knee[0]+.068*v,knee[1]-.068*u,.642),.027)
        bar('Brass',foot,(foot[0]-.034*u,foot[1]-.034*v,.116),.033)
    bar('Wood',(x,y,1.224),(x,y,1.301),.163,20)
    box('Brass',x-.129,x+.129,y-.343,y+.338,1.305,1.347)
    box('Wood',x-.168,x+.168,y-.352,y+.342,1.345,1.406)
    for yy,hw,hh in [(y-.269,.269,.233),(y+.264,.21,.198)]:
        box('Wood',x-hw,x+hw,yy-.037,yy+.037,1.602-hh,1.602+hh)
        for side in (-1,1):
            box('Brass',x+side*(hw-.018)-.017,x+side*(hw-.018)+.017,yy-.041,yy+.041,
                1.593-hh,1.61+hh)
    box('Ink',x-.211,x+.211,y-.321,y-.303,1.435,1.776)
    box('Tile',x-.186,x+.186,y-.334,y-.32,1.453,1.751)
    for j in (-1,0,1):
        box('Dark',x+j*.092-.0015,x+j*.092+.0015,y-.336,y-.334,1.455,1.748)
        box('Dark',x-.183,x+.183,y-.336,y-.334,1.6+j*.073,1.603+j*.073)
    for u in (x-.206,x+.206):
        for h in (1.426,1.782):
            bar('Brass',(u,y-.309,h),(u,y-.318,h),.013)
    bar('Dark',(x-.174,y-.269,1.849),(x+.174,y-.269,1.849),.023,12)
    for j in range(24):
        def ring(i):
            w=.22-.058*i/24-.021*(i%2)
            return [(x+u*w,y-.236+.0194*i,1.602+v*w*.82)
                    for u,v in ((-1,-1),(-1,1),(1,1),(1,-1))]
        g.put('PlateCamera_'+('Dark' if j%2==0 else 'Ink'),ring(j)+ring(j+1),
              [(a,(a+1)%4,(a+1)%4+4,a+4) for a in range(4)])
    for mat,r,offset,end in [('Brass',.142,.297,.331),('Dark',.105,.328,.47),
                              ('Brass',.109,.446,.485),('Ink',.085,.48,.491)]:
        bar(mat,(x,y+offset,1.602),(x,y+end,1.602),r,24)
    for j in range(3):
        bar('Brass',(x+.151,y-.239+j*.216,1.369),(x+.192,y-.239+j*.216,1.369),.038,12)
    box(None,x-.471,x+.47,y-.47,y+.54,0,1.839,True)


def archive():
    g.ZONE='NegativeRoom'
    # Sleeved negatives in a locked flat file and open pigeonholes.
    box('Wood',6.481,7.058,10.064,12.894,0,2.631,True)
    for row in range(8):
        for i in range(4):
            z=10.15+i*.673
            h=.117+row*.282
            box('Jade',7.049,7.102,z,z+.629,h,h+.247)
            box('Brass',7.103,7.117,z+.192,z+.438,h+.127,h+.214)
            box('Canvas',7.117,7.122,z+.208,z+.422,h+.139,h+.203)
            bar('Brass',(7.166,z+.221,h+.074),(7.166,z+.409,h+.074),.013)
            for k in (.222,.408):
                bar('Brass',(7.101,z+k,h+.074),(7.169,z+k,h+.074),.009)
    box('Wood',7.083,10.646,12.337,12.88,.727,.783)
    box(None,7.079,10.651,12.356,12.9,0,2.47,True)
    for u in (7.167,8.514,10.565):
        box('Wood',u-.044,u+.044,12.388,12.795,0,.742)
    for k in range(3):
        h=1.258+.399*k
        box('Wood',7.083,10.644,12.577,12.893,h,h+.05)
        for j in range(6):
            x=7.188+j*.553
            box('Wood',x,x+.028,12.58,12.897,h+.048,h+.443)
            for n in range(3+(2*j+3*k)%5):
                u=x+n*.061+.072
                box(('Canvas','Dark','Jade','Rose')[(j+k+n)%4],u,u+.056,12.612,12.865,h+.051,h+.291+.044*cos(n*k))
                box('Porcelain',u+.007,u+.05,12.602,12.617,h+.167,h+.212)
    # An illuminated contact sheet, lit by a single hooded safelight.
    box('Dark',8.588,9.418,12.358,12.827,.783,.847)
    box('Lamp',8.656,9.364,12.396,12.799,.847,.851)
    for j in range(3):
        z=12.421+j*.12
        box('Dark',8.691,9.343,z,z+.092,.851,.854)
        for k in range(6):
            u=8.71+.106*k
            box('Rose' if (k+j)%3==0 else 'Canvas',u,u+.084,z+.013,z+.081,.854,.856)
        for k in range(19):
            a=8.694+k*.034
            for b in (z+.003,z+.082):
                box('Porcelain',a,a+.015,b,b+.006,.854,.856)
        for k in range(6):
            u=8.71+.106*k
            for i in range(4):
                a=u+.007+i*.018
                box('Ink',a,a+.015,z+.017,z+.039+.018*cos(k+i+j),.856,.858)
    box('Dark',8.48,9.49,12.188,12.441,2.258,2.327)
    box('Lamp',8.592,9.39,12.251,12.388,2.215,2.26)
    bar('Dark',(8.99,12.315,2.315),(8.99,12.315,4.255),.022)


def sitting_light():
    g.ZONE='Portrait'
    # A silver umbrella with a black cotton back. Rib ends scallop at
    # the perimeter. Only the cloth and ribs, no extra realtime shadow.
    x,y,z=6.726,6.711,1.947
    bar('Dark',(x+.113,y,.114),(x+.113,y,z),.018)
    bar('Brass',(x+.113,y,.958),(x+.113,y,1.063),.029)
    for i in range(3):
        t=i*2*pi/3
        bar('Dark',(x+.113,y,.281),(x+.114+.284*cos(t),y+.284*sin(t),.034),.021)
    box(None,6.54,7.137,y-.26,y+.26,0,2.366,True)
    def point(a,r):
        t=pi*a/12
        radius=(.601+.024*cos(8*t))*r
        return (x+.287*r**1.72,y+radius*cos(t),z+radius*sin(t))
    for a in range(24):
        for j in range(4):
            a0,b0=max(.033,j/4),(j+1)/4
            verts=[point(a,a0),point(a,b0),point(a+1,b0),point(a+1,a0)]
            g.put('Portrait_Porcelain',verts,[(0,1,2,3)])
            g.put('Portrait_Ink',[(u-.006,v,h) for u,v,h in verts],[(0,3,2,1)])
            if a%3==0:
                bar('Jade',verts[0],verts[1],.007,6)
    bar('Dark',(x,y,z),(x+.403,y,z),.013)
    bar('Brass',(x+.302,y,z),(x+.405,y,z),.052,12)
    bar('Lamp',(x+.392,y,z),(x+.408,y,z),.043,12)
    # Fixed bracket and hanging curtain under the backdrop roll.
    for i in range(12):
        x=6.641+.047*i
        d=.046*cos(i*1.55)
        v=.046*cos((i+1)*1.55)
        g.put('Portrait_Rose',[(x,9.11+d,.087),(x+.047,9.11+v,.085),
                              (x+.047,9.11+v,3.54),(x,9.11+d,3.54)],[(0,1,2,3)])
        bar('Brass',(x,9.112+d,3.522),(x,9.201,3.665),.007)
    bar('Jade',(6.594,6.84,3.71),(7.949,7.69,3.327),.022)
    bar('Jade',(6.594,6.84,3.24),(7.948,7.69,3.327),.022)
    bar('Dark',(7.946,7.69,3.28),(7.946,7.69,3.431),.168,20)
    bar('Lamp',(7.946,7.69,3.266),(7.946,7.69,3.282),.134,20)


def workbench():
    g.ZONE='PhotoCounter'
    # A pick-up ledger and paper sleeves have a thickness. A pencil
    # protrudes from a cup, leaving the till walk free behind the counter.
    x,y,z=8.863,.861,1
    box('Rose',x-.193,x+.193,y-.134,y+.133,z,z+.014)
    box('Canvas',x-.188,x+.188,y-.13,y+.13,z+.014,z+.043)
    for k in range(6):
        v=y-.091+k*.034
        box('Jade',x-.149,x+.149,v,v+.003,z+.043,z+.045)
    bar('Dark',(x+.113,y-.072,z+.051),(x+.181,y+.094,z+.051),.008)
    for j in range(4):
        h=1+.027*j
        u=9.283+.027*sin(j)
        box('Canvas',u-.146,u+.146,.719,.968,h,h+.025)
        box('Brass',u-.122,u-.10,.712,.979,h,h+.026)
        box('Porcelain',u+.009,u+.084,.733,.883,h+.025,h+.027)
    bar('Jade',(9.856,.867,1),(9.856,.867,1.161),.074,16)
    for j in range(6):
        a=j*2.4
        bar('Brass' if j%2 else 'Rose',(9.856,.867,1.092),
            (9.856+.062*sin(a),.867+.062*cos(a),1.259+.021*cos(a)),.009)
    # Above the counter: a rack of tagged collection envelopes.
    box('Wood',8.595,10.619,2.251,2.343,1.018,2.269)
    for j in range(4):
        h=1.072+.284*j
        box('Jade',8.602,10.61,2.053,2.275,h,h+.031)
        for k in range(5):
            u=8.701+.381*k
            box('Wood',u-.057,u-.029,2.052,2.268,h,h+.297)
            if (k*7+j)%4==0:continue
            box('Canvas',u,u+.293,2.102,2.219,h+.032,h+.226)
            box('Porcelain',u+.066,u+.226,2.093,2.108,h+.103,h+.179)
            box('Rose',u+.183,u+.21,2.085,2.101,h+.127,h+.151)
    box('Wood',8.605,10.617,2.046,2.291,2.203,2.247)
    # Pin rail next to the door.
    box('Wood',6.469,6.535,-1.694,1.993,1.197,1.285)
    for i in range(5):
        y=-1.272+i*.691
        h=1.854+.103*sin(i*2)
        box('Jade',6.481,6.548,y-.238,y+.238,h-.319,h+.319)
        box('Canvas',6.545,6.56,y-.206,y+.206,h-.287,h+.287)
        box('Ink',6.561,6.573,y-.157,y+.157,h-.184,h+.243)
        bar('Porcelain',(6.576,y-.043,h+.117),(6.58,y-.043,h+.117),.062,20)
        for j in range(6):
            u=y-.151+j*.049
            box('Jade',6.575,6.583,u,u+.044,h-.184,h+.102*sin(j+i))

def display():
    g.ZONE='PhotoCounter'
    box('Wood',8.617,10.647,.292,1.068,0,.945,True)
    box('Jade',8.584,10.669,.235,1.117,.932,.998)
    box('Brass',8.602,10.651,.224,.245,.952,.977)
    for j in range(12):
        x=8.684+j*.16
        box('Jade',x,x+.046,.241,.309,.09,.905)
    for j in range(3):
        x=9.039+j*.477
        box('Ink',x,x+.349,.392,.591,1.01,1.248)
        box('Wood',x-.017,x+.366,.379,.599,.999,1.033)
        box('Wood',x-.017,x+.366,.379,.599,1.237,1.266)
        box('Brass',x+.043,x+.17,.381,.394,1.112,1.194)
    box('Jade',8.477,10.512,-2.223,-1.528,.626,.734,True)
    for i in range(2):
        x=8.984+i*.925
        h=1.462+i*.122
        box('Wood',x-.391,x+.391,-2.139,-2.041,h-.511,h+.511)
        box('Porcelain',x-.351,x+.351,-2.158,-2.13,h-.469,h+.469)
        box('Dark',x-.294,x+.294,-2.163,-2.156,h-.336,h+.412)
        # The tower and ferry are repeated in old mounted prints and the
        # two panels in the ice room. No photographic likeness is implied.
        bar('Canvas',(x+.116,-2.16,h+.251),(x+.116,-2.171,h+.251),.089,20)
        if i:
            box('Jade',x-.267,x+.265,-2.18,-2.164,h-.132,h-.043)
            box('Canvas',x-.228,x+.184,-2.18,-2.164,h-.043,h+.079)
            for k in range(6):
                a=x-.214+k*.066
                box('Ink',a,a+.043,-2.195,-2.18,h-.013,h+.052)
            box('Jade',x-.186,x-.143,-2.18,-2.164,h+.079,h+.156)
        else:
            box('Porcelain',x-.109,x-.017,-2.18,-2.164,h-.149,h+.309)
            for k in range(4):
                w=.117-.014*k
                box('Jade',x-.063-w,x-.063+w,-2.186,-2.18,h-.093+k*.113,h-.062+k*.113)
        for k in range(5):
            a=x+.13*sin(k*2.7)
            box('Canvas',a-.094,a+.094,-2.188,-2.164,h-.187-k*.029,h-.178-k*.029)
        for s in (-1,1):
            bar('Brass',(x+s*.221,-2.073,.733),(x+s*.221,-2.073,h-.463),.016)
    box('Lamp',8.694,10.19,-1.832,-1.696,2.562,2.613)
    for x in (8.741,10.132):
        bar('Dark',(x,-1.766,2.607),(x,-1.766,3.816),.017)


def tea_corner():
    # Complete the hollow return seen from the photographer's doorway.
    # The existing shutter bays on the square side retain their colliders.
    g.ZONE='TeaCorner'
    x,y=19.546,-.034
    def arc(r,i):
        t=pi+i*pi/32
        return x+r*cos(t),y+r*sin(t)
    for key,h,H,r in [('Plaster',0,3.74,1.927),('Jade',3.74,3.927,2.111),
                      ('Plaster',3.927,4.416,1.946),('Jade',4.416,4.485,2.055),
                      ('Ink',4.485,6.286,1.883),('Plaster',6.286,7.053,1.961),
                      ('Jade',7.053,7.159,2.054),('Ink',7.159,8.873,1.883),
                      ('Plaster',8.873,9.425,1.963),('Jade',9.425,9.567,2.174),
                      ('Plaster',9.567,9.728,2.228)]:
        for i in range(16):
            loft(key,[(x,y),arc(r,i),arc(r,i+1)],h,H)
        base='Plaster' if key=='Ink' else key
        box(base,x,22.417,y-r,3.45,h,H)
        box(base,x-r,x,y,3.454,h,H)
        if h>=7.053:
            box(base,x-r,22.417,3.45,6.299,h,H)
    for i in range(9):
        u,v=arc(1.906,i*2)
        for a,b in [(4.406,6.317),(7.077,8.907)]:
            bar('Jade',(u,v,a),(u,v,b),.038)
    for h in (5.758,6.273,8.291,8.889):
        for i in range(16):
            bar('Jade',(*arc(1.928,i),h),(*arc(1.928,i+1),h),.033,6)
    box('Ink',19.811,22.188,-2.055,-1.931,0,2.898)
    for i in range(16):
        u=19.886+.143*i
        box('Jade',u,u+.106,-2.091,-2.021,.093,2.83)
    for x0 in (20.186,21.58):
        for level in (4.52,7.204):
            box('Jade',x0-.577,x0+.577,-2.009,-1.912,level,level+1.625)
            box('Dark',x0-.519,x0+.519,-2.028,-1.97,level+.061,level+1.569)
            box('Jade',x0-.036,x0+.036,-2.073,-2.011,level+.038,level+1.601)
            box('Jade',x0-.562,x0+.562,-2.074,-2.011,level+1.079,level+1.155)
    for level in (3.897,6.784,9.249):
        box('Wood',18.126,18.677,-1.909,-1.137,level-.033,level+.039)
    # Enamel sign suspended from the solid bands framing the glazing.
    box('Jade',18.016,18.862,-1.965,-1.867,3.782,9.988)
    box('Rose',18.079,18.812,-1.996,-1.946,3.868,9.934)
    for x in (-18,18):
        bar('Dark',(x,-7.31,0),(x,-7.31,6.454),.083,10)
        for h in (4.92,5.715,6.179):
            box('Wood',x-.042,x+.042,-8.096,-6.524,h-.04,h+.036)
            for dy in (-.625,0,.625):
                bar('Porcelain',(x,-7.31+dy,h+.037),(x,-7.31+dy,h+.219),.049)
        for i in range(4):
            bar('Canvas',(x,-7.31,.472+i*.185),(x,-7.31,.563+i*.185),.089)

if __name__=='__main__':
    shop()
    display()
    shed()
    camera()
    sitting_light()
    workbench()
    archive()
    tea_corner()
    g.export(Path(sys.argv[sys.argv.index('--')+1]),'JiangwanStudio')
