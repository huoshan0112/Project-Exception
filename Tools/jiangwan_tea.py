"""The original breakfast room extends west around a new open light well.
Blender 4.5. Metres in the same coordinate system as jiangwan_ferry.py.
"""
import sys
from math import cos, sin, pi
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jiangwan_ferry as g
from jiangwan_ferry import box, bar, edge, balustrade, loft

TEA=4.06
TOP=7.84
A,B,C,D=-10.65,-7.34,7.02,10.13


def lane():
    # Retain both alley entrances. Between the old shop backs and the new
    # wing the public west passage turns twice, clear of private rooms.
    g.ZONE='WestPassage'
    box('Stone',-6.3,-4,0,2.52,-.18,-.002)
    box('Stone',-19.34,-4,2.52,4.62,-.18,-.002,True)
    box('Stone',-19.34,-16.82,4.62,5,-.18,0,True)
    loft('Stone',[(-19.34,5),(-16.82,5),(-16.82,10.46),(-19.34,10.46)],
         -.19,[0,0,.39,.39],True)
    box('Stone',-19.34,-16.82,10.46,12.14,.08,.39,True)
    box('Stone',-19.34,-6.34,12.14,15.24,.1,.39,True)
    box('Paint',-21.86,-19.34,2.52,15.24,-.2,6.73,True)
    box('Tile',-19.48,-6.31,15.24,18.62,0,6.42,True)
    box(None,-19.34,-6.29,2.22,2.52,-.16,4.45,True)
    box('Paint',-6.44,-6.31,10.42,12.14,-.08,TEA,True)
    box('Tile',-6.38,-6.25,14.95,16.78,0,2.97,True)
    for x in (-17.92,-13.4,-8.71):
        box('Wood',x-.74,x+.74,15.12,15.25,.39,2.83,True)
        for k in range(10):
            u=x-.67+.136*k
            box('Jade',u,u+.105,15.07,15.13,.43,2.746)
        box('Plaster',x-1,x+1,14.55,15.29,2.93,3.08)
        box('Lamp',x-.3,x+.3,14.93,15.04,2.89,2.94)
        box('Ink',x-.76,x+.76,15.12,15.27,3.83,5.33)
        for i in range(7):
            u=x-.703+.228*i
            box('Jade',u,u+.044,15.075,15.132,3.83,5.33)


def wing_shell():
    g.ZONE='TeaShell'
    box('Terrazzo',-16.82,-4,4.62,10.44,-.24,0,True)
    box('Terrazzo',-16.82,-6.42,10.44,12.14,-.24,0,True)
    # Roof has a true hole all the way to the sky. Keep the upper ring
    # outside both the void and the two flight stair opening to the west.
    for y in (TEA, TOP):
        x0=-13.12 if y==TEA else -16.82
        box('Terrazzo',-16.82,-4,4.62,6.46,y-.21,y,True)
        box('Terrazzo',x0,-4,6.46,C,y-.21,y,True)
        box('Terrazzo',x0,A,C,D,y-.21,y,True)
        box('Terrazzo',B,-4,C,D,y-.21,y,True)
        box('Terrazzo',x0,-4,D,10.44,y-.21,y,True)
        # The upper passage cantilevers over the delivery court. Below
        # it the public lane keeps its full width. Clear upper width 1.62 m.
        box('Terrazzo',x0,-5.44,10.44,12.14,y-.21,y,True)
    box('Plaster',-16.82,-16.635,4.62,12.14,0,TOP,True)
    for h,top,x in [(0,TEA-.21,-6.42),(TEA,TOP,-5.44)]:
        box('Plaster',x-.2,x,10.44,12.14,h,top,True)
        box('Plaster',x,-3.98,10.26,10.44,h,top,True)
    for u in (-6.12,-5.71):
        box('Jade',u-.047,u+.047,10.44,12.17,TEA-.346,TEA-.206)
    for z0,z1 in ((4.62,4.793),(11.964,12.14)):
        bays=4 if z0<5 else 3
        for level in (0,TEA):
            end=-4 if z0<5 else (-6.42 if level==0 else -5.44)
            pitch=(end+16.82)/bays
            box('Plaster',-16.82,end,z0,z1,level,level+1.18,True)
            box('Plaster',-16.82,end,z0,z1,level+2.95,(TEA if level==0 else TOP)-.21,True)
            for i in range(bays):
                x=-16.82+pitch*(i+.5)
                box('Plaster',x-pitch*.5,x-.89,z0,z1,level+1.18,level+2.95,True)
                box('Plaster',x+.89,x+pitch*.5,z0,z1,level+1.18,level+2.95,True)
                window(x,(z0+z1)/2,level+1.18,.89,1.77)
    # Retain a narrow pier between the new opening and the silvered mirror.
    for z in (4.965,6.306):
        box('Wood',-4.121,-3.744,z-.06,z+.06,0,2.62,True)
        box('Brass',-4.126,-3.736,z-.069,z+.069,.203,.255)
    box('Wood',-4.12,-3.74,4.89,6.39,2.501,2.674,True)
    for z in (4.97,6.28):
        box('Wood',-6.042,-4.0,z-.06,z+.06,2.52,2.7)
    for z in (4.88,11.91):
        end=-4 if z<5 else -6.47
        box('Wood',-16.632,end,z-.041,z+.04,.09,1.119)
        box('Jade',-16.632,end,z-.061,z+.06,1.079,1.141)
        for i in range(int((end+16.51)/.42)):
            u=-16.5+i*.42
            box('Wood',u,u+.046,z-.069,z+.069,.12,1.1)
    # Safe inner edges on all four sides of the gallery.
    outline=[(A,C),(B,C),(B,D),(A,D),(A,C)]
    for p,q in zip(outline,outline[1:]):
        balustrade(p,q,TEA,TEA)
        edge('Jade',p,q,.12,TEA-.28,TEA)
        edge('Wood',p,q,.23,TOP-.31,TOP)
        bar('Jade',(*p,.02),(*p,TOP-.14),.088,12)
        bar('Plaster',(*p,0),(*p,.32),.123,12)
        box(None,p[0]-.08,p[0]+.08,p[1]-.08,p[1]+.08,0,TOP,True)
    # Grated drain and the bronze lip of the shallow rain basin.
    for offset,mat in ((0,'Jade'),(.12,'Brass')):
        for y in (C+offset,D-offset):
            box(mat,A+offset,B-offset,y-.024,y+.024,0,.009)
        for x in (A+offset,B-offset):
            box(mat,x-.022,x+.022,C+offset,D-offset,0,.011)
    for i in range(21):
        x=A+.19+i*.14
        box('Dark',x,x+.058,D-.242,D-.154,.002,.008)
    # Interior clock bay, balcony door openings and private rear rooms.
    g.ZONE='UpperTea'
    box(None,-4,4,-1.83,10.44,TEA-.169,TEA,True)
    for x in (-2,0,2):
        window(x,-1.90,4.71,.8,1.55)
    box(None,-4,4,-2.033,-1.796,TEA,6.85,True)
    box('Plaster',-4,-3.795,-1.82,4.93,TEA,7.96,True)
    box('Plaster',-4,-3.795,6.61,10.44,TEA,7.96,True)
    box('Wood',-4.09,-3.73,4.91,6.63,6.68,7.98,True)
    box('Plaster',3.81,4,-1.82,10.44,TEA,7.96,True)
    box('Plaster',-4,4,8.26,8.46,TEA,7.96,True)
    box('Ceiling',-4,4,2.21,8.46,7.52,7.78,True)
    for z in (2.34,5.26):
        box('Wood',.72,3.84,z,z+.091,TEA,7.49,True)
        box('Wood',.72,.824,z+.09,z+1.26,TEA,7.49,True)
        box('Wood',.72,.824,z+2.39,z+2.92,TEA,7.49,True)
        box('Jade',.72,.824,z+1.26,z+2.39,TEA+2.356,7.49,True)
        for j in range(4):
            box('Canvas',.712,.742,z+.123+j*.263,z+.36+j*.263,TEA+.91,TEA+2.26)
        saloon(z,z>4)
        tea_table(2.566,z+1.44,TEA,.55,True)
    box('Wood',-13.12,-10.69,7.048,7.167,TEA,7.718,True)
    box('Wood',-13.12,-12.994,7.08,10.58,TEA,7.664,True)
    box('Wood',-10.817,-10.69,7.08,10.58,TEA,7.664,True)
    box('Wood',-13.12,-11.919,10.48,10.61,TEA,7.664,True)
    box('Wood',-12.879,-11.0,7.52,8.18,TEA+.703,TEA+.783)
    for x in (-12.76,-11.14):
        for y in (7.614,8.128):
            box('Wood',x-.04,x+.04,y-.04,y+.04,TEA,TEA+.72)
    box(None,-12.879,-11,7.52,8.18,TEA,TEA+.783,True)
    accounts()


def window(x,y,z,r,h):
    box(None,x-r,x+r,y-.038,y+.038,z,z+h,True)
    g.put(g.ZONE+'_Glass',[(x-r,y,z),(x+r,y,z),(x+r,y,z+h),(x-r,y,z+h)],[(0,1,2,3)])
    for u in (-r,-r/2,0,r/2,r):
        box('Jade',x+u-.026,x+u+.026,y-.057,y+.057,z,z+h)
    for v in (0,h*.744,h):
        box('Jade',x-r,x+r,y-.068,y+.068,z+v-.03,z+v+.03)
    box('Plaster',x-r-.075,x+r+.075,y-.184,y+.177,z-.077,z+.009)


def dogleg():
    g.ZONE='TeaStair'
    # Two flights of fourteen. Smooth hidden ramps follow the treads.
    for flight,(x0,x1) in enumerate([(-14.89,-13.12),(-16.62,-14.89)]):
        front=6.46
        back=10.422
        rise=TEA/2
        for i in range(14):
            y=front+i*.283
            h=(i+1)*TEA/28 if not flight else TEA-i*TEA/28
            box('Wood',x0,x1,y,y+.283,h-.159,h)
            box('Brass',x0,x1,y+.004,y+.027,h,h+.004)
        a,b=(TEA,rise) if flight else (0,rise)
        loft(None,[(x0,front),(x1,front),(x1,back),(x0,back)],-.08,[a,a,b,b],True)
        balustrade((x0+.068,front),(x0+.068,back),a,b)
        balustrade((x1-.064,front),(x1-.064,back),a,b)
    box('Wood',-16.622,-13.119,10.422,11.96,TEA*.5-.18,TEA*.5,True)
    box('Wood',-13.223,-13.119,6.46,11.95,0,TEA+.091,True)
    box('Wood',-16.63,-14.89,6.425,6.54,0,TEA,True)
    box(None,-16.64,-13.17,10.43,11.96,-.012,TEA*.5,True)
    balustrade((-13.15,6.46),(-13.15,11.94),TEA,TEA)
    balustrade((-14.88,6.46),(-13.15,6.46),TEA,TEA)
    for j in range(5):
        box('Jade',-13.13,-13.084,6.75+j*.962,6.832+j*.962,0,TEA+.11)
    box('Lamp',-16.594,-16.488,8.997,9.497,TEA+.483,TEA+.683)


def saloon(z,boat):
    # Marquetry in the two private rooms. The lower river scene shows
    # a passenger boat. The next room shows the tower at sunrise.
    y=z+1.485
    for a,b,mat in [(0,.12,'Jade'),(.12,1.012,'Wood'),(1.012,1.061,'Brass'),(2.733,2.827,'Wood')]:
        box(mat,3.736,3.811,z+.08,z+2.92,TEA+a,TEA+b)
    for j in range(7):
        v=z+.163+.401*j
        box('Jade',3.708,3.743,v,v+.036,TEA+.114,TEA+1.018)
    for side in (-1,1):
        v=y+side*1.14
        box('Wood',3.677,3.818,v-.154,v+.154,TEA+1.048,TEA+2.738)
        box('Canvas',3.667,3.68,v-.121,v+.121,TEA+1.13,TEA+2.639)
        for k in range(6):
            h=TEA+1.092+k*.267
            box('Jade',3.638,3.675,v-.146,v+.146,h,h+.042)
        box('Wood',3.626,3.674,v-.021,v+.021,TEA+1.068,TEA+2.671)
    h=TEA+1.718
    for i,(key,w,r) in enumerate([('Wood',.851,.552),('Brass',.816,.514),
                                   ('Dark',.803,.501),('Canvas',.768,.471)]):
        box(key,3.739-i*.012,3.809-i*.012,y-w,y+w,h-r,h+r)
    def inlay(mat,depth,points):
        # Positive signed area in picture coordinates points at the viewer.
        g.put(g.ZONE+'_'+mat,[(3.695-.005*depth,y-u,h+v) for u,v in points],
              [tuple(range(len(points)))])
    sx=.362 if boat else -.292
    bar('Rose',(3.697,y-sx,h+.2),(3.69,y-sx,h+.2),.142,32)
    for k in range(2):
        def level(u):
            return .086+.047*cos(13*u+2*k)+.018*cos(37*u)+.105*sin(6*u+.83*k)-.13*k
        for i in range(42):
            a=-.768+i*1.536/42
            b=a+1.536/42
            inlay(('Brass','Jade')[k],2+k,[(a,-.284),(b,-.284),(b,level(b)),(a,level(a))])
    inlay('Dark',4,[(-.768,-.471),(.768,-.471),(.768,-.152),(-.768,-.152)])
    for j in range(15):
        u=sin(j*3.724)*.57
        v=-.444+j*.018
        width=.084+.071*cos(1.723*j)
        inlay('Brass',5,[(u-width,v),(u+width,v),(u+.12*width,v+.012)])
    if boat:
        inlay('Rose',6,[(-.57,-.194),(.05,-.194),(.16,-.101),(-.626,-.101)])
        inlay('Porcelain',6,[(-.515,-.104),(.042,-.104),(.022,.029),(-.508,.029)])
        inlay('Dark',7,[(-.544,.027),(.062,.027),(.031,.054),(-.537,.054)])
        for j in range(6):
            a=-.471+j*.084
            inlay('Jade',7,[(a,-.078),(a+.052,-.078),(a+.052,-.002),(a,-.002)])
        inlay('Dark',6,[(-.409,.052),(-.341,.052),(-.345,.139),(-.41,.139)])
    else:
        inlay('Porcelain',6,[(.163,-.132),(.362,-.132),(.31,.307),(.228,.307)])
        for k in range(4):
            v=.022+.095*k
            w=.151-k*.017
            inlay('Ink',7,[(.26-w,v),(.26+w,v),(.26+w*.3,v+.048),(.26-w*.3,v+.048)])
    # Compact curved backs with cane rails, kept within the stool clearances.
    for s in (-1,1):
        for j in range(9):
            a=-1.1+.275*j
            u=2.566+.208*sin(a)
            v=z+1.44+s*(.795+.208*cos(a))
            bar('Jade',(u,v,TEA+.406),(u,v,TEA+.839),.022 if j%4==0 else .009)
            if j:
                bar('Wood',prev,(u,v,TEA+.839),.034)
            prev=(u,v,TEA+.839)


def teapot(x,y,z,finish):
    # Thrown body, foot ring, lid and a bent handle.
    profile=[(.059,0),(.065,.009),(.061,.018),(.087,.04),(.097,.083),
             (.092,.126),(.061,.148),(.067,.162),(.032,.181),(.017,.183),
             (.02,.197),(.008,.205)]
    for i in range(20):
        a,b=i*pi/10,(i+1)*pi/10
        def p(r,t,h):
            return x+r*cos(t),y+r*sin(t),z+h
        for j,((r,h),(R,H)) in enumerate(zip(profile,profile[1:])):
            mat='Brass' if j in (1,6) else finish
            g.put(g.ZONE+'_'+mat,[p(r,a,h),p(r,b,h),p(R,b,H),p(R,a,H)],[(0,1,2,3)])
    bar(finish,(x,y,z+.192),(x,y,z+.206),.011)
    for i in range(10):
        t=-pi/2+i*pi/9
        at=(x-.036-.036*cos(t),y+.058+.079*cos(t),z+.099+.061*sin(t))
        if i:
            bar(finish,prev,at,.012)
        prev=at
    a=(x+.037,y-.074,z+.068)
    b=(x+.066,y-.124,z+.104)
    c=(x+.082,y-.146,z+.164)
    bar(finish,a,b,.024,10)
    bar(finish,b,c,.016,10)
    bar('Dark',c,(c[0],c[1],c[2]+.003),.012,10)

def tea_table(x,y,z,r,round_seats):
    bar('Wood',(x,y,z+.719),(x,y,z+.781),r,36)
    bar('Brass',(x,y,z+.7),(x,y,z+.724),r*.994,36)
    bar('Jade',(x,y,z+.08),(x,y,z+.719),.09)
    bar('Dark',(x,y,z),(x,y,z+.094),.32,16)
    box(None,x-r*.92,x+r*.92,y-r*.92,y+r*.92,z,z+.775,True)
    for s in (-1,1):
        dx,dy=(0,s*(r+.245)) if round_seats else (s*(r+.205),0)
        u,v=x+dx,y+dy
        bar('Wood',(u,v,z+.38),(u,v,z+.447),.236,20)
        box(None,u-.211,u+.211,v-.217,v+.217,z,z+.451,True)
        for a in (-.123,.123):
            for b in (-.123,.123):
                bar('Jade',(u+a*1.28,v+b*1.28,z),(u+a,v+b,z+.39),.023)
        bar('Porcelain',(x+dx*.4,y+dy*.4,z+.784),(x+dx*.4,y+dy*.4,z+.807),.102,16)
        bar('Porcelain',(x+dx*.4,y+dy*.4,z+.804),(x+dx*.4,y+dy*.4,z+.893),.049,16)
        bar('Wood',(x+dx*.4,y+dy*.4,z+.891),(x+dx*.4,y+dy*.4,z+.894),.043,16)
    teapot(x+.084,y,z+.782,'Rose' if y>5 else 'Jade')
    bar('Brass',(x,y,z+2.7),(x,y,z+3.592),.016)
    bar('Jade',(x,y,z+2.632),(x,y,z+2.702),.271,24)
    bar('Lamp',(x,y,z+2.593),(x,y,z+2.632),.182,16)


def lunch():
    g.ZONE='FamilyRoom'
    tea_table(-11.927,8.67,0,.784,True)
    tea_table(-5.677,8.471,0,.672,True)
    box('Wood',-13.109,-4.04,6.615,6.746,3.575,3.854)
    # Reserve the wall for three portrait mounts.
    for i in range(3):
        y=7.367+i*1.39
        box('Wood',-13.102,-12.994,y-.524,y+.524,1.374,2.422)
        box('Canvas',-12.993,-12.975,y-.448,y+.448,1.432,2.354)
        box('Dark',-12.974,-12.962,y-.369,y+.369,1.511,2.268)
    fern(A+.63,D-.67,0,1.39,31)
    fern(A+1.29,D-.46,0,.772,55)
    fern(A+.411,D-1.31,0,.669,66)
    box(None,A+.18,A+1.464,D-1.493,D-.17,0,.841,True)


def fern(x,y,z,scale,seed):
    # Tapered, folded green blades grow from a terracotta pot. Keep ribs
    # and rims in mesh, without alpha-tested strips or animated shadows.
    import random
    rng=random.Random(seed)
    sides=20
    for i in range(sides):
        a,b=i*2*pi/sides,(i+1)*2*pi/sides
        def corner(r,t,h):
            return x+r*scale*cos(t),y+r*scale*sin(t),z+h*scale
        for r,h,R,H,finish in [(.16,0,.24,.347,'Rose'),(.24,.347,.258,.354,'Wood'),
                                (.258,.354,.258,.401,'Rose'),(.258,.401,.208,.401,'Canvas'),
                                (.208,.401,.206,.358,'Wood')]:
            g.put('Pots_'+finish,[corner(r,a,h),corner(r,b,h),corner(R,b,H),corner(R,a,H)],[(0,1,2,3)])
    bar('Ink',(x,y,z+.34*scale),(x,y,z+.37*scale),.208*scale,20)
    for j in range(19):
        t=j*2.4
        length=scale*rng.uniform(.62,1.04)
        rise=length*(.45+.68*j/19)
        reach=length*(.77-.51*j/19)
        points=[]
        faces=[]
        for k in range(9):
            s=k/8
            w=(.004+.084*sin(pi*s)**.66)*length
            for offset in (-1,0,1):
                d=reach*s+.059*scale
                h=rise*(1.66*s-.76*s*s)+length*.11*sin(pi*s)+abs(offset)*w*.29
                points.append((x+d*cos(t)-w*offset*sin(t),y+d*sin(t)+w*offset*cos(t),z+.354*scale+h))
            if k:
                a=(k-1)*3
                faces.extend([(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)])
        g.put('Fern_'+('Leaf' if j%4 else 'Shoot'),points,faces)


def accounts():
    g.ZONE='Ledger'
    z=TEA+.785
    # Cloth covers, exposed page edges, spine and the title slip.
    box('Rose',-12.126,-11.727,7.614,8.034,z,z+.006)
    box('Porcelain',-12.121,-11.733,7.618,8.031,z+.006,z+.039)
    box('Rose',-12.127,-11.726,7.614,8.034,z+.039,z+.045)
    box('Rose',-11.74,-11.72,7.614,8.034,z+.004,z+.042)
    box('Canvas',-12.061,-11.969,7.813,7.998,z+.045,z+.048)
    for j in range(4):
        v=z+.034*j
        dx=.008*sin(7*j)
        box('Canvas',-11.554+dx,-11.214+dx,7.675,7.924,v,v+.033)
        for k in range(2):
            box('Rose' if j==1 else 'Jade',-11.557+dx,-11.211+dx,7.671,7.933,v+.031*k,v+.031*k+.004)
        for y in (7.735,7.883):
            box('Brass',-11.566+dx,-11.513+dx,y,y+.016,v,v+.036)
    bar('Ink',(-12.198,7.71,z+.012),(-12.256,8.01,z+.012),.011)
    bar('Brass',(-12.198,7.71,z+.012),(-12.196,7.688,z+.012),.008)
    # Green glass shade and a turned brass desk lamp.
    x,y=-12.62,7.732
    bar('Jade',(x,y,z),(x,y,z+.044),.139,20)
    bar('Brass',(x,y,z+.042),(x,y,z+.074),.089,20)
    bar('Brass',(x,y,z+.071),(x,y,z+.482),.019,12)
    bar('Brass',(x,y,z+.482),(x,y+.156,z+.508),.019,12)
    bar('Jade',(x-.183,y+.153,z+.498),(x+.183,y+.153,z+.498),.095,16)
    bar('Lamp',(x-.146,y+.159,z+.429),(x+.146,y+.159,z+.429),.043,12)
    for i in range(3):
        h=TEA+1.34+i*.382
        box('Wood',-12.976,-10.87,7.166,7.401,h,h+.056)
        for j in range(11-i*3):
            x=-12.873+j*.121
            box(('Rose','Jade','Canvas','Dark')[(i+j)%4],x,x+.105,7.194,7.362,h+.057,h+.329-.035*cos(j))
            box('Porcelain',x+.012,x+.092,7.363,7.375,h+.148,h+.227)


if __name__=='__main__':
    lane()
    wing_shell()
    dogleg()
    lunch()
    g.export(Path(sys.argv[sys.argv.index('--')+1]),'JiangwanTea')
