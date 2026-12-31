"""Blender 4.5 background build. Coordinates in metres, Y into the shop."""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
from pathlib import Path
from math import sin, cos, pi

dest = Path(sys.argv[sys.argv.index('--') + 1])
dest.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
parts = {}
palette = dict(Lime='d7caa9', Jade='236455', Dark='183633', Brass='bf9047',
               Rose='9d3726', Porcelain='fff3cc', Chrome='9eaba6', Glass='87bcb3',
               Wood='965234', Stone='918c7e', Tile='90b5a1', Lamp='fff3cf',
               Ink='262824', Tea='6b2b17', Canvas='e5be79', Ceiling='dfd6bc',
               Spar='ddddcc', Glaze='fff7e1', Paint='d4c5a1', Contact='34291e', Terrazzo='f5f1de',
               Grout='afaa94', Linen='b16955', Cotton='69897b')
materials = {}
for name, rgb in palette.items():
    m = bpy.data.materials.new(name)
    m.diffuse_color = [float(int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4)] + [1]
    materials[name] = m

def shape(pos, dims, mat, angle=0, sides=0, top=1):
    bm = parts.setdefault((group, mat), bmesh.new())
    matrix = Matrix.Translation(pos) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Diagonal((*dims,1))
    if sides:
        bmesh.ops.create_cone(bm,cap_ends=True,segments=sides,radius1=.5,radius2=.5*top,depth=1,matrix=matrix)
    else:
        bmesh.ops.create_cube(bm,size=1,matrix=matrix)

def box(x,y,z,w,d,h,m,a=0):
    shape((x,y,z),(w,d,h),m,a)

def roundel(x,y,z,r,h,m,top=1,n=24):
    shape((x,y,z),(2*r,2*r,h),m,0,n,top)

def shade(x,y,r,z=.003):
    bm=parts.setdefault(('Floor','Contact'),bmesh.new())
    uv=bm.loops.layers.uv.verify()
    face=bm.faces.new([bm.verts.new((x+i*r,y+j*r,z)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    for loop,coord in zip(face.loops,[(0,0),(1,0),(1,1),(0,1)]):
        loop[uv].uv=coord

def bar(a,b,r,m,n=12):
    v = Vector(b)-Vector(a)
    bm = parts.setdefault((group,m), bmesh.new())
    matrix = Matrix.Translation(Vector(a)+v/2) @ v.to_track_quat('Z','Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm,segments=n,radius1=r,radius2=r,depth=v.length,cap_ends=True,matrix=matrix)

def turned(x,y,z,profile,m,n=48):
    # Closed, counterclockwise radius/height section. Retain the hollow centre.
    bm=parts.setdefault((group,m),bmesh.new())
    rows=[[bm.verts.new((x+r*cos(k*2*pi/n),y+r*sin(k*2*pi/n),z+h))
           for k in range(n)] for r,h in profile]
    for lower,upper in zip(rows,rows[1:]+rows[:1]):
        for k in range(n):
            f=bm.faces.new((lower[k-1],lower[k],upper[k],upper[k-1]))
            f.smooth=True

def bowl(x,y,z):
    turned(x,y,z,[(.042,0),(.047,0),(.048,.011),(.069,.018),(.09,.036),
                 (.108,.071),(.119,.103),(.119,.109),(.116,.111),(.112,.109),
                 (.104,.079),(.087,.046),(.066,.026),(.039,.021),(.039,.009)],'Porcelain')
    roundel(x,y,z+.016,.04,.011,'Porcelain')
    turned(x,y,z,[(.117,.096),(.118,.096),(.12,.103),(.118,.103)],'Jade')

group='Shell'
box(0,4,-.11,8,8,.22,'Terrazzo')
for i in range(-3,4):
    box(i*1.2,4,0,.009,7.95,.003,'Brass')
    box(0,4+i*1.2,0,7.7,.009,.003,'Brass')
for s in (-1,1):
    box(s*3.57,4,0,.185,7.96,.004,'Jade')
box(0,.095,0,7.26,.185,.004,'Jade')
box(0,.095,.002,1.78,.14,.003,'Brass')
box(0,-4,-.13,19,8,.24,'Stone')

box(0,2.95,3.97,8,10.1,.18,'Ceiling')
box(0,-1.9,5.43,13,.26,2.8,'Paint')
for i in [-2,0,2]:
    box(i,-2.06,5.79,1.6,.16,1.53,'Dark')
    for j in [-1,1]:
        box(i+j*.38,-2.16,5.79,.7,.08,1.4,'Jade')
        for k in range(13):
            box(i+j*.38,-2.22,5.21+k*.095,.63,.08,.047,'Dark')
    box(i,-2.18,4.99,1.84,.4,.105,'Lime')
for s in [-1,1]:
    box(s*3.9,4,1.95,.2,8,3.9,'Paint')
    # Raised panels with dark reveals, so a damaged tile reads at grazing angles.
    # The tile joints live in a filtered normal map. The mint cap and
    # replacements stand proud of the bed by 3 mm.
    box(s*3.79,4,.782,.04,7.95,1.25,'Glaze')
    box(s*5.14,-1.8,2,2.33,.45,4,'Lime')
    box(s*3.95,-.94,1.95,.2,2,3.9,'Paint')
    box(s*4.97,-2.05,1.63,1.85,.18,3.26,'Dark')
    for k in range(42):
        box(s*4.97,-2.16,.08+k*.075,1.8,.07,.069,'Chrome')
    box(s*3.78,4,1.44,.065,7.95,.09,'Jade')
    box(s*3.78,4,.08,.06,7.95,.16,'Dark')
    for i in range(31):
        for j in range(5):
            repaired = (s,i,j) in [(1,11,3),(1,12,3),(-1,7,2)]
            if j==4 or repaired:
                box(s*3.769,.15+i*.25,.285+j*.25,.004,.245,.245,'Tile')
    box(s*3.6,-1.86,1.85,.48,.51,3.7,'Lime')
    for z,w,h,m in [(.45,.59,.9,'Jade'),(.09,.69,.18,'Dark'),(.95,.65,.105,'Porcelain'),(2.72,.64,.15,'Canvas')]:
        box(s*3.6,-1.86,z,w,w,h,m)
    for i in range(16):
        a,b=i*pi/32,(i+1)*pi/32
        bm=parts.setdefault(('Arch','Lime'),bmesh.new())
        arch=bmesh.ops.create_cube(bm,size=1)['verts']
        for v in arch:
            t=b if s*v.co.x>0 else a
            v.co=(s*3.4*sin(t),-1.86+.43*v.co.y,3.94 if v.co.z>0 else 2.8+.85*cos(t))
        bar((s*3.4*sin(a),-2.09,2.8+.85*cos(a)),(s*3.4*sin(b),-2.09,2.8+.85*cos(b)),.057,'Jade')
    group='Windows'
    box(s*2.35,0,.39,2.9,.16,.78,'Jade')
    for i in range(4):
        x=s*(1.27+i*.72)
        box(x,0,1.77,.7,.012,1.95,'Glass')
        box(x,-.095,.39,.6,.035,.56,'Dark')
        box(x,-.12,.39,.51,.025,.47,'Jade')
    for i in range(5):
        box(s*(.91+i*.72),0,1.78,.063,.14,2.02,'Jade')
    for z in [.78,2.29,2.75]:
        box(s*2.35,0,z,2.95,.16,.067,'Jade')
    box(s*.89,0,1.38,.11,.22,2.76,'Dark')
    box(s*2.39,-.04,.81,2.92,.35,.055,'Wood')
    group='Shell'
box(0,0,3.32,7.8,.21,1.13,'Paint')
group='Compressor'
box(2.57,-.33,3.32,1.04,.43,.61,'Ceiling')
bar((2.4,-.556,3.32),(2.4,-.582,3.32),.245,'Ink')
for i in range(-7,8):
    t=i*.032
    w=(.25**2-t*t)**.5
    bar((2.4-w,-.589,3.32+t),(2.4+w,-.589,3.32+t),.007,'Chrome')
for i in range(6):
    box(2.87,-.552,3.16+.044*i,.24,.03,.022,'Dark')
for x in (2.17,2.94):
    box(x,-.35,2.98,.066,.55,.065,'Dark')
    bar((x,-.55,2.97),(x,-.14,2.72),.02,'Dark')
for i in range(24):
    def cable(t):
        return (2.19-5.48*t,-.42,3.73-.38*sin(t*pi))
    bar(cable(i/24),cable((i+1)/24),.012,'Ink')
for i in range(7):
    box(0,-.13,2.78+i*.044,7.6,.06,.037,'Chrome')
group='Fascia'
box(0,-2.13,4.16,7.83,.19,1.04,'Dark')
box(0,-2.237,4.16,7.69,.033,.9,'Rose')
for z in (3.76,4.56):
    box(0,-2.263,z,7.56,.032,.024,'Canvas')
for x in (-3.74,3.74,-1.97,1.97):
    box(x,-2.265,4.16,.022,.03,.8,'Canvas')
for s in [-1,1]:
    bar((s*3.28,-.27,.01),(s*3.28,-.27,3.8),.052,'Chrome')
    for z in [.3,1.5,2.8]:
        roundel(s*3.28,-.27,z,.065,.06,'Dark')
    bar((s*2.63,-1.94,3.84),(s*2.63,-2.62,4.88),.018,'Dark')
    roundel(s*2.63,-2.62,4.82,.2,.14,'Jade',.32)
    roundel(s*2.63,-2.62,4.744,.155,.02,'Lamp')
for i in range(4):
    group='Table%02d'%i
    x,y=(-1.85 if i%2==0 else 1.85), (1.94 if i<2 else 4.42)
    shade(x,y,1.12)
    shade(x,y,.56)
    roundel(x,y,.755,.56,.064,'Wood',n=48)
    roundel(x,y,.79,.543,.012,'Spar',n=48)
    roundel(x,y,.39,.067,.7,'Chrome')
    for z,r,h in ((.105,.11,.046),(.668,.091,.039),(.704,.221,.036)):
        roundel(x,y,z,r,h,'Dark',n=36)
    turned(x,y,0,[(.549,.762),(.562,.762),(.562,.774),(.549,.774)],'Brass',64)
    roundel(x,y,.052,.32,.095,'Dark',.58)
    for j in range(3):
        a=j*2*pi/3+.31*i
        u,v=x+.78*cos(a),y+.78*sin(a)
        shade(u,v,.45)
        m='Rose' if (i+j)%3 else 'Jade'
        # Rolled seat with a finger hole and a tubular steel foot rest.
        turned(u,v,0,[(.023,.451),(.168,.451),(.171,.447),(.171,.413),
                      (.177,.411),(.183,.412),(.184,.448),(.181,.459),
                      (.171,.465),(.151,.466),(.049,.462),(.026,.464),(.022,.461)],m)
        turned(u,v,0,[(.141,.399),(.146,.399),(.146,.444),(.141,.444)],'Dark',32)
        turned(u,v,0,[(.151,.169),(.159,.163),(.167,.169),(.159,.178)],'Chrome',32)
        for k in range(4):
            b=a+k*pi/2
            px,py=u+.18*cos(b),v+.18*sin(b)
            shade(px,py,.085)
            roundel(px,py,.017,.023,.034,'Ink',.86,16)
            bar((px,py,.023),(u+.128*cos(b),v+.128*sin(b),.432),.016,'Chrome')
            bar((u+.047*cos(b),v+.047*sin(b),.436),
                (u+.16*cos(b),v+.16*sin(b),.436),.012,m)
    for j in range(2):
        u,v=x-.1+j*.12,y+.25-.08*(i%2)
        shade(u,v,.1,.797)
        roundel(u,v,.88,.042,.163,'Tea' if j else 'Rose')
        roundel(u,v,.97,.042,.037,'Tea' if j else 'Rose',.51)
        roundel(u,v,1,.022,.04,'Brass')
        roundel(u,v,1.028,.011,.018,'Rose' if j else 'Ink',.6)
        for h in (.861,.917):
            roundel(u,v,h,.044,.006,'Jade' if j else 'Rose')
        bar((u,v-.042,.889),(u,v-.045,.889),.019,'Rose' if j else 'Jade',20)
        roundel(u,v,.89,.043,.072,'Canvas')
    roundel(x+.22,y,.875,.047,.15,'Dark',1.3)
    for j in range(7):
        bar((x+.22,y,.83),(x+.22+.049*cos(j),y+.049*sin(j),1.11+.012*sin(j)),.005,'Wood')
    if i in (0,2):
        bowl(x-.12,y-.21,.797)
        if i==0:
            roundel(x-.12,y-.21,.856,.095,.003,'Tea')
            for k in range(5):
                roundel(x-.12+.057*cos(k*1.25),y-.21+.057*sin(k*1.25),
                        .862,.021,.023,'Canvas',.65,12)
        for k in range(2):
            box(x+.1+k*.02,y-.19,.802,.009,.254,.01,'Wood',.22)
    if i in (1,2):
        u,v=x+.02,y-.26 if i==1 else y+.065
        roundel(u,v,.802,.075,.009,'Wood')
        roundel(u,v,.899,.047,.187,'Glass',1.2)
        roundel(u,v,.874,.043,.132,'Tea',1.17)
        bar((u,v,.875),(u+.06,v+.02,1.064),.004,'Rose')
        for j in range(3):
            box(u+.021*cos(j*2.1),v+.021*sin(j*2.1),.942,.029,.029,.023,'Canvas',j)
        shade(u,v,.12,.797)
    if i==3:
        for j in range(3):
            box(x-.125,y-.14,.799+j*.004,.29,.175,.004,'Ceiling',-.2+j*.19)
        bar((x-.2,y-.22,.817),(x-.07,y-.12,.817),.006,'Jade')
# Recessed kitchen, 1.0 m staff entrance at right, open pass above the sill.
group='Kitchen'
box(0,9.22,-.11,8,2.44,.22,'Terrazzo')
box(0,9.22,3.97,8,2.44,.18,'Ceiling')
box(0,10.34,1.95,8,.20,3.9,'Paint')
for s in (-1,1):
    box(3.9*s,9.22,1.95,.2,2.44,3.9,'Paint')
box(-3,7.95,1.16,2,.2,2.32,'Paint')
box(.35,7.95,.48,4.7,.2,.96,'Tile')
box(2.43,7.95,1.63,.54,.20,1.38,'Jade')
box(0,7.95,3.10,8,.2,1.56,'Paint')
for x in (-2,2.16,2.7,3.74):
    box(x,7.82,1.16,.076,.21,2.32,'Dark')
for z in (.96,2.29):
    box(.08,7.83,z,4.23,.33,.067,'Chrome')
box(.08,7.82,1,4.23,.55,.04,'Spar')
# Back kitchen tiled splashback, worktop and base cabinets.
box(0,10.18,1.625,7.5,.06,1.5,'Glaze')
box(0,10.145,2.28,7.5,.02,.069,'Jade')
box(0,9.85,.41,7.42,.68,.82,'Dark')
box(0,9.84,.86,7.5,.75,.08,'Chrome')
for i in range(12):
    x=(i-5.5)*.615
    box(x,9.49,.46,.596,.042,.7,'Jade')
    box(x,9.446,.72,.155,.046,.023,'Chrome')
for z in (1.64,2.12):
    box(.35,9.96,z,5.8,.42,.04,'Chrome')
    for x in (-2.34,-.55,1.22,3.04):
        bar((x,10.11,z-.25),(x,9.79,z),.014,'Dark')
    for i in range(19):
        x=-2.24+.29*i
        if i in ((2,5,10,11,15) if z<2 else (0,1,7,13,14)): continue
        h=.165+.048*(i%4)
        roundel(x,9.87,z+.02+h/2,.086,h,'Tea' if i%3 else 'Porcelain')
        roundel(x,9.87,z+.02+h,.088,.032,'Rose' if i%4 else 'Jade')
        roundel(x,9.87,z+.09,.087,.085,'Canvas' if i%2 else 'Tile')
# Sink and curved tap.
for x in (1.64,2.26):
    box(x,9.83,.906,.57,.46,.014,'Ink')
    box(x,9.83,.914,.52,.40,.008,'Dark')
for k in range(12):
    def tap(t):
        return (1.95,9.94+.136*cos(t),1.18+.14*sin(t))
    bar(tap(k*pi/12),tap((k+1)*pi/12),.014,'Chrome')
bar((1.95,10.076,.89),tap(0),.02,'Chrome')
bar(tap(pi),(1.95,9.804,1.12),.016,'Chrome')
# Tea boiler, level tube, fittings, drip tray, kettles.
# Under-shelf fluorescent strips, wall clips and utensil rail.
for x in (-1.59,.06,1.71):
    box(x,9.864,1.602,1.49,.114,.051,'Dark')
    box(x,9.864,1.568,1.42,.084,.021,'Lamp')
bar((-2.19,10.037,1.442),(.44,10.037,1.442),.014,'Chrome')
for x in (-2.19,.44):
    bar((x,10.036,1.442),(x,10.155,1.442),.018,'Dark')
for j,x in enumerate((-1.79,-1.6,-1.19,-.92,-.73)):
    z=1.104+.048*sin(j)
    bar((x,10.014,z),(x,10.032,1.453),.012,'Chrome')
    bar((x,10.024,1.327),(x,10.032,1.446),.019,'Wood')
    bar((x,10.012,z),(x,9.977,z),.059,'Chrome',24)
    if j%2:
        bar((x,9.976,z),(x,9.971,z),.046,'Ink',24)
for x in (.08,.31,.53):
    for j in range(4):
        roundel(x,9.78,.916+j*.023,.066,.03,'Porcelain',1.55)
group='TeaBar'
box(-1.46,7.82,1.055,.78,.48,.07,'Ink')
roundel(-1.54,7.84,1.47,.218,.76,'Chrome',n=48)
for z,r,h,m in [(1.13,.225,.09,'Dark'),(1.81,.228,.043,'Brass'),
                (1.86,.235,.04,'Chrome'),(1.906,.052,.063,'Ink')]:
    roundel(-1.54,7.84,z,r,h,m,n=48)
for z in (1.3,1.74):
    bar((-1.665,7.69,z),(-1.665,7.61,z),.021,'Brass')
bar((-1.665,7.61,1.3),(-1.665,7.61,1.74),.012,'Tile')
bar((-1.49,7.68,1.32),(-1.49,7.535,1.32),.022,'Brass')
roundel(-1.49,7.535,1.29,.016,.087,'Chrome')
box(-1.49,7.535,1.367,.096,.027,.025,'Rose')
for i in range(9):
    box(-1.66+i*.04,7.626,1.096,.014,.156,.012,'Chrome')
# Spun stainless tea pots with a swaged base, lid lip, arched grip and a
# tapered pouring neck. Keep a clear gap between handles at service height.
def teapot(x,y,r):
    def shell(section,mat):
        turned(x,y,1.021,[(a*r,h*r) for a,h in section],mat,40)
    shell([(.68,0),(.89,0),(.95,.04),(.996,.17),(1,.28),(.959,.61),
           (.792,1.69),(.753,1.81),(.739,1.97),(.751,2.03),(.772,2.07),
           (.751,2.11),(.696,2.11),(.688,1.81),(.58,.11)],'Chrome')
    shell([(.92,.09),(.981,.12),(1,.168),(.99,.205),(.945,.20)],'Dark')
    shell([(.57,2.104),(.78,2.104),(.8,2.14),(.74,2.186),(.57,2.233),
           (.33,2.35),(.18,2.37),(.13,2.29)],'Chrome')
    roundel(x,y,1.021+2.4*r,.144*r,r*.12,'Brass')
    roundel(x,y,1.021+2.52*r,.213*r,r*.136,'Ink',1.19)
    def point(a,h):
        return (x+a*r,y,1.021+h*r)
    handle=[(.762,1.782),(1.16,1.863),(1.34,1.804),(1.415,1.67),
            (1.41,1.50),(1.29,.716),(1.19,.621),(.951,.62)]
    for i,(a,b) in enumerate(zip(handle,handle[1:])):
        bar(point(*a),point(*b),r*(.079 if i in (0,6) else .109),'Chrome' if i in (0,6) else 'Ink')
    for a,b in ((.829,1.72),(.974,.662)):
        for sign in (-1,1):
            bar(point(a,b),(x+a*r,y+sign*r*.21,1.021+b*r),.004,'Brass')
    spout=[(-.704,.635,.344),(-1.062,.797,.305),(-1.278,1.022,.228),
           (-1.46,1.507,.159),(-1.618,1.846,.139),(-1.79,1.986,.152)]
    for (a,b,c),(e,f,g) in zip(spout,spout[1:]):
        start=Vector(point(a,b))
        end=Vector(point(e,f))
        v=end-start
        bm=parts.setdefault((group,'Chrome'),bmesh.new())
        transform=Matrix.Translation((start+end)*.5) @ v.to_track_quat('Z','Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm,segments=20,radius1=r*c,radius2=r*g,depth=v.length+.004,
                              cap_ends=True,matrix=transform)
    bar(point(-1.8,1.994),point(-1.822,2.012),r*.112,'Ink')
    shade(x,y,r*1.34,1.022)
teapot(-.913,7.737,.113)
teapot(-.49,7.843,.087)
# Order rail, lamp housings and clipped tickets.
box(.08,7.62,2.196,4.24,.067,.065,'Dark')
for i,x in enumerate((-.32,-.18,-.04,.1,.83,.97,1.11)):
    box(x,7.609,2.084,.12,.008,.206,'Ceiling' if i%3 else 'Canvas')
    box(x,7.596,2.17,.04,.034,.045,'Chrome')
    for k in range(4):
        box(x,7.602,2.123-k*.026,.069+.02*cos(i+k),.005,.005,'Tea')
for x in (-1.18,1.25):
    box(x,7.48,2.286,1.4,.24,.085,'Jade')
    box(x,7.47,2.238,1.29,.148,.019,'Lamp')
    for dx in (-.52,.52):
        bar((x+dx,7.48,2.31),(x+dx,7.48,2.47),.014,'Dark')
        bar((x+dx,7.48,2.47),(x+dx,7.86,2.47),.014,'Dark')
# Enamel menu in three framed bays.
group='Menu'
box(.08,7.765,2.964,4.54,.16,1.065,'Wood')
for i,x in enumerate((-1.4,.08,1.56)):
    box(x,7.67,2.965,1.445,.06,.99,'Dark')
    box(x,7.632,3.293,1.399,.023,.266,'Rose' if i==1 else 'Jade')
    for z in (2.536,3.134):
        box(x,7.631,z,1.34,.024,.011,'Brass')
box(3.21,7.776,2.56,1.027,.092,.34,'Rose')
for i in range(5):
    box(2.808+i*.199,7.966,2.121,.193,.026,.35+.022*sin(i),'Cotton')
    box(2.808+i*.199,7.948,1.985,.193,.012,.024,'Canvas')
group='Service'
box(.46,6.38,.51,4.7,.75,1.02,'Dark')
for i in range(31):
    box(-1.81+i*.152,5.99,.54,.127,.035,.91,'Wood')
for z in (.123,.968):
    box(.46,5.957,z,4.76,.075,.057,'Jade')
box(.46,6.38,1.055,4.88,.91,.083,'Spar')
box(.46,5.913,1.05,4.89,.03,.034,'Brass')
for x in (-1.37,.43,2.24):
    box(x,5.939,.739,.77,.049,.295,'Brass')
    box(x,5.907,.739,.73,.026,.262,'Jade')
# Cold case with recessed shelves, stock gaps, seal strips and condenser grille.
group='Cooler'
box(-2.9,7.29,1.11,1.24,.67,2.22,'Porcelain')
box(-2.9,6.94,1.12,1.15,.04,1.79,'Dark')
for z in (.151,2.111):
    box(-2.9,6.73,z,1.24,.49,.258,'Porcelain')
box(-2.9,6.469,2.111,1.16,.036,.197,'Jade')
for k in range(6):
    box(-2.95,6.475,.076+k*.03,.96,.03,.016,'Ink')
for j in (-1,1):
    box(-2.9+j*.591,6.73,1.12,.058,.49,1.76,'Porcelain')
    box(-2.9+j*.544,6.795,1.12,.019,.052,1.67,'Lamp')
    for i in range(5):
        z=.321+i*.334
        box(-2.9+j*.277,6.743,z,.548,.368,.024,'Chrome')
        box(-2.9+j*.277,6.55,z,.548,.025,.042,'Porcelain')
        for k in range(4):
            if (j,i,k) in ((1,2,3),(-1,3,1),(1,0,0)): continue
            x=-3.076+j*.269+.117*k
            m=['Tea','Jade','Rose','Canvas','Cotton'][(i+j)%5]
            h=.15 if i%2 else .182
            roundel(x,6.64,z+.012+h/2,.042,h,m,n=16)
            roundel(x,6.64,z+.094,.043,.073,'Canvas' if i%2 else 'Ceiling',n=16)
            roundel(x,6.64,z+.026+h,.042,.028,m,.52,n=16)
            roundel(x,6.64,z+.056+h,.022,.036,'Brass' if i%2 else 'Rose',n=16)
    box(-2.9+j*.277,6.506,1.125,.54,.012,1.732,'Glass')
    for offset in (.022,.536):
        box(-2.9+j*offset,6.491,1.125,.037,.047,1.73,'Ink')
    for z in (.864,1.384):
        box(-2.9+j*.068,6.456,z,.033,.104,.034,'Chrome')
    box(-2.9+j*.068,6.396,1.124,.033,.036,.55,'Chrome')
# Glazed hot cabinet, two trays of scored buns.
group='Bakery'
box(-1.29,6.245,1.173,1.15,.538,.15,'Jade')
box(-1.29,6.245,1.842,1.18,.56,.077,'Jade')
box(-1.29,6.222,1.796,1.042,.372,.024,'Lamp')
for x in (-1.842,-.738):
    for y in (5.995,6.495):
        box(x,y,1.532,.038,.041,.598,'Brass')
    box(x,6.245,1.532,.01,.485,.578,'Glass')
box(-1.29,5.994,1.532,1.07,.008,.565,'Glass')
for i,z in enumerate((1.265,1.538)):
    box(-1.29,6.245,z,1.077,.462,.028,'Chrome')
    box(-1.29,6.014,z+.017,1.072,.026,.05,'Porcelain')
    for k in range(5-i):
        for row in range(2):
            if (i,k,row) in [(0,1,0),(0,4,1),(1,0,0)]: continue
            x,y=-1.7+k*.204+.01*sin(k*5+row),6.137+row*.211
            # Baked crown with a scored diamond crust.
            roundel(x,y,z+.04,.071,.049,'Wood',1.17,28)
            bm=parts.setdefault((group,'Canvas'),bmesh.new())
            rows=[]
            for j in range(10):
                phi=j*pi/20
                rowverts=[]
                for t in range(40):
                    u,v=cos(phi)*cos(t*pi/20),cos(phi)*sin(t*pi/20)
                    depth=.0026*(cos(9*(u+v)) + cos(9*(u-v)))
                    rowverts.append(bm.verts.new((x+u*.087,y+v*.084,z+.063+.057*sin(phi)+depth)))
                if j:
                    for k2 in range(40):
                        bm.faces.new((rows[-1][k2-1],rows[-1][k2],rowverts[k2],rowverts[k2-1])).smooth=True
                rows.append(rowverts)
            bm.faces.new(rows[-1]).smooth=True
# Used trays, nested dishes, napkin dispenser.
for x,n in ((2.18,4),(2.48,2)):
    for k in range(n):
        bowl(x,6.33,1.097+.031*k)
box(1.58,6.22,1.195,.291,.185,.198,'Chrome')
box(1.58,6.22,1.298,.202,.031,.012,'Ink')
box(1.58,6.22,1.335,.161,.008,.072,'Ceiling',.08)
# Small countertop register with a raised customer display, cash drawer and receipt slot.
group='Register'
box(.385,6.233,1.157,.484,.438,.12,'Jade')
for x in (.181,.581):
    for z in (1.14,1.19):
        bar((x,5.991,z),(x,5.988,z),.005,'Ink')
for k in range(12):
    box(.433+k*.012,6.021,1.278,.006,.012,.042,'Dark')
box(.451,6.022,1.242,.298,.008,.008,'Chrome')
box(.336,6.016,1.288,.061,.009,.022,'Brass')
for k in range(3):
    bar((.431+k*.022,6.025,1.313),(.431+k*.022,6.012,1.313),.004,'Lamp' if k==0 else 'Jade')
box(.385,6.006,1.161,.439,.025,.084,'Chrome')
box(.385,5.99,1.17,.16,.016,.019,'Ink')
box(.385,6.22,1.218,.489,.437,.024,'Ink')
roundel(.276,6.135,1.318,.019,.19,'Chrome')
box(.276,6.112,1.44,.235,.071,.107,'Ink')
box(.276,6.078,1.44,.223,.007,.095,'Chrome')
box(.276,6.067,1.494,.239,.045,.009,'Dark')
roundel(.276,6.135,1.264,.032,.064,'Dark')
roundel(.276,6.135,1.296,.03,.012,'Brass')
for x in (.163,.389):
    bar((x,6.081,1.439),(x,6.072,1.439),.004,'Brass')
box(.276,6.073,1.44,.21,.011,.082,'Dark')
box(.215,6.351,1.274,.122,.124,.112,'Ceiling')
box(.215,6.35,1.331,.093,.012,.009,'Ink')
box(.215,6.35,1.374,.072,.003,.082,'Porcelain')

box(.452,6.215,1.28,.32,.38,.105,'Cotton')
box(.452,6.085,1.341,.25,.089,.026,'Dark')
for row in range(4):
    for col in range(5):
        box(.342+col*.055,6.178+row*.05,1.34,.045,.042,.023,
            'Rose' if col==4 else 'Ceiling' if row else 'Jade')
for i in range(3):
    box(.91,6.21,1.102+i*.006,.33,.23,.005,'Porcelain',.03+i*.08)
bar((.78,6.13,1.125),(1,6.18,1.125),.008,'Ink')
for i in range(9):
    box(1.025,6.20+i*.009,1.119,.035+.02*sin(i),.003,.001,'Dark')
# Footed saucers and a cup awaiting service.
for x,y in ((-.272,6.169),(-.503,6.392)):
    shade(x,y,.146,1.098)
    turned(x,y,1.097,[(.041,0),(.057,0),(.092,.013),(.093,.019),(.084,.019),(.034,.009)],'Porcelain')
    roundel(x,y,1.104,.046,.01,'Porcelain')
    turned(x,y,1.109,[(.029,0),(.034,0),(.037,.012),(.049,.041),(.052,.076),
               (.051,.083),(.046,.084),(.046,.072),(.038,.034),(.026,.012)],'Porcelain')
    turned(x,y,1.109,[(.051,.068),(.052,.068),(.053,.074),(.051,.074)],'Jade')
    roundel(x,y,1.17,.046,.004,'Tea')
    for j in range(12):
        def grip(t):
            return (x+.043+.03*sin(t),y,1.151+.023*cos(t))
        bar(grip(j*pi/12),grip((j+1)*pi/12),.006,'Porcelain')
for x in [.43,.91,1.73]:
    shade(x,6.2,.32,1.098)

# Wall clock facing the counter, hands fixed at 16:30 for the art study.
group='Clock'
for y,r,m in [(7.78,.39,'Wood'),(7.717,.366,'Brass'),(7.672,.338,'Porcelain')]:
    bar((-2.89,y,3.01),(-2.89,y-.05,3.01),r,m,48)
for i in range(12):
    a=i*pi/6
    bar((-2.89+.254*sin(a),7.61,3.01+.254*cos(a)),
        (-2.89+.304*sin(a),7.61,3.01+.304*cos(a)),.012,'Dark')
bar((-2.89,7.595,3.01),(-2.89,7.595,2.762),.012,'Ink')
bar((-2.89,7.58,3.01),(-2.76,7.58,2.88),.02,'Ink')
bar((-2.89,7.565,3.01),(-2.89,7.538,3.01),.026,'Rose')

# Original enamel milk-tea panel facing the tables.
group='TeaPanel'
for x,w,h,m in [(3.772,1.63,1.124,'Wood'),(3.748,1.571,1.065,'Brass'),
                (3.733,1.534,1.028,'Rose')]:
    box(x,3.31,2.596,.026,w,h,m)
for z in (2.286,2.915):
    box(3.715,3.31,z,.007,1.376,.011,'Canvas')
for j in (-1,1):
    for k in range(3):
        box(3.715,3.31+j*(.42+.031*k),2.466+.039*k,.008,.364-.073*k,.012,'Canvas')
bar((3.714,3.185,2.465),(3.704,3.185,2.465),.079,'Porcelain',32)
bar((3.702,3.185,2.465),(3.698,3.185,2.465),.055,'Rose',32)
for i in range(13):
    t=i/12
    box(3.707,3.31,2.353+.016*i,.011,.135+.158*t**.52,.019,'Porcelain')
box(3.711,3.31,2.339,.012,.439,.023,'Canvas')
box(3.703,3.31,2.55,.012,.305,.02,'Tea')
group='CoatRail'
box(3.736,3.29,1.89,.105,2.34,.14,'Wood')
for i in range(7):
    y=2.32+i*.325
    bar((3.69,y,1.9),(3.59,y,1.947),.016,'Brass')
    roundel(3.59,y,1.947,.026,.037,'Brass')
for i,mat in [(0,'Cotton'),(4,'Linen')]:
    y=2.32+i*.325
    bm=parts.setdefault(('Cloth',mat),bmesh.new())
    rows=[]
    for j in range(17):
        row=[]
        v=j/16
        for k in range(33):
            t=k/32-.5
            width=.046+.32*(1-(1-v)**3)
            fold=.022*sin(t*21+i+v)*(.32+v)
            z=1.951-.69*v-.11*abs(t)+.018*v*cos(t*13+i)
            row.append(bm.verts.new((3.58+fold,y+t*width,z)))
            if j and k:
                f=bm.faces.new((rows[-1][k-1],rows[-1][k],row[k],row[k-1]))
                f.smooth=True
        rows.append(row)
    bmesh.ops.solidify(bm,geom=list(bm.faces),thickness=.004)
for x in [-1.85,1.85]:
    for y in [1.94,4.42]:
        bar((x,y,3.9),(x,y,2.81),.013,'Ink')
        roundel(x,y,2.72,.295,.19,'Jade',.21)
        roundel(x,y,2.62,.252,.021,'Lamp')
        roundel(x,y,2.59,.073,.074,'Lamp')
group='Fan'
roundel(0,3.25,3.53,.032,.74,'Dark')
roundel(0,3.25,3.14,.152,.174,'Jade')
for i in range(3):
    a=i*2*pi/3
    box(.5*cos(a),3.25+.5*sin(a),3.135,.79,.155,.035,'Wood',a)

group='StreetBackdrop'
box(0,-11,-.23,36,6,.23,'Stone')
box(0,-15,-.12,36,2,.22,'Stone')
for i in range(-5,6):
    box(i*3,-10.7,-.105,1.53,.09,.012,'Canvas')
    box(i*3,-8.04,-.07,2.99,.16,.133,'Ceiling')
    box(i*3,-13.96,-.07,2.99,.16,.133,'Ceiling')
    box(i*3,-16,4.15,3,.42,8.3,['Paint','Ceiling','Tile'][i%3])
    box(i*3,-15.69,1.53,2.62,.22,3.06,'Dark')
    for k in range(25):
        box(i*3,-15.53,.06+k*.12,2.51,.12,.114,'Jade' if i%2 else 'Wood')
    box(i*3,-15.65,3.45,3,.6,.22,'Lime')
    for z in [4.97,7.32]:
        box(i*3,-15.73,z,2.1,.16,1.59,'Dark')
        for j in range(3):
            box(i*3+(j-1)*.655,-15.62,z,.61,.09,1.46,'Jade' if (i+j)%4 else 'Canvas')
        box(i*3,-15.56,z-.85,2.25,.51,.11,'Ceiling')
        for j in range(11):
            bar((i*3+(j-5)*.2,-15.34,z-.85),(i*3+(j-5)*.2,-15.34,z-.28),.016,'Dark')
        box(i*3,-15.34,z-.28,2.1,.044,.044,'Dark')

for (group,m),bm in parts.items():
    bm.normal_update()
    if m not in ('Glass','Contact') and group not in ('Arch','Cloth'):
        edges=[e for e in bm.edges if e.is_manifold and not any(f.smooth for f in e.link_faces) and e.calc_face_angle()>.65]
        if edges:
            bmesh.ops.bevel(bm,geom=edges,offset=.007,segments=2,affect='EDGES',clamp_overlap=True)
    bm.normal_update()
    uv=bm.loops.layers.uv.verify()
    for f in bm.faces if m!='Contact' else []:
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        for loop in f.loops:
            p=loop.vert.co
            u,v=p[1 if axis==0 else 0],p[1 if axis==2 else 2]
            if m=='Glaze':
                u-=.025 if axis==0 else 0
                v-=.16 if axis==0 else .875
            loop[uv].uv=(u,v)
    mesh=bpy.data.meshes.new(group+'_'+m)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(materials[m])
    obj=bpy.data.objects.new(mesh.name,mesh)
    bpy.context.collection.objects.link(obj)
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'IceRoom.blend'))
bpy.ops.export_scene.fbx(filepath=str(dest/'IceRoom.fbx'),object_types={'MESH'},bake_anim=False,
                         apply_scale_options='FBX_SCALE_UNITS',use_triangles=True)
