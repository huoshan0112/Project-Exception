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
               Bark='74604f', WarmPane='ffc67e', Shutter='83898b', Leaf='437441', Shoot='98b154', Road='484948', Spar='ddddcc', Glaze='fff7e1', Paint='d4c5a1', Contact='34291e', Terrazzo='f5f1de',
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
box(0,-4,-.13,36,8,.24,'Stone')

box(0,2.95,3.97,8,10.1,.18,'Ceiling')
box(0,-1.9,5.43,12.687,.26,2.8,'Paint')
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
    for j in range(1 if i==3 else 2):
        u=x+(-.18,.13,.005,-.309)[i]+j*.109
        v=y+(.245,-.08,.21,.103)[i]+j*.019
        shade(u,v,.1,.797)
        sauce='Tea' if j else 'Rose'
        turned(u,v,.797,[(.021,0),(.035,0),(.041,.006),(.042,.012),
                         (.042,.142),(.041,.152),(.037,.163),(.027,.174),
                         (.022,.185),(.022,.195),(.017,.195),(.016,.013)],sauce,28)
        roundel(u,v,1,.022,.04,'Brass')
        roundel(u,v,1.028,.011,.018,'Rose' if j else 'Ink',.6)
        for h in (.861,.917):
            roundel(u,v,h,.044,.006,'Jade' if j else 'Rose')
        bar((u,v-.042,.889),(u,v-.045,.889),.019,'Rose' if j else 'Jade',20)
        roundel(u,v,.89,.043,.072,'Canvas')
    holder=((.133,.29),(.296,.182),(-.148,.286),(-.296,.245))[i]
    hx,hy=x+holder[0],y+holder[1]
    turned(hx,hy,.798,[(.032,0),(.047,0),(.061,.15),(.053,.15),(.04,.016)],'Jade',24)
    roundel(hx,hy,.807,.043,.014,'Dark')
    shade(hx,hy,.118,.797)
    for h2 in (.824,.931):
        roundel(hx,hy,h2,.051 if h2<.9 else .061,.007,'Brass')
    for j in range(7):
        bar((hx,hy,.82),(hx+.049*cos(j+i),hy+.049*sin(j+i),1.11+.012*sin(j)),.005,'Wood')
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
        # Distinct stock markings rather than unprinted cylinders.
        for h2 in (.054,.127):
            roundel(x,9.87,z+h2,.088,.006,'Jade' if i%2 else 'Rose')
        bar((x,9.784,z+.09),(x,9.776,z+.09),.028,'Rose' if i%2 else 'Dark',20)
        for k in range(3):
            box(x+.038,9.789,z+.102-k*.011,.023,.008,.004,'Tea')
        if i%3==0:
            roundel(x,9.87,z+.047+h,.031,.028,'Brass',1.24,16)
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

# Exterior props below the arcade. Furniture leaves the central 1.65 m clear.
group='Arcade'
# Angled two-sided timber specials board with a hinged foot.
for x in (-1.89,-1.23):
    bar((x,-1.516,.012),(x,-1.336,1.21),.031,'Wood')
    bar((x,-1.087,.012),(x,-1.336,1.21),.031,'Wood')
    bar((x-.034,-1.336,1.17),(x+.034,-1.336,1.17),.023,'Brass')
box(-1.56,-1.468,.691,.661,.043,.891,'Wood')
box(-1.56,-1.498,.691,.597,.02,.827,'Dark')
for z in (.398,.867):
    box(-1.56,-1.516,z,.507,.012,.008,'Canvas')
bar((-1.92,-1.336,1.21),(-1.2,-1.336,1.21),.036,'Wood')
# Woven mat with rubber edges.
box(0,-.512,-.004,1.586,.78,.011,'Dark')
for j in range(24):
    box(0,-.862+j*.03,.002,1.5,.021,.006,'Wood' if j%6 else 'Canvas')
# Door stickers, brass pull plates, a printed takeaway flyer and a curb number.
for x in (-.893,.893):
    box(x,-.121,1.21,.087,.026,.324,'Brass')
    bar((x,-.182,1.109),(x,-.182,1.311),.015,'Chrome')
    for z in (1.109,1.311):
        bar((x,-.182,z),(x,-.113,z),.014,'Chrome')
box(1.265,-.036,1.727,.56,.037,.29,'Brass')
box(1.265,-.059,1.727,.531,.013,.257,'Rose')
box(1.265,-.022,1.367,.481,.016,.31,'Porcelain')
box(1.265,-.034,1.45,.456,.009,.12,'Jade')
box(-3.6,-2.137,2.398,.425,.04,.295,'Porcelain')
box(-3.6,-2.165,2.398,.389,.02,.257,'Dark')
for x in (-2.73,-2.356):
    bar((x,-.162,2.45),(x,-.162,1.915),.006,'Brass')
box(-2.54,-.164,1.765,.94,.074,.347,'Jade')
box(-2.54,-.21,1.765,.893,.023,.3,'Rose')
# Old service meter, fuse box, utility conduit and condensate drain.
for x in (-3.02,-2.652,-2.284):
    box(x,-.288,3.322,.315,.203,.434,'Cotton')
    box(x,-.399,3.367,.249,.025,.198,'Ink')
    box(x,-.424,3.348,.194,.02,.079,'Porcelain')
    for i in range(6):
        box(x-.084+.032*i,-.444,3.35,.021,.02,.056,'Ink' if i<5 else 'Rose')
    for z in (3.17,3.203):
        box(x,-.398,z,.204,.023,.014,'Dark')
    bar((x,-.323,3.52),(x,-.323,3.733),.024,'Chrome')
bar((-3.28,-.325,3.733),(-2.28,-.325,3.733),.027,'Chrome')
bar((2.99,-.417,3.196),(3.28,-.417,3.196),.031,'Ceiling')
bar((3.28,-.417,3.196),(3.28,-.417,.031),.027,'Ceiling')
for z in (.39,1.782,2.56):
    bar((3.28,-.457,z),(3.28,-.292,z),.036,'Chrome')
for x in (-1.65,1.65):
    box(x,-.82,3.774,1.491,.201,.137,'Chrome')
    box(x,-.82,3.688,1.402,.159,.041,'Lamp')
# Radial leaves with mid-ribs, pointed tips and a bowed silhouette.
def planter(x,y,z,r,count):
    roundel(x,y,z+.84*r,.708*r,1.68*r,'Wood',1.384,32)
    roundel(x,y,z+1.566*r,1.04*r,.26*r,'Wood',1,32)
    roundel(x,y,z+1.71*r,.945*r,.035*r,'Tea',1,32)
    roundel(x,y,z+1.47*r,1.021*r,.064*r,'Canvas',1,32)
    for i in range(count):
        a=i*2.4+3*x
        length=r*(1.53+.72*cos(i*7.84))
        height=r*(1.67+1.18*sin(i*4.74))
        origin=Vector((x+.24*r*cos(a),y+.24*r*sin(a),z+1.71*r))
        mat=['Leaf','Jade','Leaf','Shoot','Leaf','Dark'][i%6]
        bm=parts.setdefault((group,mat),bmesh.new())
        for j in range(8):
            t=j/7
            mid=origin+Vector((cos(a)*length*t,sin(a)*length*t,
                               height*t+1.23*r*sin(t*pi*.876)))
            width=r*(.014+.303*sin(t*pi)**.81)
            tangent=Vector((-sin(a),cos(a),sin(i)*.5))*width
            row=[bm.verts.new(mid+sign*tangent+Vector((0,0,abs(sign)*width*.38)))
                 for sign in (-1,0,1)]
            if j:
                for k in (0,1):
                    bm.faces.new((last[k],row[k],row[k+1],last[k+1])).smooth=True
            last=row
for x,y,r in ((2.85,-1.478,.335),(2.224,-1.27,.189),(-2.902,-.956,.241)):
    planter(x,y,-.01,r,27)
    shade(x,y,r*1.85,-.008)
# Bottle return crates. Moulded ribs, carrying handles and mixed glass empties.
for x,y,z in ((-2.46,-.62,0),(-2.46,-.62,.339),(-2.544,-1.183,0)):
    box(x,y,z+.024,.58,.428,.047,'Rose')
    for h in (.098,.223,.314):
        box(x,y,z+h,.582,.43,.046,'Rose')
    for j in (-1,1):
        for k in range(7):
            box(x+(k-3)*.092,y+j*.201,z+.17,.029,.032,.334,'Rose')
        for k in range(5):
            box(x+j*.275,y+(k-2)*.095,z+.17,.029,.029,.33,'Rose')
    for j in range(4):
        for k in range(3):
            if (j+k*2)%5==0:continue
            xx,yy=x+(j-1.5)*.125,y+(k-1)*.119
            m='Jade' if (j+k)%2 else 'Tea'
            roundel(xx,yy,z+.157,.047,.229,m,1,12)
            roundel(xx,yy,z+.309,.047,.075,m,.41,12)
            roundel(xx,yy,z+.365,.021,.065,m,1,12)
            roundel(xx,yy,z+.397,.024,.012,'Brass',1,12)
# Side street elevation. Keep the shop identifiable against different neighbours.
group='Frontage'
for side in (-1,1):
    for b in range(3):
        cx=side*(8.572+4.51*b)
        top=9.68+2.89*((b+int(side>0))%3)
        paint=['Tile','Lime','Paint'][(b+side)%3]
        trim=['Rose','Jade','Dark'][(b-side)%3]
        box(cx,.27,top*.5,4.542,4.5,top,paint)
        box(cx,-2.126,1.621,3.971,.259,3.248,'Dark')
        box(cx,-2.287,3.452,4.38,.352,.755,trim)
        for z in (3.145,3.765):
            box(cx,-2.477,z,4.21,.03,.025,'Canvas')
        for dx in (-1.842,-1.23,-.613,0,.613,1.23,1.842):
            box(cx+dx,-2.345,1.533,.067,.114,3.07,'Chrome')
        for h in (.17,.84,2.352,3.031):
            box(cx,-2.345,h,3.792,.114,.089,'Chrome')
        for k in range(6):
            box(cx+(k-2.5)*.612,-2.279,1.59,.567,.032,1.412,'Cotton' if (k+b)%4 else 'Canvas')
        for level in range(2+b%2):
            z=5.42+level*2.85
            box(cx,-2.077,z-1.244,4.496,.47,.135,'Ceiling')
            for dx in (-.977,.977):
                box(cx+dx,-2.087,z,1.62,.162,1.732,'Dark')
                for j in [-1,1]:
                    box(cx+dx+j*.382,-2.182,z,.688,.062,1.612,
                        'WarmPane' if (j+side+b+level+int(dx>0))%5==1 else 'Ink')
                for h in (-.5,.503):
                    box(cx+dx,-2.247,z+h,1.614,.086,.059,trim)
            box(cx,-2.504,z-.914,3.95,1.06,.145,'Lime')
            bar((cx-1.895,-2.999,z+.102),(cx+1.895,-2.999,z+.102),.036,'Chrome')
            for j in range(21):
                bar((cx+(j-10)*.189,-2.999,z-.918),(cx+(j-10)*.189,-2.999,z+.102),.016,'Dark')
            if level==0:planter(cx+side,-2.698,z-.84,.245,18)
    box(side*3.874,-2.106,6.796,.108,.143,5.93,'Ceiling')
    for z in (5.195,6.243,7.857,8.909):
        box(side*3.874,-2.106,z,.15,.165,.074,'Dark')
box(0,.12,8.312,12.714,4.289,3.04,'Paint')
box(0,-2.16,6.851,12.75,.463,.15,'Lime')
box(0,-2.13,9.812,12.804,.507,.21,'Lime')
for x in (-4.923,-2.406,0,2.406,4.923):
    box(x,-2.112,8.264,1.845,.152,1.688,'Jade')
    for i in range(3):
        box(x+(i-1)*.59,-2.215,8.292,.53,.084,1.481,'Ink' if (i+int(x*3))%4 else 'WarmPane')
    box(x,-2.29,8.61,1.812,.076,.048,'Jade')
    box(x,-2.156,7.331,2.036,.45,.136,'Lime')
for x in (-2,2):
    box(x,-2.387,4.989,1.864,.74,.1,'Lime')
    for dx in (-.873,.873):
        bar((x+dx,-2.74,5.579),(x+dx,-2.247,5.579),.026,'Chrome')
    bar((x-.873,-2.74,5.579),(x+.873,-2.74,5.579),.027,'Chrome')
    for j in range(13):
        bar((x+(j-6)*.1455,-2.74,5.013),(x+(j-6)*.1455,-2.74,5.579),.012,'Chrome')
    planter(x+.349,-2.465,5.041,.185,17)
    planter(x-.307,-2.465,5.041,.146,13)
# Short projecting vertical light box and mounting steelwork.
for z in (3.25,5.22):
    box(-4.214,-2.782,z,.082,1.471,.08,'Dark')
    bar((-4.214,-2.057,z+.424),(-4.214,-2.735,z),.026,'Chrome')
box(-4.214,-3.479,4.237,.81,.294,2.417,'Dark')
box(-4.214,-3.642,4.237,.714,.039,2.319,'Rose')
for x in (-4.539,-3.889):
    box(x,-3.674,4.237,.024,.025,2.252,'Lamp')
# Street fixtures outside the arcade.
group='Pavement'
for x in (-5.34,7.12):
    roundel(x,-7.311,.238,.184,.494,'Ink',.757)
    roundel(x,-7.311,3.22,.098,6.418,'Dark',.581)
    for j in range(5):
        roundel(x,-7.311,.588+.193*j,.102,.096,'Canvas')
    for h in (4.92,5.715,6.179):
        box(x,-7.31,h,.095,1.575,.074,'Wood')
        for dy in (-.625,0,.625):
            roundel(x,-7.31+dy,h+.094,.066,.191,'Porcelain')
    bar((x,-7.31,4.294),(x,-8.7,4.719),.041,'Chrome')
    box(x,-8.88,4.68,.355,.71,.112,'Dark')
    box(x,-8.88,4.608,.291,.635,.045,'Lamp')
for h,dy,sag in ((5.12,.625,.83),(5.12,-.625,.616),(5.915,0,.926),(6.38,.625,.762)):
    for start,end in ((-18,-5.34),(-5.34,7.12),(7.12,18)):
        def wire(t):
            return (start+(end-start)*t,-7.31+dy,h-4*sag*t*(1-t))
        for j in range(14):
            bar(wire(j/14),wire((j+1)/14),.013,'Ink',8)
for x in (-7.13,-4.263,4.561,6.289):
    roundel(x,-7.589,.381,.07,.776,'Dark')
    for z in (.568,.693):
        roundel(x,-7.589,z,.073,.059,'Canvas')
    roundel(x,-7.589,.043,.143,.091,'Ink',.794)
for x in (-3.41,3.41):
    box(x,-7.737,-.003,.683,.326,.012,'Ink')
    for j in range(16):
        box(x+(j-7.5)*.041,-7.737,.004,.021,.313,.01,'Chrome')
for j in range(7):
    box(-3.76,-8.689-j*.746,-.11,2.703,.38,.007,'Porcelain')
for x in (-1.182,5.51):
    roundel(x,-12.734,-.111,.344,.007,'Ink',1,48)
    roundel(x,-12.734,-.106,.319,.006,'Chrome',1,48)
    for j in range(-5,6):
        box(x,-12.734+j*.05,-.102,.522*(1-(j/6)**2)**.5,.017,.004,'Dark')

# Neighbouring shop awnings and retrofitted window coolers.
group='Tenants'
for x,z in ((-5.024,5.512),(4.881,5.461),(3.655,7.649),(-8.171,8.55)):
    y=-2.338 if x!=-8.171 else -3.247
    box(x,y,z,1.096,.494,.718,'Ceiling')
    bar((x-.139,y-.248,z),(x-.139,y-.283,z),.29,'Ink',36)
    for k in range(-8,9):
        t=k*.033
        w=(.0841-t*t)**.5
        bar((x-.139-w,y-.29,z+t),(x-.139+w,y-.29,z+t),.007,'Chrome',8)
    for dx in (-.415,.415):
        box(x+dx,y,z-.398,.071,.716,.078,'Dark')
        bar((x+dx,y-.336,z-.39),(x+dx,y+.328,z-.721),.023,'Dark')
    for k in range(8):
        box(x+.349,y-.27,z-.188+.052*k,.231,.025,.021,'Dark')
    bar((x+.419,y-.033,z-.341),(x+.419,y-.033,z-1.1),.021,'Chrome')
for x in (-8.572,8.572,-13.082):
    for j in range(16):
        m=('Jade' if x<0 else 'Rose') if j%2==0 else 'Canvas'
        panel=bmesh.ops.create_cube(parts.setdefault((group,m),bmesh.new()),size=1)['verts']
        for v in panel:
            v.co=(x+(j-7.5+v.co.x)*.258,-2.993+1.179*v.co.y,2.913+.493*v.co.y+.041*v.co.z)
        box(x+(j-7.5)*.258,-3.58,2.57,.258,.033,.216,m)
    for side in (-1,1):
        bar((x+side*2,-2.351,2.219),(x+side*2,-3.567,2.633),.026,'Chrome')
    box(x,-3,2.666,2.65,.107,.055,'Lamp')
# Backlit photo samples and a counter with display stock.
for j in range(3):
    x=7.345+j*.982
    box(x,-2.456,1.667,.863,.119,1.129,'Wood')
    box(x,-2.524,1.667,.785,.026,1.052,'Porcelain')
    box(x,-2.549,1.719,.719,.026,.878,['Cotton','Canvas','Tile'][j])
    bar((x,-2.567,1.883),(x,-2.589,1.883),.123,'Rose',28)
    for k in range(4):
        box(x-.173+.116*k,-2.591,1.437,.107,.025,.144+.084*((k+j)%3),'Jade')
    box(x,-2.614,1.329,.715,.015,.088,'Dark')
for z in (.248,.661,1.071,1.49):
    box(-8.48,-2.693,z,3.018,.694,.069,'Wood')
    for i in range(9):
        x=-9.789+.328*i
        if z<1.4:
            roundel(x,-2.685,z+.191,.129,.313,'Chrome')
            roundel(x,-2.685,z+.18,.131,.184,['Rose','Jade','Canvas'][(i+int(z*7))%3])
        else:
            box(x,-2.669,z+.14,.301,.315,.212,'Canvas')
            box(x,-2.841,z+.14,.226,.038,.081,'Rose')
for x in (-9.993,-6.981):
    for y in (-2.418,-2.972):
        box(x,y,.819,.052,.061,1.63,'Dark')
# Iron gates. The closed roll-up slats use a filtered normal map.
for x in (-4.97,4.97):
    box(x,-2.156,1.614,1.813,.075,3.213,'Shutter')
    box(x,-2.199,.081,1.83,.061,.129,'Dark')
    for dx in (-.91,.91):
        box(x+dx,-2.199,1.621,.071,.126,3.264,'Dark')
    box(x,-2.249,.24,.283,.053,.074,'Chrome')
    box(x,-2.287,.239,.156,.035,.032,'Ink')
    box(x,-2.11,3.431,1.993,.378,.383,'Cotton')
    box(x,-2.31,3.41,1.916,.033,.258,'Dark')
# Linen rail with sagging towels on one upper balcony.
for j,m in enumerate(('Cotton','Linen','Canvas','Ceiling')):
    x=-9.881+j*.684
    bm=parts.setdefault(('Laundry',m),bmesh.new())
    for k in range(8):
        v=k/7
        row=[]
        for t in range(15):
            u=t/14
            row.append(bm.verts.new((x+.503*u,-3.019-.028*cos(u*18+j)-.126*v*v,
                                  5.56-(.657+.15*cos(j))*v+.041*cos(u*7)*v)))
            if t and k:
                bm.faces.new((last[t-1],last[t],row[t],row[t-1])).smooth=True
        last=row
    box(x+.25,-3.012,5.555,.523,.104,.043,m)
# Roadside shade trees: uneven limbs, hanging aerial roots and small leaf sprays.
import random
def banyan(x,y,height,seed):
    rng=random.Random(seed)
    def limb(begin,end,r1,r2):
        bm=parts.setdefault((group,'Bark'),bmesh.new())
        d=end-begin
        pose=Matrix.Translation((begin+end)*.5) @ d.to_track_quat('Z','Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm,segments=9,radius1=r1,radius2=r2,depth=d.length,cap_ends=True,matrix=pose)
    base=Vector((x,y,0))
    trunk=base+Vector((.143,.036,height*.68))
    limb(base,trunk,.216,.146)
    for i in range(8):
        a=2.4*i
        limb(base+Vector((.281*cos(a),.281*sin(a),0)),base+Vector((.076,.02,1.496)),.105,.034)
    for i in range(11):
        a=i*2.4+seed
        dist=rng.uniform(.92,2.141)
        end=base+Vector((dist*cos(a),dist*sin(a),height+rng.uniform(-.48,1.043)))
        joint=trunk.lerp(end,.56)+Vector((.14,.12,.227))
        limb(trunk,joint,.107,.074)
        limb(joint,end,.075,.028)
        for j in range(7):
            b=j*2.4
            tip=end+Vector((.716*cos(b),.682*sin(b),rng.uniform(-.346,.689)))
            limb(joint.lerp(end,.864),tip,.037,.009)
            if j%3==0:
                bar(tip,tip+Vector((.036,-.029,-rng.uniform(.61,1.597))),.006,'Bark',6)
            for k in range(52):
                delta=Vector((rng.uniform(-.796,.796),rng.uniform(-.795,.795),rng.uniform(-.52,.518)))
                mid=tip+delta
                angle=rng.uniform(0,pi*2)
                axis=Vector((cos(angle),sin(angle),rng.uniform(-.8,.8)))*rng.uniform(.135,.233)
                wing=Vector((-sin(angle),cos(angle),rng.uniform(-.55,.56)))*rng.uniform(.057,.104)
                m=rng.choice(['Leaf','Leaf','Jade','Shoot'] if delta.z>.158 else ['Leaf','Leaf','Dark'])
                bm=parts.setdefault((group,m),bmesh.new())
                vs=[bm.verts.new(v) for v in (mid-axis,mid-wing,mid+Vector((0,0,.04)),mid+wing,mid+axis)]
                for face in ((0,1,2),(0,2,3),(2,1,4),(3,2,4)):
                    bm.faces.new([vs[k] for k in face]).smooth=True
    for s in (-1,1):
        box(x+.562*s,y,.073,.093,1.217,.166,'Lime')
        box(x,y+.562*s,.073,1.055,.093,.166,'Lime')
    box(x,y,.051,1.05,1.05,.126,'Tea')
    shade(x,y,1.42,-.007)
group='Trees'
banyan(-6.049,-5.813,4.37,62)
banyan(6.386,-5.827,4.791,67)

# Step-through delivery cycle, hub brakes, basket, rear carrier and stand.
group='Cycle'
def cycle(cx,cy,angle):
    def pt(x,z,y=0):
        return (cx+x*cos(angle)-y*sin(angle),cy+x*sin(angle)+y*cos(angle),z-.009)
    def tube(a,b,r=.014,m='Jade'):
        bar(pt(*a),pt(*b),r,m,10)
    def ring(x,z,radius,section,m,depth=0,steps=48):
        bm=parts.setdefault((group,m),bmesh.new())
        for i in range(steps):
            a=i*2*pi/steps
            row=[]
            for j in range(8):
                t=j*pi/4
                r=radius+section*cos(t)
                row.append(bm.verts.new(pt(x+r*cos(a),z+r*sin(a),depth+section*sin(t))))
            if i==0:start=row
            else:
                for j in range(8):
                    bm.faces.new((prev[j-1],prev[j],row[j],row[j-1])).smooth=True
            prev=row
        for j in range(8):
            bm.faces.new((prev[j-1],prev[j],start[j],start[j-1])).smooth=True
    for x in (-.549,.549):
        ring(x,.339,.313,.026,'Ink')
        ring(x,.339,.289,.011,'Chrome')
        tube((x,.339,-.077),(x,.339,.077),.037,'Chrome')
        for k in range(24):
            a=k*pi/12
            tube((x,.339,.031*(-1)**k),(x+.289*cos(a),.339+.289*sin(a)),.0021,'Chrome')
        for j in range(19):
            def guard(t):
                return (x+.356*cos(t),.339+.356*sin(t))
            tube(guard(.44+j*.142),guard(.44+(j+1)*.142),.014,'Chrome')
    for side in (-1,1):
        d=side*.068
        tube((-.549,.339,d),(-.211,.735,.016*side))
        tube((-.549,.339,d),(-.079,.324,d))
        tube((.549,.339,d),(.422,.714,.019*side),.019)
        tube((-.549,.339,d),(-.669,.746,d),.008,'Chrome')
        tube((-.728,.746,d),(-.255,.746,d),.012,'Chrome')
        tube((.365,1.044),(.298,1.063,.263*side),.012,'Chrome')
        tube((.326,1.059,.164*side),(.298,1.063,.29*side),.021,'Tea')
        tube((-.079,.324,d),(-.079-.12*side,.324-.12*side,d),.014,'Chrome')
        tube((-.079-.12*side,.324-.12*side,d),(-.079-.12*side,.324-.12*side,.154*side),.021,'Ink')
    for dx in (-.709,-.571,-.42,-.285):
        tube((dx,.746,-.068),(dx,.746,.068),.008,'Chrome')
    tube((-.079,.324),(-.234,.849),.02)
    tube((-.08,.324),(.123,.409),.028)
    tube((.123,.409),(.414,.742),.026)
    tube((-.145,.536),(.411,.799),.016)
    tube((.422,.714),(.374,.918),.023)
    tube((.374,.918),(.365,1.044),.014,'Chrome')
    tube((-.234,.849),(-.25,.919),.014,'Chrome')
    tube((-.298,.916),(-.162,.906),.044,'Tea')
    tube((-.288,.916,-.055),(-.288,.916,.055),.045,'Tea')
    tube((-.254,.335),(-.354,.014,-.165),.009,'Chrome')
    ring(-.079,.324,.088,.013,'Chrome',-.063,24)
    for dz in (.052,-.052):
        tube((-.549,.339+dz*.58,-.068),(-.079,.324+dz*1.58,-.068),.005,'Ink')
    for h in (.74,.802,.924,.99):
        for d in (-.158,.158):
            tube((.459,h,d),(.731,h,d),.006,'Chrome')
        for x in (.459,.731):
            tube((x,h,-.158),(x,h,.158),.006,'Chrome')
    for j in range(9):
        for d in (-.158,.158):
            x=.459+.034*j
            tube((x,.74,d),(x,.99,d),.004,'Chrome')
    tube((.404,.82),(.459,.82),.019,'Chrome')
    tube((.423,.79),(.599,.742),.012)
    for dx in (-.55,.55):
        px,py,_=pt(dx,0)
        shade(px,py,.29,-.008)
cycle(2.59,-2.967,-.153)

# Across the road, preserve the pavement clear width. The camera can see
# behind the glazed cooler and both ways along the road on the return walk.
group='StreetBackdrop'
box(0,-11,-.23,108,6,.23,'Road')
box(0,-15,-.12,108,2,.22,'Stone')
for x in (-36,36):
    box(x,-4,-.13,36,8,.24,'Stone')
for i in range(-16,17):
    if i!=-1:box(i*3,-10.7,-.105,1.53,.09,.012,'Canvas')
    box(i*3,-8.04,-.07,2.99,.16,.133,'Ceiling')
    box(i*3,-13.96,-.07,2.99,.16,.133,'Ceiling')
for i in range(-7,8):
    x=i*4.14
    m=['Tile','Ceiling','Paint','Lime','Paint'][i%5]
    trim=['Jade','Dark','Rose','Cotton'][i%4]
    levels=[2,3,2,4,3][i%5]
    height=3.9+levels*2.835
    box(x,-18.521,height/2,4.139,5.19,height,m)
    box(x,-15.846,1.54,3.77,.192,3.08,'Dark')
    box(x,-15.726,3.26,4.064,.356,.66,trim)
    for z in (2.992,3.529):
        box(x,-15.537,z,3.963,.018,.021,'Canvas')
    if i%4==1:
        box(x,-15.677,1.476,3.626,.146,2.95,'Shutter')
        box(x,-15.59,.158,.246,.05,.103,'Dark')
    else:
        for j in range(5):
            dx=x+(j-2)*.707
            box(dx,-15.698,1.607,.681,.097,2.561,'WarmPane' if (i+j)%5 else 'Ink')
            box(dx,-15.606,.574,.68,.057,1.054,trim)
            box(dx,-15.61,1.841,.672,.041,1.59,'Glass')
            box(dx,-15.563,2.491,.701,.074,.061,'Dark')
            if j!=2:
                for k in range(3):
                    h=1.186+k*.388
                    box(dx,-15.605,h,.692,.15,.04,'Wood')
                    for t in range(4):
                        if (i+j+k+t)%5==0:continue
                        box(dx+(t-1.5)*.151,-15.573,h+.127,.128,.076,.201+.041*sin(j+t),
                            ['Tea','Linen','Canvas','Jade','Cotton'][((i+j)*3+k+t)%5])
        for j in (-1,1):
            box(x+j*.29,-15.531,1.4,.031,.072,.507,'Brass')
        box(x,-15.401,2.877,3.794,.964,.115,trim)
        box(x,-15.225,2.799,1.881,.122,.066,'Lamp')
    box(x,-15.821,3.698,4.138,.62,.189,'Lime')
    for level in range(levels):
        z=5.075+level*2.835
        for dx in (-.932,.932):
            box(x+dx,-15.801,z,1.498,.205,1.678,'Dark')
            lit=(i*7+level*3+int(dx>0))%5 in (1,4)
            for j in (-1,1):
                box(x+dx+j*.341,-15.668,z,.626,.119,1.527,'WarmPane' if lit else 'Ink')
            box(x+dx,-15.59,z+.32,1.449,.054,.046,trim)
            box(x+dx,-15.627,z-.865,1.697,.703,.132,'Ceiling')
            if (i+level)%2==0:
                for j in range(9):
                    bar((x+dx+(j-4)*.17,-15.296,z-.85),(x+dx+(j-4)*.17,-15.296,z-.191),.014,'Dark')
                box(x+dx,-15.296,z-.191,1.45,.042,.046,'Dark')
        if (i-level)%2:
            box(x-.91,-15.584,z-1.163,.879,.41,.488,'Cotton')
            bar((x-1.058,-15.37,z-1.163),(x-1.058,-15.329,z-1.163),.201,'Ink',24)
            for k in range(7):
                box(x-1.058,-15.314,z-1.31+k*.051,.355,.016,.013,'Chrome')
    box(x+1.968,-15.516,height*.5,.081,.119,height,'Chrome')
    box(x,-15.883,height,4.151,.674,.21,'Ceiling')
    if i%3==1:
        roundel(x,-17,height+.849,.771,1.698,'Chrome',1,28)
        for z in (.245,.855,1.432):
            roundel(x,-17,height+z,.791,.057,'Dark')
# Bus stop post, street name blade, route plate and timetable, outside the walking lane.
group='Waiting'
for x in (-6.76,6.196):
    roundel(x,-13.78,1.827,.057,3.828,'Chrome')
    roundel(x,-13.78,.184,.144,.537,'Ink',.632)
    box(x,-13.78,3.487,1.884,.134,.554,'Porcelain')
    box(x,-13.696,3.487,1.819,.044,.489,'Jade')
    box(x,-13.78,2.013,.824,.116,1.669,'Dark')
    box(x,-13.712,2.011,.758,.031,1.607,'Ceiling')
    for j,m in enumerate(('Rose','Jade','Dark')):
        z=2.622-.5*j
        box(x,-13.684,z,.708,.035,.234,m)
        for k in range(3):
            box(x,-13.683,z-.183-.057*k,.624,.019,.012,'Dark')
# Far limits of the sight lines, beyond the playable kerbs, are actual
# intersecting blocks and a cross street. The original control path is unchanged.
group='FarBlocks'
for side in (-1,1):
    for j in range(7):
        x=side*(20+j*4.86)
        h=8.366+(j*3+side)%5*2.645
        box(x,1.058,h*.5,4.891,5.96,h,['Lime','Paint','Tile'][j%3])
        box(x,-2.074,1.451,4.093,.313,2.988,'Shutter')
        box(x,-2.293,3.246,4.773,.605,.551,'Jade' if j%2 else 'Rose')
        for k in range(4):
            z=4.671+k*2.677
            if z+.936>h:break
            for dx in (-1.117,1.117):
                box(x+dx,-2.015,z,1.823,.273,1.591,'Ink' if (j+k+int(dx>0))%4 else 'WarmPane')
                box(x+dx,-2.167,z,.072,.062,1.648,'Dark')
    for j in range(9):
        h=12+((5*j+side)%7)*2.81
        y=-30+j*5.894
        x=side*(39.211+3*sin(j))
        box(x,y,h*.5,8,6,h,['Tile','Lime','Paint'][j%3])
        for k in range(7):
            if 4+k*3>h: break
            for dy in (-1.312,1.312):
                box(x-side*4.058,y+dy,2.83+3*k,.208,1.966,1.59,
                    'WarmPane' if (k+j*4+int(dy>0))%6==0 else 'Ink')
    for j in range(3):
        x=side*(14.35+9.5*j)
        roundel(x,-13.57,2.33,.088,5.034,'Dark',.716)
        bar((x,-13.57,4.691),(x,-12.41,5.218),.055,'Chrome')
        box(x,-12.173,5.179,.351,.695,.128,'Lamp')
    for h in (4.61,4.826):
        for j in range(26):
            def line(t):
                return (side*(14.35+t*19),-13.57,h-.571*abs(sin(t*2*pi)))
            bar(line(j/26),line((j+1)/26),.014,'Ink',8)
for (group,m),bm in parts.items():
    bm.normal_update()
    if m not in ('Glass','Contact') and group not in ('Arch','Cloth','Trees','Cycle','Laundry'):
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
