"""Blender 4.5 background build. Coordinates in metres, Y into the shop."""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
from pathlib import Path
from math import sin, cos, pi

dest = Path(sys.argv[sys.argv.index('--') + 1])
dest.mkdir(parents=True, exist_ok=True)
distance = '--distance' in sys.argv[sys.argv.index('--') + 2:]
tea_wall = '--tea-wall' in sys.argv[sys.argv.index('--') + 2:]
studio = '--studio-street' in sys.argv[sys.argv.index('--') + 2:]
if tea_wall and studio:
    raise ValueError('Choose one building export')
if distance and tea_wall:
    raise ValueError('The tea room only replaces the near shell')
# Keep every opening, railing, pipe and shop sign. At a distance a 7 mm
# bevel or a many-sided cross section projects to less than one pixel.
def radial(n, radius):
    if not distance:
        return n
    sides = math.ceil(pi / math.acos(max(0, 1 - .005 / max(.005, radius))))
    return min(n, max(6, sides + sides%2))
bpy.ops.wm.read_factory_settings(use_empty=True)
parts = {}
palette = dict(Lime='d7caa9', Jade='236455', Dark='183633', Brass='bf9047',
               Rose='9d3726', Porcelain='fff3cc', Chrome='9eaba6', Glass='87bcb3',
               Wood='965234', Stone='918c7e', Tile='90b5a1', Lamp='fff3cf',
               Ink='262824', Tea='6b2b17', Canvas='e5be79', Ceiling='dfd6bc',
               Frond='ffffff', Terracotta='ffffff', Print='ffffff', Crust='ffffff', Confection='ffffff', Muslin='ffffff', Bark='74604f', WarmPane='ffc67e', Shutter='83898b', Leaf='437441', Shoot='98b154', Road='484948', Spar='ddddcc', Glaze='fff7e1', Paint='d4c5a1', Contact='34291e', Terrazzo='f5f1de',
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
    shape((x,y,z),(2*r,2*r,h),m,0,radial(n,r*max(top,1)),top)

def shade(x,y,r,z=.003):
    bm=parts.setdefault(('Floor','Contact'),bmesh.new())
    uv=bm.loops.layers.uv.verify()
    face=bm.faces.new([bm.verts.new((x+i*r,y+j*r,z)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    for loop,coord in zip(face.loops,[(0,0),(1,0),(1,1),(0,1)]):
        loop[uv].uv=coord

def bar(a,b,r,m,n=12):
    n = radial(n,r)
    v = Vector(b)-Vector(a)
    bm = parts.setdefault((group,m), bmesh.new())
    matrix = Matrix.Translation(Vector(a)+v/2) @ v.to_track_quat('Z','Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm,segments=n,radius1=r,radius2=r,depth=v.length,cap_ends=True,matrix=matrix)

def turned(x,y,z,profile,m,n=48):
    # Closed, counterclockwise radius/height section. Retain the hollow centre.
    n = radial(n,max(p[0] for p in profile))
    bm=parts.setdefault((group,m),bmesh.new())
    rows=[[bm.verts.new((x+r*cos(k*2*pi/n),y+r*sin(k*2*pi/n),z+h))
           for k in range(n)] for r,h in profile]
    for lower,upper in zip(rows,rows[1:]+rows[:1]):
        for k in range(n):
            f=bm.faces.new((lower[k-1],lower[k],upper[k],upper[k-1]))
            f.smooth=True

def mould(x,y,z,profiles,m,face=0,n=6,open_start=False,pitch=0):
    """Loft rounded rectangles. Each section is a depth, width, height and corner radius.
    face=1 extrudes towards the customer, -1 towards staff. Shape the lip in section."""
    bm=parts.setdefault((group,m),bmesh.new())
    if distance:
        n = min(n, (radial(4*n,max(p[3] for p in profiles))+3)//4)
    rows=[]
    for depth,w,h,r in profiles:
        assert .0001<=r<=min(w,h)*.5+1e-6
        row=[]
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(n+1):
                a=(i+j/n)*pi/2
                u=sx*(w/2-r)+r*cos(a)
                v=sy*(h/2-r)+r*sin(a)
                if face:
                    p=(x+u*face,y-face*depth,z+v)
                else:
                    p=(x+u,y+v*cos(pitch)-depth*sin(pitch),z+depth*cos(pitch)+v*sin(pitch))
                row.append(bm.verts.new(p))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for k in range(len(a)):
            bm.faces.new((a[k-1],a[k],b[k],b[k-1])).smooth=True
    if not open_start:bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])

def rolled(x,y,z,w,d,h,r,m,face=0,edge=.003,pitch=0):
    e=min(h*.38,r*.79,edge)
    mould(x,y,z,[(t,w-2*s,d-2*s,r-s) for t,s in [
          (-h*.5,e),(-h*.5+.293*e,.293*e),(-h*.5+e,0),
          (h*.5-e,0),(h*.5-.293*e,.293*e),(h*.5,e)]],m,face,pitch=pitch)

def pipe(path,m,n=16):
    """A continuous swept tube through (centre,radius) stations, without elbow seams."""
    bm=parts.setdefault((group,m),bmesh.new())
    n = radial(n,max(radius for _,radius in path))
    points=[Vector(p) for p,r in path]
    axis=Vector((0,1,0))
    rings=[]
    for i,(p,(_,r)) in enumerate(zip(points,path)):
        direction=(points[min(len(path)-1,i+1)]-points[max(0,i-1)]).normalized()
        if abs(direction.dot(axis))>.99:axis=Vector((1,0,0))
        b=direction.cross(axis).normalized()
        axis=b.cross(direction)
        rings.append([bm.verts.new(p+r*(axis*cos(t*2*pi/n)+b*sin(t*2*pi/n))) for t in range(n)])
    for a,b in zip(rings,rings[1:]):
        for k in range(n):
            bm.faces.new((a[k-1],a[k],b[k],b[k-1])).smooth=True
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])

def wrap(x,y,z,r,h,index,angle=0,n=32):
    # Cylindrical paper wrap with the seam at the back, four original prints.
    bm=parts.setdefault((group,'Print'),bmesh.new())
    uv=bm.loops.layers.uv.verify()
    rows=[]
    for k in range(n+1):
        t=angle+2*pi*(k/n-.5)
        rows.append([bm.verts.new((x+r*sin(t),y-r*cos(t),z+h*s)) for s in (-.5,.5)])
        if k==0:continue
        face=bm.faces.new((rows[k-1][0],rows[k][0],rows[k][1],rows[k-1][1]))
        face.smooth=True
        for loop,(u,v) in zip(face.loops,[(k-1,0),(k,0),(k,1),(k-1,1)]):
            loop[uv].uv=(u/n,(index%4+.023+v*.954)/4)

def bowl(x,y,z):
    turned(x,y,z,[(.042,0),(.047,0),(.048,.011),(.069,.018),(.09,.036),
                 (.108,.071),(.119,.103),(.119,.109),(.116,.111),(.112,.109),
                 (.104,.079),(.087,.046),(.066,.026),(.039,.021),(.039,.009)],'Porcelain')
    roundel(x,y,z+.016,.04,.011,'Porcelain')
    turned(x,y,z,[(.117,.096),(.118,.096),(.12,.103),(.118,.103)],'Jade')

def iced(x,y,angle):
    global group
    table=group
    # Ribbed pressed-glass tumbler, real recess at the lip, tea below the meniscus.
    shade(x,y,.123,.797)
    roundel(x,y,.802,.079,.009,'Wood',n=48)
    group=table+'Tumbler'
    turned(x,y,.807,[(.0001,.002),(.033,.002),(.038,0),(.043,0),(.048,.005),
            (.049,.016),(.057,.177),(.058,.195),(.057,.198),(.055,.199),
            (.053,.198),(.052,.19),(.043,.025),(.039,.021),(.0001,.018)],'Glass',64)
    for k in range(14):
        a=k*pi/7
        pipe([((x+r*cos(a),y+r*sin(a),h),w) for h,r,w in (
             (.82,.048,.001),(.829,.049,.0027),(.896,.052,.0023),(.909,.052,.0006))],'Glass',8)
    group=table+'Infusion'
    turned(x,y,.807,[(.0001,.019),(.038,.021),(.0428,.025),(.0502,.153),
             (.0503,.161),(.049,.16),(.046,.159),(.0001,.159)],'Glass',64)
    group=table+'Cubes'
    for j in range(5):
        a=angle+j*1.257
        u,v=x+.029*cos(a),y+.029*sin(a)
        rolled(u,v,.965+.006*sin(3*a),.025,.024,.026,.006,'Glass',edge=.005,pitch=a)
    group=table
    pipe([((x-.012,y,.843),.0036),((x+.007,y,1.031),.0036),
          ((x+.008,y,1.041),.0036),((x+.011,y-.004,1.046),.0036),
          ((x+.027,y-.054,1.087),.0036)],'Rose')
    bar((x+.027,y-.054,1.087),(x+.0272,y-.0545,1.0874),.00284,'Ink',16)
    for j in range(5):
        bar((x+.004+j*.00045,y,1.002+j*.0044),(x+.0042+j*.00045,y,1.004+j*.0044),.00384,'Porcelain')
    # Half of the wheel hangs outside the glass. Turn the cut face towards the seat.
    u,v=x-.055*sin(angle),y+.055*cos(angle)
    def slice_point(depth,r=0,a=0):
        t=r*cos(a)
        return (u+depth*cos(angle)-t*sin(angle),v+depth*sin(angle)+t*cos(angle),1.012+r*sin(a))
    for w,r,m in ((.004,.037,'Shoot'),(.0046,.033,'Porcelain')):
        bar(slice_point(-w),slice_point(w),r,m,40)
    # Slightly raised pulp on both faces, UVs shared with the baked fruit map.
    for side in (-1,1):
        def flesh(r,a):
            depth=.0056+.00031*sin(a*7+r*500)+.00016*sin(19*a)
            return slice_point(side*depth,r*.0308,a)
        food_disc(flesh,side,.25)

def food_disc(point,side,center):
    bm=parts.setdefault((group,'Confection'),bmesh.new())
    uv=bm.loops.layers.uv.verify()
    n=72
    prev=None
    for r in (0,.195,.54,.81,.93,.982,1):
        ring=[bm.verts.new(point(r,k*2*pi/n)) for k in range(n if r else 1)]
        if prev:
            for k in range(n):
                ids=[(prev[(k-1)%len(prev)],radius,k-1),(ring[k-1],r,k-1),(ring[k],r,k)]
                if radius:ids.append((prev[k],radius,k))
                if side<0:ids.reverse()
                f=bm.faces.new([t[0] for t in ids])
                f.smooth=True
                for loop,(_,length,index) in zip(f.loops,ids):
                    a=index*2*pi/n
                    loop[uv].uv=(center+.231*length*cos(a),.5+.462*length*sin(a))
        prev=ring
        radius=r

def dessert(x,y):
    shade(x,y,.188,.797)
    turned(x,y,.797,[(.053,0),(.069,0),(.072,.005),(.126,.019),(.153,.031),
            (.156,.034),(.155,.038),(.15,.039),(.116,.024),(.082,.015),(.052,.015)],'Porcelain',64)
    roundel(x,y,.806,.054,.012,'Porcelain',n=48)
    turned(x,y,.797,[(.135,.032),(.145,.034),(.145,.037),(.139,.035)],'Jade',64)
    shade(x,y,.107,.813)
    # A shallow fluted egg tart, with a polished custard well and crimped rim.
    bm=parts.setdefault((group,'Crust'),bmesh.new())
    uv=bm.loops.layers.uv.verify()
    rows=[]
    for r,h in ((.041,0),(.048,.001),(.052,.005),(.071,.032),(.072,.039),
                (.069,.042),(.063,.041),(.06,.034),(.046,.008)):
        row=[]
        for j in range(84):
            a=j*pi/42
            radius=r+.0026*sin(a*21)+.0009*cos(3*a)
            row.append(bm.verts.new((x+radius*cos(a),y+radius*sin(a),.813+h+.001*cos(a*15))))
        if rows:
            for k in range(84):
                f=bm.faces.new((rows[-1][k-1],rows[-1][k],row[k],row[k-1]))
                f.smooth=True
                for loop in f.loops:
                    px,py,pz=loop.vert.co
                    loop[uv].uv=((px-x)*5+.5,(py-y)*5+.5)
        rows.append(row)
    roundel(x,y,.843,.063,.012,'Canvas',n=56)
    def filling(r,a):
        t=.063*r
        return (x+t*cos(a),y+t*sin(a),.853-.002*r*r+.0003*cos(6*a)*r+.0004*sin(7*a+8*r)*r)
    food_disc(filling,1,.75)
    for k in range(13):
        a=2.4*k
        r=.081+.031*abs(sin(k*3.36))
        roundel(x+r*cos(a),y+.8*r*sin(a),.817+.28*(r-.08),.0014+.0008*sin(k),.002,'Canvas',.74,8)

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
if tea_wall:
    # Existing lintel and balcony brackets fix the positions of the three
    # French windows. Their centre lines still match the upper tenancy.
    box(0,-1.9,4.365,12.687,.26,.642,'Paint')
    box(0,-1.9,6.55,12.687,.26,.56,'Paint')
    for s in [-1,1]:
        box(s*4.57,-1.9,5.47,3.542,.26,1.6,'Paint')
        box(s,-1.9,5.47,.4,.26,1.6,'Paint')
    for x in [-2,0,2]:
        box(x,-1.978,4.69,1.85,.43,.108,'Lime')
else:
    box(0,-1.9,5.43,12.687,.26,2.8,'Paint')
    for i in [-2,0,2]:
        box(i,-2.06,5.79,1.6,.16,1.53,'Dark')
        for j in [-1,1]:
            box(i+j*.38,-2.16,5.79,.7,.08,1.4,'Jade')
            for k in range(13):
                box(i+j*.38,-2.22,5.21+k*.095,.63,.08,.047,'Dark')
        box(i,-2.18,4.99,1.84,.4,.105,'Lime')

def wall_run(side,width,depth,height,thickness,span,tall,finish):
    if not tea_wall or side>0:
        box(side*width,depth,height,thickness,span,tall,finish)
        return
    # Leave the mirror and cooler in place. Carry only the wall above
    # the new 1.38 m wide customer entrance, away from the staff door.
    for lo,hi in ((depth-span*.5,4.95),(6.33,depth+span*.5)):
        box(-width,(lo+hi)*.5,height,thickness,hi-lo,tall,finish)
    if height+tall/2>2.61:
        box(-width,5.64,(2.61+height+tall/2)/2,thickness,1.38,height+tall/2-2.61,finish)

for s in [-1,1]:
    wall_run(s,3.9,4,1.95,.2,8,3.9,'Paint')
    # Raised panels with dark reveals, so a damaged tile reads at grazing angles.
    # The tile joints live in a filtered normal map. The mint cap and
    # replacements stand proud of the bed by 3 mm.
    wall_run(s,3.79,4,.782,.04,7.95,1.25,'Glaze')
    # Through passages on both sides of the dining room. Keep the upper
    # storey, but carry the lintel on two lime-washed jambs.
    box(s*5.14,-1.8,3.53,2.33,.45,.94,'Lime')
    for dx,w in ((4.046,.14),(6.079,.452)):
        box(s*dx,-1.8,1.54,w,.45,3.08,'Lime')
        box(s*dx,-1.81,.342,w+.022,.481,.694,'Jade')
    box(s*3.95,-.94,1.95,.2,2,3.9,'Paint')
    box(s*4.97,-2.05,3.135,1.85,.18,.25,'Dark')
    box(s*5.14,.32,3.90,2.31,4.48,.18,'Ceiling')

    wall_run(s,3.78,4,1.44,.065,7.95,.09,'Jade')
    wall_run(s,3.78,4,.08,.06,7.95,.16,'Dark')
    for i in range(31):
        for j in range(5):
            if tea_wall and s<0 and 4.81<.15+i*.25<6.46:continue
            repaired = (s,i,j) in [(1,11,3),(1,12,3),(-1,7,2)]
            if j==4 or repaired:
                box(s*3.769,.15+i*.25,.285+j*.25,.004,.245,.245,'Tile')
    box(s*3.6,-1.86,1.85,.48,.51,3.7,'Lime')
    for z,w,h,m in [(.45,.59,.9,'Jade'),(.09,.69,.18,'Dark'),(.95,.65,.105,'Porcelain'),(2.72,.64,.15,'Canvas')]:
        box(s*3.6,-1.86,z,w,w,h,m)
    # One continuous rib avoids the visible elbows of short straight pipes.
    bm=parts.setdefault(('Arch','Lime'),bmesh.new())
    arc=[]
    for i in range(57):
        t=i*pi/112
        x=s*3.4*sin(t)
        z=2.8+.85*cos(t)
        arc.append(((x,-2.088,z),.052))
        row=[bm.verts.new((x,y,h)) for y,h in [
            (-2.075,z),(-2.075,3.94),(-1.645,3.94),(-1.645,z)]]
        if i:
            for j in range(4):
                face=(last[j-1],last[j],row[j],row[j-1])
                f=bm.faces.new(face if s<0 else face[::-1])
                f.smooth=j==0
        last=row
    group='Arch'
    pipe(arc,'Jade',24)
    pipe([((x,y-.023,z+.06),.012) for (x,y,z),radius in arc],'Brass',12)
    group='Windows'
    box(s*2.35,0,.39,2.9,.16,.78,'Jade')
    for i in range(4):
        x=s*(1.27+i*.72)
        box(x,0,1.77,.7,.012,1.95,'Glass')
        # Separate glazing bead and thin compressed seal on both faces.
        for side in (-1,1):
            for u in (-.319,.319):
                box(x+u,side*.016,1.78,.014,.022,1.91,'Ink')
                box(x+u,side*.04,1.78,.026,.035,1.91,'Jade')
            for h in (.861,2.252,2.331,2.714):
                box(x,side*.019,h,.649,.026,.011,'Ink')
                box(x,side*.04,h,.647,.031,.019,'Jade')
        mould(x,-.084,.39,[(0,.609,.568,.017),(.012,.611,.573,.019),
            (.024,.599,.557,.023),(.036,.559,.517,.018),
            (.04,.516,.477,.017),(.038,.496,.456,.014),
            (.029,.459,.417,.014)],'Jade',1)
        rolled(x,-.114,.39,.459,.414,.009,.018,'Dark',1)
        rolled(x,-.12,.39,.449,.405,.016,.015,'Jade',1)
    for i in range(5):
        box(s*(.91+i*.72),0,1.78,.063,.14,2.02,'Jade')
    for z in [.78,2.29,2.75]:
        box(s*2.35,0,z,2.95,.16,.067,'Jade')
    box(s*.89,0,1.38,.11,.22,2.76,'Dark')
    box(s*2.39,-.04,.81,2.92,.35,.055,'Wood')
    group='Shell'
box(0,0,3.32,7.8,.21,1.13,'Paint')
group='Compressor'
rolled(2.57,-.33,3.32,1.04,.61,.43,.048,'Ceiling',1,edge=.013)
rolled(2.57,-.555,3.32,1.019,.583,.024,.044,'Ceiling',1,edge=.011)
bar((2.4,-.567,3.32),(2.4,-.59,3.32),.247,'Ink',64)
for k in range(7):
    a=k*2*pi/7
    p=[(2.4+r*cos(a+t),-.596,3.32+r*sin(a+t)) for r,t in [
        (.046,0),(.099,-.07),(.192,-.25),(.226,-.215),(.236,.084),
        (.212,.212),(.156,.257),(.063,.437)]]
    bm=parts.setdefault((group,'Dark'),bmesh.new())
    bm.faces.new([bm.verts.new(v) for v in p])
for k in range(8):
    a=k*pi/4
    bar((2.4,-.605,3.32),(2.4+.254*cos(a),-.605,3.32+.254*sin(a)),.005,'Chrome')
for k in range(10):
    r=.049+k*.022
    pipe([((2.4+r*cos(a*pi/32),-.611,3.32+r*sin(a*pi/32)),.004 if k<9 else .008)
          for a in range(65)],'Ceiling',8)
bar((2.4,-.6,3.32),(2.4,-.621,3.32),.049,'Ceiling',36)
rolled(2.899,-.571,3.476,.204,.086,.014,.011,'Jade',1)
for i in range(6):
    rolled(2.894,-.571,3.129+.044*i,.213,.022,.009,.009,'Ink',1)
    rolled(2.894,-.577,3.138+.044*i,.211,.013,.018,.006,'Ceiling',1)
for x in (2.101,2.762,3.022):
    for h in (3.07,3.565):
        bar((x,-.562,h),(x,-.576,h),.009,'Chrome')
for x in (2.17,2.94):
    box(x,-.35,2.98,.066,.55,.065,'Dark')
    bar((x,-.55,2.97),(x,-.14,2.72),.02,'Dark')
for i in range(24):
    def cable(t):
        return (2.19-5.48*t,-.42,3.73-.38*sin(t*pi))
    bar(cable(i/24),cable((i+1)/24),.012,'Ink')
box(0,-.13,2.912,7.6,.054,.30,'Shutter')
box(0,-.135,2.771,7.6,.064,.036,'Chrome')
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
    if studio:
        # The old diagonal sign light cut through the new balcony.
        # Enamel shades now bolt to the soffit at 4.703 m.
        x=s*2.553
        roundel(x,-2.616,4.691,.079,.032,'Dark')
        roundel(x,-2.616,4.639,.025,.078,'Dark')
        roundel(x,-2.616,4.56,.149,.123,'Jade',.37)
        roundel(x,-2.616,4.496,.122,.015,'Lamp')
    else:
        bar((s*2.63,-1.94,3.84),(s*2.63,-2.62,4.88),.018,'Dark')
        roundel(s*2.63,-2.62,4.82,.2,.14,'Jade',.32)
        roundel(s*2.63,-2.62,4.744,.155,.02,'Lamp')
for i in range(4):
    group='Table%02d'%i
    x,y=(-1.85 if i%2==0 else 1.85), (1.94 if i<2 else 4.42)
    shade(x,y,1.12)
    shade(x,y,.56)
    turned(x,y,0,[(.42,.721),(.537,.721),(.556,.728),(.562,.737),(.562,.773),
           (.558,.783),(.55,.789),(.52,.79),(.416,.77)],'Wood',80)
    roundel(x,y,.786,.539,.02,'Spar',n=80)
    turned(x,y,0,[(.536,.779),(.55,.78),(.548,.788),(.543,.794),(.536,.796)],'Spar',80)
    roundel(x,y,.39,.067,.7,'Chrome')
    for z,r,h in ((.105,.11,.046),(.668,.091,.039),(.704,.221,.036)):
        roundel(x,y,z,r,h,'Dark',n=36)
    turned(x,y,0,[(.549,.762),(.563,.762),(.563,.774),(.549,.774)],'Brass',64)
    turned(x,y,0,[(.065,.005),(.318,.005),(.322,.014),(.318,.027),
           (.304,.037),(.242,.058),(.167,.076),(.121,.098),(.104,.118),(.073,.121)],'Dark',64)
    turned(x,y,0,[(.297,.022),(.321,.018),(.32,.026),(.303,.035)],'Chrome',64)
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
        wrap(u,v,.89,.043,.074,2 if j else 1,i*.62-j*.85)
    holder=((.133,.29),(.296,.182),(-.148,.286),(-.296,.245))[i]
    hx,hy=x+holder[0],y+holder[1]
    turned(hx,hy,.798,[(.032,0),(.047,0),(.061,.15),(.053,.15),(.04,.016)],'Jade',24)
    roundel(hx,hy,.807,.043,.014,'Dark')
    shade(hx,hy,.118,.797)
    for h2,r in ((.824,.051),(.931,.061)):
        turned(hx,hy,h2,[(r-.004,-.004),(r,-.004),(r+.0006,-.003),(r+.0006,.003),
                         (r,.004),(r-.004,.004)],'Brass',36)
    for j in range(7):
        a=j*2*pi/7+i
        bar((hx+.019*cos(a),hy+.019*sin(a),.816),
            (hx+.069*cos(a),hy+.069*sin(a),1.11+.012*sin(j)),.005,'Wood')
    if i==0:
        dessert(x-.065,y-.106)
        iced(x+.194,y+.056,.27)
        rolled(x-.282,y-.112,.799,.105,.219,.003,.004,'Ceiling')
        for k in range(4):
            bar((x-.29+.005*k,y-.022,.808),(x-.29+.005*k,y-.056,.807),.0016,'Chrome')
        rolled(x-.282,y-.066,.807,.019,.022,.004,.005,'Chrome')
        rolled(x-.282,y-.137,.807,.012,.131,.008,.005,'Chrome')
    if i==2:
        bowl(x-.12,y-.21,.797)
        for k in range(2):
            box(x+.1+k*.02,y-.19,.802,.009,.254,.01,'Wood',.22)
    if i==1:
        iced(x+.02,y-.26,1.94)
    if i==2:
        iced(x+.04,y+.063,-.78)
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
# Cabinet carcass stays open below the sinks.
box(0,9.85,.315,7.42,.68,.63,'Dark')
box(0,9.521,.723,7.415,.052,.19,'Dark')
for a,b in ((-3.75,1.33),(2.57,3.75)):
    box((a+b)/2,9.84,.86,b-a,.75,.08,'Chrome')
for a,b in ((9.465,9.568),(10.092,10.215)):
    box(1.95,(a+b)/2,.86,1.24,b-a,.08,'Chrome')
for i in range(12):
    x=(i-5.5)*.615
    box(x,9.49,.46,.596,.042,.7,'Jade')
    pipe([((x+a,b,.72),.009) for a,b in [(-.091,9.48),(-.091,9.444),(-.087,9.436),
          (-.079,9.432),(.079,9.432),(.087,9.436),(.091,9.444),(.091,9.48)]],'Chrome')
for z in (1.64,2.12):
    box(.35,9.96,z,5.8,.42,.04,'Chrome')
    for x in (-2.34,-.55,1.22,3.04):
        bar((x,10.11,z-.25),(x,9.79,z),.014,'Dark')
    for i in range(19):
        x=-2.24+.29*i
        if i in ((2,5,10,11,15) if z<2 else (0,1,7,13,14)): continue
        h=.165+.048*(i%4)
        # Rolled seam, crimped neck and printed paper sleeve.
        base=z+.02
        turned(x,9.87,base,[(.01,0),(.079,0),(.084,.003),(.085,.014),
               (.085,h-.018),(.08,h-.009),(.079,h),(.073,h),(.071,.013)],'Tea' if i%3 else 'Porcelain',32)
        shade(x,9.87,.149,base+.001)
        wrap(x,9.87,base+h*.469,.086,h*.733,(i//3+int(z>2))%4,.393*sin(i*5+z),32)
        roundel(x,9.87,base+.006,.086,.009,'Brass',n=32)
        roundel(x,9.87,base+h-.008,.087,.021,'Rose' if i%4 else 'Jade',n=32)
        roundel(x,9.87,base+h+.002,.082,.006,'Brass',n=32)
        if i%3==0:
            roundel(x,9.87,z+.036+h,.024,.028,'Dark',1.24,20)
# Draining board with real holes for the pressed bowls. Outer rectangular
# bridge pieces meet the flanges at the tangent. Clear inside the cabinet.
for x in (1.64,2.26):
    # Outside (top) to inside (bottom). Face winding points into the basin.
    mould(x,9.83,0,[(.898,.627,.533,.005),(.902,.623,.528,.009),
           (.905,.59,.479,.04),(.909,.566,.467,.044),(.908,.55,.451,.041),
           (.902,.531,.432,.046),(.889,.516,.416,.049),(.765,.488,.39,.059),
           (.734,.472,.372,.062),(.718,.43,.33,.067),(.713,.39,.29,.071),
           (.707,.112,.111,.055),(.705,.091,.091,.045)],'Chrome',open_start=True)
    roundel(x,9.83,.71,.044,.009,'Dark')
    turned(x,9.83,.712,[(.028,0),(.042,0),(.041,.004),(.031,.005)],'Chrome',28)
    for i in range(-2,3):
        box(x+i*.009,9.83,.716,.003,.053-abs(i)*.005,.003,'Chrome')
# Back splash, folded edge and stainless drip grooves.
box(0,10.135,.94,7.49,.023,.097,'Chrome')
bar((-3.74,9.477,.895),(3.74,9.477,.895),.011,'Chrome')
for k in range(10):
    rolled(2.638+k*.048,9.832,.902,.014,.366,.007,.006,'Chrome')
for x in (1.819,2.081):
    roundel(x,10.047,.921,.042,.043,'Chrome',.71)
    roundel(x,10.047,.955,.021,.031,'Chrome')
    rolled(x,10.047,.978,.12,.028,.022,.012,'Chrome')
    roundel(x,10.047,.992,.012,.006,'Rose' if x<1.9 else 'Jade')
roundel(1.95,10.048,.916,.046,.031,'Chrome',.86)
roundel(1.95,10.048,.964,.028,.071,'Chrome',.79)
pipe([((1.95,10.048,.981),.018)]+[
    ((1.95,9.915+.133*cos(i*pi/24),1.172+.14*sin(i*pi/24)),.015)
    for i in range(25)]+[((1.95,9.782,1.112),.015)],'Chrome')
roundel(1.95,9.782,1.115,.021,.038,'Chrome')
roundel(1.95,9.782,1.093,.017,.007,'Ink')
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
    # Roll the lip of the ladle and hollow its bowl out towards the pass.
    bm=parts.setdefault((group,'Chrome'),bmesh.new())
    radius=.052+.008*cos(j*2)
    section=[(.008,.038),(.41,.036),(.73,.027),(.92,.013),(1,0),(1.01,-.004),
             (.96,-.005),(.903,.009),(.72,.022),(.41,.031),(.008,.033)]
    rows=[]
    for r,d in section:
        row=[bm.verts.new((x+radius*r*cos(k*pi/16),9.975+d,z+radius*r*sin(k*pi/16))) for k in range(32)]
        if rows:
            prev=rows[-1]
            for k in range(32):
                bm.faces.new((prev[k-1],prev[k],row[k],row[k-1])).smooth=True
        rows.append(row)
    if j%2:
        for k in range(8):
            a=k*pi/4
            u,v=x+.021*cos(a),z+.021*sin(a)
            bar((u,10.006,v),(u,10.002,v),.004,'Ink')
for x in (.08,.31,.53):
    for j in range(4):
        turned(x,9.78,.901+j*.014,[(.037,0),(.052,0),(.056,.007),(.092,.021),
              (.101,.029),(.101,.034),(.098,.035),(.076,.023),(.042,.013),(.037,.01)],'Porcelain',32)
        roundel(x,9.78,.909+j*.014,.044,.007,'Porcelain',n=32)
    shade(x,9.78,.139,.901)
group='TeaBar'
rolled(-1.46,7.82,1.055,.78,.48,.07,.046,'Ink',edge=.009)
turned(-1.54,7.84,0,[(.028,1.09),(.203,1.09),(.216,1.11),(.218,1.128),(.218,1.78),
       (.215,1.805),(.205,1.82),(.196,1.817),(.191,1.155),(.028,1.155)],'Chrome',64)
for z,r,h,m in [(1.13,.225,.09,'Dark'),(1.182,.22,.009,'Chrome'),(1.81,.228,.028,'Brass')]:
    turned(-1.54,7.84,z,[(r-.009,-h*.5),(r-.002,-h*.5),(r,-h*.25),
        (r,h*.25),(r-.002,h*.5),(r-.009,h*.5)],m,64)
turned(-1.54,7.84,1.82,[(.038,0),(.229,0),(.234,.009),(.234,.019),(.231,.024),
       (.169,.042),(.094,.058),(.029,.058),(.023,.042)],'Chrome',64)
roundel(-1.54,7.84,1.906,.052,.063,'Ink',.92,n=48)
for dx in (-1,1):
    rolled(-1.54+dx*.233,7.831,1.716,.064,.153,.039,.018,'Ink')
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
    pipe([(point(a,b),r*.108) for a,b in handle],'Ink')
    for a,b in ((.807,1.773),(.965,.626)):
        bar(point(a-.078,b),point(a+.071,b),.016,'Chrome',24)
        for sign in (-1,1):
            bar(point(a,b),(x+a*r,y+sign*r*.157,1.021+b*r),.004,'Brass')
    spout=[(-.704,.635,.344),(-.936,.722,.341),(-1.062,.797,.305),
           (-1.203,.919,.257),(-1.278,1.022,.228),(-1.46,1.507,.159),
           (-1.561,1.756,.145),(-1.618,1.846,.139),(-1.706,1.929,.145),
           (-1.79,1.986,.167),(-1.82,2.003,.154)]
    pipe([(point(a,b),c*r) for a,b,c in spout],'Chrome',24)
    bar(point(-1.82,2.003),point(-1.838,2.013),r*.124,'Ink',24)
    shade(x,y,r*1.34,1.022)
teapot(-.913,7.737,.113)
teapot(-.49,7.843,.087)
# The pass is also the working drinks station. Both spindles share a cast
# plinth and upright. One mixing cup is clipped on, the other sits on the tray.
group='Malt'
cx=1.562
for xx in (cx-.233,cx+.233):
    for yy in (7.666,7.974):
        roundel(xx,yy,1.034,.029,.028,'Ink')
        shade(xx,yy,.089,1.021)
mould(cx,7.82,0,[(1.043,.576,.426,.073),(1.048,.59,.439,.074),
      (1.064,.593,.44,.075),(1.091,.577,.421,.066),(1.102,.541,.395,.051)],'Jade')
rolled(cx,7.82,1.069,.592,.437,.009,.076,'Chrome')
rolled(cx,7.759,1.102,.518,.241,.01,.043,'Ink')
for i in range(13):
    rolled(cx+(i-6)*.038,7.754,1.11,.021,.216,.008,.008,'Chrome')
rolled(cx,7.94,1.335,.373,.117,.518,.04,'Jade',edge=.016)
rolled(cx,7.879,1.356,.277,.47,.014,.03,'Chrome',1)
rolled(cx,7.922,1.55,.432,.169,.034,.027,'Ink',edge=.009)
rolled(cx,8.002,1.344,.313,.252,.014,.025,'Dark',-1)
for k in range(7):
    rolled(cx,8.013,1.287+.019*k,.253,.009,.012,.004,'Jade',-1)
for dx in (-.132,.132):
    for z in (1.244,1.445):
        bar((cx+dx,8.009,z),(cx+dx,8.015,z),.005,'Chrome')
for dx in (-.124,.124):
    x=cx+dx
    # Streamlined die-cast motor casing, horizontal chrome belt, three breather slots.
    mould(x,7.799,0,[(1.552,.148,.346,.066),(1.555,.18,.383,.073),
        (1.567,.199,.406,.089),(1.588,.214,.423,.101),(1.636,.218,.43,.103),
        (1.676,.207,.415,.099),(1.701,.182,.385,.087),(1.716,.15,.344,.07),
        (1.724,.092,.263,.044),(1.727,.01,.169,.004)],'Porcelain',n=9)
    rolled(x,7.799,1.59,.219,.429,.016,.105,'Chrome')
    rolled(x,7.586,1.638,.124,.064,.028,.026,'Chrome',1)
    rolled(x,7.572,1.638,.113,.055,.008,.022,'Ink',1)
    for j in (-1,0,1):
        rolled(x,7.566,1.638+j*.012,.087,.005,.009,.002,'Porcelain',1)
    roundel(x,7.735,1.548,.064,.024,'Ink')
    roundel(x,7.735,1.531,.048,.021,'Chrome',.86)
    roundel(x,7.735,1.393,.006,.283,'Chrome')
    roundel(x,7.735,1.257,.023,.006,'Chrome')
    roundel(x,7.735,1.24,.015,.007,'Chrome')
    rolled(x,7.878,1.459,.083,.123,.047,.012,'Dark',1)
    rolled(x,7.859,1.423,.084,.062,.011,.005,'Chrome')
    # Lift switches and insulated push buttons.
    rolled(x,7.879,1.496,.056,.042,.039,.007,'Chrome',1)
    bar((x,7.858,1.497),(x,7.841,1.497),.014,'Rose',24)
    if dx<0:
        u,v,base=x,7.735,1.166
        rolled(x,7.828,1.158,.116,.201,.016,.007,'Chrome')
        rolled(x,7.879,1.147,.081,.081,.025,.009,'Ink')
    # The empty spindle stays clear of its detached beaker.
    else:
        u,v=1.991,7.816
        base=1.021
        shade(u,v,.116,1.021)
    turned(u,v,base,[(.037,0),(.055,0),(.059,.006),(.06,.012),
            (.084,.228),(.087,.243),(.092,.247),(.091,.252),(.087,.253),
            (.082,.247),(.078,.225),(.055,.018),(.05,.009),(.037,.009)],'Chrome')
    roundel(u,v,base+.005,.04,.009,'Chrome')
    for h in (.031,.158,.195):
        r=.058+h*.114
        turned(u,v,base+h,[(r,0),(r+.002,0),(r+.002,.003),(r,.003)],'Chrome')
rolled(cx,7.876,1.309,.116,.068,.018,.009,'Jade',1)
rolled(cx,7.865,1.309,.097,.052,.006,.006,'Brass',1)
# Strain relief, loop and switched outlet on the jamb.
pipe([((x,y,z),.006) for x,y,z in [(1.72,7.97,1.21),(1.786,7.97,1.13),
      (1.89,7.98,1.06),(2.045,7.96,1.044),(2.104,7.895,1.065),
      (2.121,7.814,1.174),(2.164,7.71,1.272),(2.218,7.672,1.321),
      (2.267,7.668,1.36),(2.27,7.666,1.41)]],'Ink',10)
rolled(2.271,7.736,1.481,.153,.202,.037,.017,'Porcelain',1)
rolled(2.271,7.712,1.526,.074,.057,.018,.008,'Cotton',1)
rolled(2.271,7.691,1.438,.081,.069,.062,.027,'Ink',1)
bar((2.271,7.667,1.411),(2.271,7.667,1.381),.012,'Ink')

# Hong Kong style tea strainer on a cantilever stand over a collection jug.
group='Strainer'
x=.022
y=7.803
rolled(x,7.83,1.039,.392,.411,.036,.029,'Chrome',edge=.008)
rolled(x,y,1.057,.31,.284,.011,.021,'Dark')
for k in range(9):
    rolled(x+(k-4)*.031,y,1.064,.017,.249,.007,.006,'Chrome')
shade(x,y,.249,1.021)
roundel(x,7.99,1.087,.036,.065,'Brass',.66)
roundel(x,7.99,1.4,.011,.641,'Chrome')
roundel(x,7.99,1.666,.022,.062,'Brass')
bar((x,7.989,1.661),(x,7.921,1.661),.011,'Chrome')
for h,r in ((1.659,.122),(1.683,.117),(1.641,.118)):
    turned(x,y,h,[(r-.004,-.004),(r,-.004),(r+.002,0),(r,.004),(r-.004,.004)],'Brass')
bar((x+.105,y,1.666),(x+.31,y,1.666),.006,'Chrome')
bar((x+.177,y,1.666),(x+.327,y,1.666),.013,'Wood')
# Tea-stained cotton with a rolled cuff, ripples converge near the pointed end.
bm=parts.setdefault((group,'Muslin'),bmesh.new())
uv=bm.loops.layers.uv.verify()
prev=[]
for r,h,d in ((.008,1.334,.001),(.03,1.348,.006),(.057,1.397,.009),
              (.087,1.48,.01),(.102,1.547,.007),(.111,1.624,.003),
              (.112,1.677,.001),(.117,1.684,.001),(.122,1.682,.001),
              (.123,1.669,.001),(.12,1.664,.001)):
    row=[]
    for k in range(80):
        a=k*pi/40
        rr=r+d*(.53*sin(5*a+h*11)+.38*cos(12*a-h*5)+.27*sin(7*a))
        row.append(bm.verts.new((x+rr*cos(a)+.054*(1.683-h),y+rr*sin(a),h+d*sin(4*a))))
    if prev:
        for k in range(80):
            f=bm.faces.new((prev[k-1],prev[k],row[k],row[k-1]))
            f.smooth=True
            for loop,t in zip(f.loops,(k-1,k,k,k-1)):
                loop[uv].uv=(t/80,(loop.vert.co.z-1.317)*2.52)
    prev=row
turned(x,y,1.068,[(.041,0),(.088,0),(.094,.008),(.096,.019),(.102,.166),
                  (.104,.206),(.11,.212),(.108,.217),(.101,.216),(.096,.196),
                  (.09,.023),(.083,.011),(.041,.011)],'Chrome')
roundel(x,y,1.076,.045,.012,'Chrome')
pipe([((x+.088+.082*sin(i*pi/24),y,1.181+.071*cos(i*pi/24)),.011)
      for i in range(25)],'Ink')
# Two pump bottles and a stack of condensed milk cans on a raised rim tray.
group='Condiments'
rolled(.804,7.815,1.029,.735,.393,.017,.042,'Jade')
rolled(.804,7.815,1.04,.717,.379,.007,.035,'Chrome')
for i,x in enumerate((.566,.786)):
    y=7.831-.072*i
    h=1.426-.064*i
    shade(x,y,.125,1.045)
    turned(x,y,0,[(.045,1.044),(.078,1.044),(.087,1.05),(.09,1.069),(.09,h-.055),
                   (.083,h-.031),(.065,h-.014),(.036,h),(.03,h+.034),(.027,h+.04),
                   (.025,h-.01),(.052,1.064)],'Tea' if i else 'Rose')
    wrap(x,y,1.197,.0905,.182,1+2*i,.43-.64*i)
    roundel(x,y,h+.038,.039,.033,'Ink')
    roundel(x,y,h+.06,.027,.019,'Porcelain')
    roundel(x,y,h+.096,.01,.07,'Chrome')
    roundel(x,y,h+.128,.026,.023,'Porcelain')
    pipe([((x+t*(1 if i else -1),y-t*.5,h+z),r) for t,z,r in
          [(0,.128,.015),(.048,.128,.012),(.091,.119,.01),(.104,.114,.009),(.107,.098,.008)]],'Porcelain')
for j in range(2):
    x,y=1.015+.029*j,7.832-.015*j
    z=1.044+.135*j
    roundel(x,y,z+.067,.089,.132,'Porcelain')
    wrap(x,y,z+.067,.09,.113,2,-.41+j*.54)
    for edge in (.006,.129):roundel(x,y,z+edge,.091,.01,'Chrome')
    shade(x,y,.133,z+.001)
group='TeaBar'
# Order rail, lamp housings and clipped tickets.
box(.08,7.62,2.196,4.24,.067,.065,'Dark')
for i,x in enumerate((-.32,-.18,-.04,.1,.83,.97,1.11)):
    # Two-part docket. The carbon duplicate hangs just below the torn front leaf.
    height=.178+.012*(i%3)
    box(x+.003,7.611,2.18-height/2,.116,.002,height+.012,'Canvas' if i%2 else 'Cotton')
    box(x,7.607,2.18-height/2,.12,.0018,height,'Ceiling' if i%3 else 'Canvas')
    rolled(x,7.592,2.175,.037,.042,.033,.006,'Chrome',1)
    bar((x-.023,7.579,2.174),(x+.023,7.579,2.174),.006,'Dark',16)
    for k in range(5):
        box(x,7.6056,2.126-k*.023,.108,.0006,.0009,'Cotton')
    box(x+.024,7.6056,2.08,.0012,.0006,.093,'Cotton')
    box(x,7.6056,2.127,.106,.0006,.002,'Rose')
    if i in (1,4,6):
        bar((x-.04,7.604,2.017),(x-.029,7.604,2.008),.0019,'Rose',6)
        bar((x-.029,7.604,2.008),(x+.001,7.604,2.028),.0019,'Rose',6)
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
rolled(.46,6.38,1.055,4.88,.91,.083,.079,'Spar',edge=.013)
rolled(.46,6.38,1.05,4.889,.92,.019,.08,'Brass')
for x in (-1.37,.43,2.24):
    box(x,5.939,.739,.77,.049,.295,'Brass')
    box(x,5.907,.739,.73,.026,.262,'Jade')
# Cold case with recessed shelves, stock gaps, seal strips and condenser grille.
group='Cooler'
rolled(-2.9,7.29,1.11,1.24,.67,2.22,.038,'Porcelain',edge=.014)
box(-2.9,6.94,1.12,1.15,.04,1.79,'Dark')
for z in (.151,2.111):
    rolled(-2.9,6.73,z,1.24,.49,.258,.029,'Porcelain',edge=.013)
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
            base=z+.012
            turned(x,6.64,base,[(.009,0),(.032,0),(.04,.006),(.042,.013),
                (.042,h-.019),(.04,h-.008),(.031,h+.003),(.022,h+.012),
                (.019,h+.024),(.019,h+.047),(.015,h+.047),(.011,.015)],m,24)
            shade(x,6.64,.079,base+.001)
            wrap(x,6.64,base+.076,.0429,.091,i+int(j>0),.22*sin(k*2.3+i),24)
            roundel(x,6.64,base+h+.048,.022,.019,'Brass' if i%2 else 'Rose')
            roundel(x,6.64,base+h+.031,.021,.006,'Chrome')
    box(-2.9+j*.277,6.506,1.125,.54,.012,1.732,'Glass')
    for offset in (.022,.536):
        box(-2.9+j*offset,6.491,1.125,.037,.047,1.73,'Ink')
    for z in (.864,1.384):
        box(-2.9+j*.068,6.456,z,.033,.104,.034,'Chrome')
    x=-2.9+j*.068
    pipe([((x,y,h),r) for y,h,r in [(6.443,.864,.016),(6.416,.864,.017),
          (6.399,.87,.017),(6.392,.887,.017),(6.392,1.361,.017),(6.399,1.378,.017),
          (6.416,1.384,.017),(6.443,1.384,.016)]],'Chrome')
    for h in (.363,1.867):
        rolled(-2.9+j*.546,6.453,h,.055,.099,.026,.011,'Chrome',1)
        roundel(-2.9+j*.566,6.442,h,.012,.109,'Ink')
    for h in (.29,1.963):
        box(-2.9+j*.279,6.482,h,.522,.045,.021,'Ink')
# Recessed cooler service door, condenser vents, warranty plate and fasteners.
group='Maintenance'
for z in (.11,.561,1.982,2.186):
    box(-2.273,7.054,z,.016,1.051,.014,'Chrome')
for y in (6.54,7.56):
    box(-2.275,y,1.147,.013,.019,2.09,'Chrome')
    for z in (.19,.51,1.855,2.13):
        bar((-2.266,y,z),(-2.259,y,z),.008,'Ink')
for z in (.327,2.071):
    for k in range(9 if z<1 else 3):
        h=z+(.04 if z<1 else .042)*(k-(4 if z<1 else 1))
        for y in (6.832,7.269):
            box(-2.277,y,h,.016,.366,.023,'Dark')
            box(-2.263,y,h+.009,.023,.371,.012,'Ceiling')
box(-2.271,7.228,1.568,.016,.384,.262,'Chrome')
box(-2.261,7.228,1.569,.008,.369,.244,'Porcelain')
box(-2.255,7.228,1.646,.006,.335,.062,'Jade')
for k in range(4):
    box(-2.256,7.212,1.597-.027*k,.005,.281+.018*sin(k),.006,'Ink')
for h in (.631,1.921):
    for y in (6.646,7.452):
        bar((-2.285,y,h),(-2.269,y,h),.011,'Chrome')
# Sliding supply cupboards open onto the staff side. Lipped tracks, overlapping
# panels and flush pulls stay inside the old countertop footprint.
group='Underbar'
for z in (.135,.94):
    rolled(.46,6.77,z,4.67,.039,.047,.009,'Chrome')
for k in range(8):
    x=-1.57+.58*k
    y=6.759+.018*(k%2)
    rolled(x,y,.539,.574,.748,.023,.016,'Jade',-1)
    rolled(x,y+.012,.539,.519,.694,.009,.018,'Dark',-1)
    rolled(x,y+.019,.539,.51,.687,.012,.018,'Cotton',-1)
    u=x+(.183 if k%2 else -.183)
    rolled(u,y+.024,.742,.07,.148,.016,.029,'Chrome',-1)
    rolled(u,y+.032,.742,.051,.128,.012,.023,'Ink',-1)
    bar((u,y+.042,.689),(u,y+.042,.795),.007,'Chrome')
# A silvered wall mirror, with old ivory framing and a brass glazing bead.
# Both side posts stand within the wall skirting width.
group='LookingGlass'
# Recess the face 3 mm. The timber lip ends at -3.7175.
box(-3.725,3.018,2.504,.009,3.531,1.327,'Glass')
for z in (1.819,3.189):
    box(-3.754,3.018,z,.073,3.679,.113,'Wood')
    box(-3.712,3.018,z,.032,3.623,.067,'Jade')
    bar((-3.691,1.246,z),(-3.691,4.79,z),.011,'Brass')
for y in (1.224,4.812):
    box(-3.754,y,2.507,.075,.105,1.438,'Wood')
    box(-3.712,y,2.507,.031,.066,1.431,'Jade')
    bar((-3.691,y,1.819),(-3.691,y,3.189),.011,'Brass')
    for z in (1.821,3.19):
        bar((-3.709,y,z),(-3.683,y,z),.022,'Brass')
for u in (-1,1):
    for h in (-1,1):
        y=3.018+u*1.692
        z=2.504+h*.583
        for k in range(2):
            bar((-3.711,y-.025*k*u,z-.025*k*h),(-3.711,y-(.38-.072*k)*u,z-.025*k*h),.004,'Brass')
            bar((-3.711,y-.025*k*u,z-.025*k*h),(-3.711,y-.025*k*u,z-(.33-.061*k)*h),.004,'Brass')
        bar((-3.715,y-.071*u,z-.071*h),(-3.707,y-.071*u,z-.071*h),.017,'Brass')
for y in (1.41,4.626):
    box(-3.754,y,3.388,.051,.089,.183,'Jade')
    bar((-3.744,y,3.431),(-3.48,y,3.592),.016,'Dark')
    bar((-3.48,y,3.592),(-3.48,y,3.532),.016,'Dark')
rolled(-3.48,3.018,3.51,.173,3.392,.079,.063,'Jade',edge=.01)
bar((-3.482,1.371,3.47),(-3.482,4.665,3.47),.034,'Lamp',24)
# Glazed hot cabinet, two trays of scored buns.
group='Bakery'
rolled(-1.29,6.245,1.173,1.15,.538,.15,.05,'Jade',edge=.012)
rolled(-1.29,6.245,1.114,1.153,.541,.011,.049,'Brass')
rolled(-1.29,6.245,1.242,1.16,.546,.018,.049,'Chrome')
rolled(-1.29,6.245,1.849,1.18,.56,.095,.061,'Jade',edge=.021)
rolled(-1.29,6.245,1.819,1.183,.562,.009,.062,'Brass')
box(-1.29,6.222,1.796,1.042,.372,.024,'Lamp')
for x in (-1.842,-.738):
    for y in (5.995,6.495):
        box(x,y,1.532,.038,.041,.598,'Brass')
    box(x,6.245,1.532,.01,.485,.578,'Glass')
group='Display'
box(-1.29,5.994,1.532,1.07,.008,.565,'Glass')
group='Bakery'
for i,z in enumerate((1.265,1.538)):
    mould(-1.29,6.245,z,[(-.013,1.062,.428,.03),(-.01,1.069,.446,.032),
          (.014,1.077,.462,.032),(.019,1.079,.464,.032),(.022,1.073,.46,.032),
          (.005,1.059,.435,.029),(.002,1.039,.417,.026)],'Chrome')
    rolled(-1.29,6.019,z+.014,1.065,.034,.018,.006,'Chrome',1)
    for k in range(5-i):
        for row in range(2):
            if (i,k,row) in [(0,1,0),(0,4,1),(1,0,0)]: continue
            phase=2.1*k+row+3*i
            x,y=-1.7+k*.204+.014*sin(k*5+row),6.137+row*.211+.011*sin(phase*4.7)
            if i:
                # Pleats taper from the shoulder to a twisted pinched seam.
                box(x,y,z+.003,.141,.141,.0014,'Porcelain',phase*.38)
                bm=parts.setdefault((group,'Ceiling'),bmesh.new())
                prev=[]
                folds=10+(k+row)%3
                for r,h,d in ((.052,.004,0),(.063,.007,0),(.071,.018,.002),
                              (.075,.037,.003),(.071,.059,.005),(.062,.073,.009),
                              (.048,.083,.01),(.037,.089,.009),(.023,.093,.006),
                              (.014,.095,.004),(.01,.091,.001),(.006,.088,0)):
                    ring=[]
                    for j in range(folds*6):
                        a=j*pi/(3*folds)
                        crease=(.5+.5*cos(a*folds+phase+h*63+.24*sin(3*a+phase)))**3
                        radius=(r-d*crease)*(1+.05*sin(phase)+.019*sin(a*3+phase))
                        ring.append(bm.verts.new((x+radius*cos(a)+.044*h*sin(phase),
                              y+radius*sin(a),z+h*(1+.052*cos(phase))-.66*d*crease+.001*sin(5*a+phase))))
                    if prev:
                        for j in range(len(ring)):
                            bm.faces.new((prev[j-1],prev[j],ring[j],ring[j-1])).smooth=True
                    else:bm.faces.new(ring[::-1])
                    prev=ring
                bm.faces.new(prev)
                roundel(x+.004*sin(phase),y,z+.09*(1+.052*cos(phase)),.009,.004,'Canvas')
                shade(x,y,.103,z+.004)
                continue
            # Each bun has a browned, fissured crown over one continuous loaf.
            rx=.082+.006*cos(phase*4)
            ry=.078+.005*sin(phase)
            twist=.61*sin(phase+1.3)
            def crown(u,v):
                return u*cos(twist)-v*sin(twist),u*sin(twist)+v*cos(twist)
            bm=parts.setdefault((group,'Crust'),bmesh.new())
            uv=bm.loops.layers.uv.verify()
            rows=[]
            def bunrow(radius,h,score):
                rowverts=[]
                for t in range(48):
                    a=t*pi/24+phase
                    r=radius*(1+.024*sin(a*3+phase)+.011*cos(a*7))
                    u,v=r*cos(a),r*sin(a)
                    p,q=crown(u,v)
                    cell=abs(cos(5.92*(p+q)+.26*sin(7*q))*cos(5.92*(p-q)+.31*cos(6*p)))
                    depth=score*(.009*cell**.41+.0019*sin(13*u+7*v)+.002*sin(6*u-6*v))
                    rowverts.append(bm.verts.new((x+u*rx,y+v*ry,z+h*(1+.067*cos(phase*5))+depth)))
                if rows:
                    for t in range(48):
                        face=bm.faces.new((rows[-1][t-1],rows[-1][t],rowverts[t],rowverts[t-1]))
                        face.smooth=True
                        for loop in face.loops:
                            px,py,pz=loop.vert.co
                            p,q=crown((px-x)/rx,(py-y)/ry)
                            loop[uv].uv=(p*.445+.5,q*.445+.5)
                rows.append(rowverts)
            for radius,h,s in ((.62,.003,0),(.765,.004,0),(.852,.012,0),(.945,.035,0),
                      (.926,.044,.273),(.991,.046,.52),(1,.05,.66)):
                bunrow(radius,h,s)
            for j in range(1,19):
                phi=j*pi/38
                bunrow(cos(phi),.05+.056*sin(phi),1)
            for verts in (rows[0][::-1],rows[-1]):
                f=bm.faces.new(verts)
                for loop in f.loops:
                    px,py,pz=loop.vert.co
                    p,q=crown((px-x)/rx,(py-y)/ry)
                    loop[uv].uv=(p*.445+.5,q*.445+.5)
            shade(x,y,.123,z+.003)
    # Price channel at tray height with a clip at either end.
    rolled(-1.302,5.999,z+.033,.281,.063,.011,.004,'Jade',1)
    for x in (-1.453,-1.152):
        rolled(x,6.004,z+.027,.014,.056,.019,.004,'Brass',1)
# Used trays, nested dishes, napkin dispenser.
for x,n in ((2.18,4),(2.48,2)):
    for k in range(n):
        bowl(x,6.33,1.097+.031*k)
rolled(1.58,6.22,1.194,.291,.185,.194,.029,'Chrome',edge=.014)
rolled(1.58,6.22,1.115,.294,.189,.013,.032,'Ink')
rolled(1.58,6.22,1.267,.293,.186,.009,.032,'Dark')
rolled(1.58,6.22,1.286,.296,.191,.024,.035,'Chrome',edge=.009)
box(1.58,6.22,1.298,.202,.031,.012,'Ink')
box(1.58,6.22,1.335,.161,.008,.072,'Ceiling',.08)
# Enamel till on a steel cash drawer, controls face the staff aisle (+Y).
group='Register'
for x in (.192,.578):
    for y in (6.057,6.397):
        roundel(x,y,1.106,.023,.018,'Ink',.92)
        shade(x,y,.052,1.098)
rolled(.385,6.232,1.168,.482,.451,.109,.031,'Dark',edge=.007)
rolled(.385,6.232,1.219,.488,.453,.014,.032,'Chrome')
rolled(.385,6.232,1.229,.467,.436,.012,.029,'Ink')
for s in (-1,1):
    # Split front with a rebated mail slot on the operator side.
    y=6.232-s*.224
    rolled(.385,y,1.168,.428,.087,.012,.012,'Ink',s)
    rolled(.385,y-s*.005,1.168,.419,.08,.012,.011,'Cotton',s)
    for x in (.2,.57):
        bar((x,y-s*.01,1.169),(x,y-s*.014,1.169),.004,'Chrome',16)
    if s<0:
        rolled(.395,y+.012,1.179,.238,.012,.008,.005,'Ink',s)
        bar((.239,y+.01,1.17),(.239,y+.018,1.17),.015,'Chrome',24)
        box(.239,y+.019,1.17,.003,.002,.017,'Ink')
    else:
        rolled(.306,y-.011,1.171,.124,.034,.003,.005,'Brass',s)
        for k in range(6):
            box(.446+.014*k,y-.011,1.173,.007,.003,.024,'Dark')
# The stepped shroud wraps the sloping keyboard deck.
mould(.385,6.23,0,[(1.234,.445,.398,.034),(1.242,.456,.41,.036),
       (1.257,.461,.414,.037),(1.288,.453,.401,.036),(1.302,.433,.388,.034)],'Cotton')
rolled(.385,6.212,1.303,.431,.368,.025,.033,'Dark',pitch=-.18)
rolled(.385,6.212,1.312,.423,.361,.026,.032,'Cotton',pitch=-.18)
rolled(.449,6.269,1.317,.257,.236,.021,.016,'Ink',pitch=-.18)
for j in range(5):
    for i in range(6):
        if (j,i)==(4,1):continue
        wide=(j,i)==(4,0)
        x=.349+i*.04+(.02 if wide else 0)
        y=6.183+j*.044
        z=1.334-.182*(y-6.269)
        colour='Rose' if i==5 else 'Jade' if i==4 or j==0 else 'Porcelain'
        w=.076 if wide else .036
        mould(x,y,z,[(-.013,w,.039,.006),(.005,w,.039,.006),
              (.013,w-.006,.032,.004),(.014,w-.009,.029,.003)],colour,n=3,pitch=-.18)

# Hinged printer lid and curling duplicate receipt.
rolled(.244,6.263,1.335,.132,.254,.064,.021,'Dark',pitch=-.18)
rolled(.244,6.262,1.348,.129,.251,.055,.021,'Ceiling',edge=.009,pitch=-.18)
rolled(.244,6.26,1.378,.099,.017,.009,.006,'Ink',pitch=-.18)
for i in range(13):
    a,b=i/13,(i+1)/13
    def slip(t):
        return (6.258-.051*t*t,1.379+.109*t-.018*t*t)
    ya,za=slip(a)
    yb,zb=slip(b)
    bm=parts.setdefault((group,'Porcelain'),bmesh.new())
    v1,v2=[bm.verts.new((x,yb,zb)) for x in (.205,.283)]
    if i==0:v3,v4=[bm.verts.new((x,ya,za)) for x in (.205,.283)]
    bm.faces.new((v3,v1,v2,v4)).smooth=True
    v3,v4=v1,v2
    if i in (2,3,4,6,8,9,11):
        bar((.216,yb+.0008,zb),(.261+.01*sin(i),yb+.0008,zb),.0008,'Ink',6)
# Tilted operator display, inside a contrasting rubber surround.
rolled(.449,6.106,1.381,.27,.115,.102,.021,'Jade',edge=.012)
rolled(.449,6.163,1.394,.239,.065,.012,.011,'Ink',-1)
for k in range(16):
    rolled(.353+k*.013,6.105,1.433,.005,.048,.004,.002,'Dark')
# Customer VFD on a swivelling collar.
for z,r,h,m in ((1.357,.032,.036,'Dark'),(1.379,.027,.013,'Brass'),
                (1.419,.019,.082,'Chrome'),(1.45,.026,.03,'Ink')):
    roundel(.276,6.092,z,r,h,m,n=32)
mould(.276,6.111,1.485,[(0,.178,.086,.023),(.009,.219,.102,.026),
      (.022,.241,.112,.024),(.04,.244,.115,.022),(.044,.24,.112,.021)],'Jade',1)
rolled(.276,6.066,1.485,.241,.113,.006,.021,'Chrome',1)
rolled(.276,6.061,1.485,.235,.107,.009,.02,'Ink',1)
rolled(.276,6.056,1.485,.211,.083,.004,.012,'Dark',1)
rolled(.276,6.053,1.485,.206,.079,.003,.009,'Ink',1)
for x in (.166,.386):
    bar((x,6.056,1.484),(x,6.054,1.484),.003,'Brass')
# Serial plate, power switch and recessed vents.
rolled(.473,6.025,1.277,.163,.049,.009,.008,'Ink',1)
for k in range(11):
    rolled(.473+(k-5)*.013,6.019,1.277,.006,.038,.01,.0027,'Cotton',1)
for k in range(3):
    bar((.261+k*.02,6.028,1.283),(.261+k*.02,6.02,1.283),.004,'Lamp' if k==0 else 'Jade')
# Carbon ticket pad and pen on the staff side.
rolled(.926,6.221,1.103,.253,.314,.012,.004,'Tea')
rolled(.926,6.221,1.111,.249,.311,.005,.004,'Ceiling')
rolled(.926,6.221,1.115,.251,.309,.003,.005,'Porcelain')
for k in range(9):
    box(.926,6.139+k*.025,1.1167,.219,.0009,.0003,'Cotton')
for q in (.852,.892,1.007):
    box(q,6.239,1.1167,.0009,.2,.0003,'Cotton')
box(.926,6.075,1.117,.25,.022,.002,'Rose')
bar((.763,6.15,1.106),(.737,6.302,1.106),.008,'Ink')
bar((.737,6.302,1.106),(.734,6.32,1.106),.006,'Brass')
bar((.766,6.152,1.114),(.757,6.206,1.114),.002,'Chrome')
# Footed saucers and a cup awaiting service.
for x,y in ((-.272,6.169),(-.503,6.392)):
    shade(x,y,.135,1.098)
    shade(x,y,.062,1.113)
    turned(x,y,1.097,[(.041,0),(.057,0),(.092,.013),(.093,.019),(.084,.019),(.034,.009)],'Porcelain')
    roundel(x,y,1.104,.046,.01,'Porcelain')
    turned(x,y,1.109,[(.029,0),(.034,0),(.037,.012),(.049,.041),(.052,.076),
               (.051,.083),(.046,.084),(.046,.072),(.038,.034),(.026,.012)],'Porcelain')
    turned(x,y,1.109,[(.051,.068),(.052,.068),(.053,.074),(.051,.074)],'Jade')
    roundel(x,y,1.17,.046,.004,'Tea')
    pipe([((x+.041+.033*sin(j*pi/24),y,1.151+.023*cos(j*pi/24)),
           .0056+.003*abs(cos(j*pi/24))**8) for j in range(25)],'Porcelain')
for x in (.223,.412,.554):
    for y in (6.094,6.212,6.382):
        shade(x,y,.154,1.098)
for x in (.926,1.521,1.625,2.18,2.48):
    shade(x,6.22 if x<2 else 6.33,.166,1.098)
for x in (-1.728,-1.509,-1.273,-1.02,-.84):
    for y in (6.061,6.423):
        shade(x,y,.184,1.098)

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
# Ceiling roses, cloth flex, enamel bell and rolled metal return.
group='Lighting'
for x in [-1.85,1.85]:
    for y in [1.94,4.42]:
        roundel(x,y,3.856,.088,.048,'Jade',1.15)
        roundel(x,y,3.813,.043,.046,'Brass')
        bar((x,y,3.81),(x,y,2.86),.009,'Ink')
        roundel(x,y,2.851,.033,.062,'Brass')
        turned(x,y,2.6,[(.038,.247),(.048,.246),(.055,.235),(.059,.194),
              (.072,.176),(.106,.161),(.162,.14),(.211,.115),(.241,.092),
              (.268,.064),(.281,.039),(.284,.018),(.278,.014),(.268,.038),
              (.257,.052),(.21,.096),(.055,.163),(.037,.173)],'Jade',64)
        turned(x,y,2.6,[(.276,.006),(.285,.006),(.288,.011),(.288,.017),
                (.285,.021),(.277,.02)],'Brass',64)
        turned(x,y,2.6,[(.049,.15),(.214,.092),(.256,.048),(.276,.008),
                (.269,.008),(.203,.086),(.048,.136)],'Porcelain',48)
        turned(x,y,2.6,[(.003,-.043),(.029,-.037),(.046,-.019),(.055,.013),
                (.054,.037),(.033,.075),(.026,.11),(.004,.112)],'Lamp')
group='Fan'
roundel(0,3.25,3.53,.021,.689,'Dark')
turned(0,3.25,3.741,[(.018,0),(.049,.011),(.053,.049),(.072,.081),
       (.113,.102),(.122,.14),(.02,.145)],'Jade')
turned(0,3.25,3.011,[(.001,0),(.089,.009),(.131,.023),(.146,.045),(.154,.073),
       (.155,.17),(.14,.198),(.09,.217),(.057,.234),(.035,.262),(.012,.262)],'Jade')
for z in (3.084,3.174):
    turned(0,3.25,z,[(.143,0),(.158,0),(.158,.008),(.143,.008)],'Brass')
roundel(0,3.25,3.014,.061,.027,'Brass',.86,36)
for i in range(3):
    bm=parts.setdefault(('Fan','Wood'),bmesh.new())
    angle=i*2*pi/3
    for j,(r,w,c) in enumerate([(.127,.027,0),(.201,.035,0),(.252,.059,.006),
              (.42,.071,.012),(.728,.086,.042),(.864,.086,.061),
              (.902,.078,.065),(.923,.051,.068),(.932,.008,.07)]):
        row=[]
        for sign,dh in ((-1,-1),(1,-1),(1,1),(-1,1)):
            t=w*sign+c
            row.append(bm.verts.new((r*cos(angle)-t*sin(angle),3.25+r*sin(angle)+t*cos(angle),
                                     3.135+sign*w*.121+.007*dh)))
        if j:
            for k in range(4):
                bm.faces.new((last[k-1],last[k],row[k],row[k-1]))
        else:bm.faces.new(row[::-1])
        last=row
    bm.faces.new(last)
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
for j in range(12):
    box(0,-.844+j*.06,.003,1.5,.052,.006,'Wood' if j%4 else 'Canvas')
# Door stickers, brass pull plates, a printed takeaway flyer and a curb number.
for x in (-.893,.893):
    rolled(x,-.121,1.21,.087,.324,.026,.021,'Brass',1)
    pipe([((x,y,h),.014) for y,h in [(-.13,1.109),(-.172,1.109),(-.185,1.116),
        (-.19,1.126),(-.19,1.294),(-.185,1.304),(-.172,1.311),(-.13,1.311)]],'Chrome',20)
    for z in (1.109,1.311):
        bar((x,-.143,z),(x,-.113,z),.023,'Chrome')
    for z in (1.069,1.351):
        bar((x,-.136,z),(x,-.133,z),.005,'Ink')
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
    turned(x,y,z,[(.028*r,0),(.701*r,0),(.733*r,.065*r),(.758*r,.242*r),
        (.951*r,1.352*r),(.978*r,1.398*r),(1.024*r,1.467*r),(1.042*r,1.647*r),
        (1.028*r,1.692*r),(.998*r,1.712*r),(.947*r,1.712*r),
        (.908*r,1.673*r),(.893*r,1.389*r),(.688*r,.117*r),(.028*r,.1*r)],'Terracotta')
    roundel(x,y,z+1.522*r,.92*r,.061*r,'Bark',1,48)
    turned(x,y,z,[(.949*r,1.33*r),(.967*r,1.34*r),(.982*r,1.378*r),(.954*r,1.377*r)],'Terracotta')
    for i in range(count):
        a=i*2.39996+3*x
        age=(i+.5)/count
        length=r*(.54+1.54*age+.213*sin(i*4.23))
        height=r*(2.86-2.74*age+.343*sin(i*4.74))
        origin=Vector((x+.29*r*cos(a),y+.29*r*sin(a),z+1.51*r))
        bm=parts.setdefault((group,'Frond'),bmesh.new())
        uv=bm.loops.layers.uv.verify()
        for j in range(18):
            t=j/17
            theta=a+.32*sin(3*i)*t
            mid=origin+Vector((cos(theta)*length*t**1.42,sin(theta)*length*t**1.42,
                               height*t+r*(.46+1.23*age)*sin(t*pi*.915)))
            width=r*(.004+.324*sin(t*pi)**.86*(1+.16*sin(t*16+i)))
            tilt=.59*sin(2*i+4*t)
            tangent=Vector((-sin(theta),cos(theta),tilt))*width
            row=[]
            for sign in (-1,-.55,0,.55,1):
                fold=abs(sign)*(.54-.239*t)+.106*sign*sin(22*t+i)
                row.append(bm.verts.new(mid+sign*tangent+Vector((0,0,width*fold))))
            if j:
                for k in range(4):
                    f=bm.faces.new((last[k],row[k],row[k+1],last[k+1]))
                    f.smooth=True
                    for loop,(u,v) in zip(f.loops,[(k,j-1),(k,j),(k+1,j),(k+1,j-1)]):
                        loop[uv].uv=(u*.247+.006,v*.0579+.008)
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
if studio:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
group='Frontage'
for side in (-1,1):
    for b in range(3):
        if side>0 and (b==2 or (studio and b==0)):continue
        # The cloth shop faces a small square set nine metres back from
        # the street. Its whole balcony and plants move with the shop.
        offset=9 if side>0 and b==1 else 0
        cx=side*(8.572+4.51*b)
        top=9.68+2.89*((b+int(side>0))%3)
        paint=['Tile','Lime','Paint'][(b+side)%3]
        trim=['Rose','Jade','Dark'][(b-side)%3]
        if studio and side<0:top=3.986
        if studio and side>0 and b==1:
            from jiangwan_returns import cloth_workroom
            cloth_workroom(cx,box,bar)
        else:
            box(cx,offset+.27,top*.5,4.542,4.5,top,paint)
        box(cx,offset-2.126,1.621,3.971,.259,3.248,'Dark')
        box(cx,offset-2.287,3.452,4.38,.352,.755,trim)
        for z in (3.145,3.765):
            box(cx,offset-2.477,z,4.21,.03,.025,'Canvas')
        if studio and side<0:
            from jiangwan_avenue import neighbour,storefront
            storefront(b,cx,box,bar,roundel)
            neighbour(b,cx,box,bar)
            continue
        for dx in (-1.842,-1.23,-.613,0,.613,1.23,1.842):
            box(cx+dx,offset-2.345,1.533,.067,.114,3.07,'Chrome')
        for h in (.17,.84,2.352,3.031):
            box(cx,offset-2.345,h,3.792,.114,.089,'Chrome')
        for k in range(6):
            box(cx+(k-2.5)*.612,offset-2.279,1.59,.567,.032,1.412,'Cotton' if (k+b)%4 else 'Canvas')
        for level in range(2+b%2):
            z=5.42+level*2.85
            box(cx,offset-2.077,z-1.244,4.496,.47,.135,'Ceiling')
            for dx in (-.977,.977):
                box(cx+dx,offset-2.087,z,1.62,.162,1.732,'Dark')
                for j in [-1,1]:
                    box(cx+dx+j*.382,offset-2.182,z,.688,.062,1.612,
                        'WarmPane' if (j+side+b+level+int(dx>0))%5==1 else 'Ink')
                for h in (-.5,.503):
                    box(cx+dx,offset-2.247,z+h,1.614,.086,.059,trim)
            box(cx,offset-2.504,z-.914,3.95,1.06,.145,'Lime')
            bar((cx-1.895,offset-2.999,z+.102),(cx+1.895,offset-2.999,z+.102),.036,'Chrome')
            for j in range(21):
                bar((cx+(j-10)*.189,offset-2.999,z-.918),(cx+(j-10)*.189,offset-2.999,z+.102),.016,'Dark')
            if level==0:planter(cx+side,offset-2.698,z-.84,.245,18)
    # JiangwanTea carries the street elevation in the ferry layout.
    if studio:continue
    box(side*3.874,-2.106,6.796,.108,.143,5.93,'Ceiling')
    for z in (5.195,6.243,7.857,8.909):
        box(side*3.874,-2.106,z,.15,.165,.074,'Dark')
if not studio:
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
# Courtyard pots at the two ends of the wash yard. Neighbours leave
# the centre open for the return trolley from the café service window.
for j,(x,y,z,r) in enumerate(((-5.84,14.97,.39,.333),(-5.37,15.35,.39,.18),
                              (5.89,14.42,.39,.247),(2.98,15.685,.607,.206),
                              (1.641,15.72,.607,.165),(4.81,15.318,3.727,.245),
                              (-3.29,15.39,3.727,.174),(-4.47,15.4,3.727,.214),
                              (-3.28,10.931,.39,.271),(11.34,5.87,-.004,.33),
                              (11.96,6.093,-.004,.249),(15.046,5.97,-.004,.197),
                              (25.198,18.515,-.004,.348),(25.052,19.2,-.004,.214))):
    planter(x,y,z,r,14+j%5)
    shade(x,y,1.48*r,z+.003)
# Drip line beneath the balcony and a bamboo pole drying between houses.
bar((-5.81,13.9,4.115),(3.74,15.05,4.269),.023,'Dark',8)
for j in range(6):
    t=.086+j*.116
    x=-5.81+9.55*t
    y=13.9+1.15*t
    h=4.115+.154*t
    m=['Cotton','Canvas','Linen','Ceiling'][j%4]
    bm=parts.setdefault(('Laundry',m),bmesh.new())
    for row in range(9):
        u=row/8
        strip=[]
        for col in range(14):
            k=col/13
            strip.append(bm.verts.new((x+.726*k+.098*u*u,
                    y+.087*k+.061*cos(22*k)+.13*u*u,
                    h+.03-(.72+.29*sin(j+1))*u+.023*cos(6*k)*u)))
            if row and col:
                bm.faces.new((last[col-1],last[col],strip[col],strip[col-1])).smooth=True
        last=strip
    for dx in (.07,.68):box(x+dx,y+.12*dx,h,.038,.098,.116,'Dark')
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
    if studio and x!=-8.171:
        # Two units would cut through the new upstairs grilles. Only
        # the right tenancy has a flat service roof for a replacement.
        if x!=4.881:continue
        x,y,z=5.372,-1.968,9.318
    else:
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
    if studio and x==-13.082:continue
    for j in range(16):
        m=('Jade' if x<0 else 'Rose') if j%2==0 else 'Canvas'
        panel=bmesh.ops.create_cube(parts.setdefault((group,m),bmesh.new()),size=1)['verts']
        for v in panel:
            v.co=(x+(j-7.5+v.co.x)*.258,-2.993+1.179*v.co.y,2.913+.493*v.co.y+.041*v.co.z)
        box(x+(j-7.5)*.258,-3.58,2.57,.258,.033,.216,m)
    for side in (-1,1):
        bar((x+side*2,-2.351,2.219),(x+side*2,-3.567,2.633),.026,'Chrome')
    box(x,-3,2.666,2.65,.107,.055,'Lamp')
# The replacement shop has display bays inside the glazed front.
for j in range(0 if studio else 3):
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
# The shutters are rolled up above the service lanes.
for x in (-4.97,4.97):
    box(x,-2.156,2.862,1.813,.075,.712,'Shutter')
    box(x,-2.199,2.512,1.83,.061,.075,'Dark')
    for dx in (-.91,.91):
        box(x+dx,-2.199,1.621,.071,.126,3.264,'Dark')
    box(x,-2.249,2.638,.283,.053,.074,'Chrome')
    box(x,-2.287,2.638,.156,.035,.032,'Ink')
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
def planter_rim(x,y):
    if studio and y<0:
        # The original outline and height are also the collision limit.
        # West curb has a reset segment, east a gap for drainage.
        for s in (-1,1):
            for along in (False,True):
                cut=.061 if x<0 else -.177
                gap=.061 if x>0 and s<0 and along else .005
                half=.511 if along else .608
                for a,b in ((-half,cut-gap),(cut+gap,half)):
                    h=.156 if x>0 or s>0 or b<0 else .139
                    c=(a+b)*.5
                    if along:box(x+c,y+.562*s,h*.5-.018,b-a,.093,h+.036,'Lime')
                    else:box(x+.562*s,y+c,h*.5-.018,.093,b-a,h+.036,'Lime')
        box(x,y,.032,1.047,1.047,.087,'Tea')
        return
    for s in (-1,1):
        box(x+.562*s,y,.073,.093,1.217,.166,'Lime')
        box(x,y+.562*s,.073,1.055,.093,.166,'Lime')
    box(x,y,.051,1.05,1.05,.126,'Tea')
    shade(x,y,1.42,-.007)

def banyan(x,y,height,seed):
    if studio:
        planter_rim(x,y)
        return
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
                leaf=(mid-axis,mid-wing,mid+Vector((0,0,.04)),mid+wing,mid+axis)
                vs=[bm.verts.new(v) for v in leaf]
                for face in ((0,1,2),(0,2,3),(2,1,4),(3,2,4)):
                    bm.faces.new([vs[k] for k in face]).smooth=True
    planter_rim(x,y)
group='Trees'
banyan(-6.049,-5.813,4.37,62)
banyan(6.386,-5.827,4.791,67)
# Older, broader banyan at the delivery square, with a second trunk.
existing={key:set(mesh.verts) for key,mesh in parts.items() if key[0] in ('Trees','Floor')}
banyan(13.64,1.24,5.46,113)
for key,mesh in parts.items():
    if key[0] not in ('Trees','Floor'):continue
    for v in mesh.verts:
        if v in existing.get(key,()):continue
        p=v.co
        p.x=13.64+1.62*(p.x-13.64)
        # In the studio variant only the planter needs this transform.
        # The tree itself is grown against the clerestory in jiangwan_avenue.
        p.y=1.24+1.43*(p.y-1.24)
for i in range(0 if studio else 7):
    a=i*2.4
    bar((13.64+.78*cos(a),1.24+.66*sin(a),.04),
        (13.94+.23*cos(a),1.32+.19*sin(a),2.61+.47*sin(a)),.092,'Bark',9)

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
    if i==0:
        # The grocer is visible from the landing and the till. Cut back the
        # ground floor, leaving a deep, shaded bay under the occupied floors.
        # Keep all pieces in the existing material groups, including the LOD.
        if not studio:box(x,-18.521,(height+2.98)*.5,4.139,5.19,height-2.98,m)
        box(x,-19.86,1.49,4.139,2.51,2.98,'Paint')
        box(x,-17.25,.018,4.12,3.24,.072,'Stone')
        box(x,-17.18,2.96,4.12,3.19,.076,'Ceiling')
        for side in (-1,1):
            box(side*1.923,-17.13,1.46,.291,3.16,2.96,'Tile')
            box(side*1.821,-15.656,1.44,.151,.287,2.88,'Jade')
            box(side*1.76,-15.55,1.49,.049,.123,2.98,'Brass')
            box(side*1.705,-17.16,1.357,.144,2.627,2.623,'Wood')
            for k in range(5):
                box(side*1.55,-17.41,.57+.403*k,.408,2.17,.032,'Wood')
        for z in (.15,.977,2.52,2.856):
            box(0,-15.582,z,3.537,.093,.059,'Jade')
        # Sliding timber panels are stacked on both sides of the opening.
        for side in (-1,1):
            for j in range(3):
                box(side*(1.48+.074*j),-15.69-j*.056,1.33,.554,.049,2.47,'Jade')
                for dz in range(8):
                    box(side*(1.48+.074*j),-15.661-j*.056,1.82+dz*.064,.48,.027,.038,'Dark')
        for x0 in (-1.16,0,1.16):
            box(x0,-15.647,2.685,1.113,.025,.244,'Glass')
            for j in (-1,1):
                box(x0+j*.566,-15.612,2.685,.028,.058,.285,'Jade')
        # Actual fluorescent fittings and a back shelf instead of a glowing
        # window plane. The awning and door use the old sign's mounting line.
        for y0 in (-16.18,-17.95):
            box(0,y0,2.85,1.57,.156,.094,'Chrome')
            for j in (-1,1):
                bar((-.72,y0+.042*j,2.795),(.72,y0+.042*j,2.795),.019,'Lamp',8)
        box(0,-18.46,1.45,3.45,.212,2.664,'Wood')
        for j in range(4):
            box(-1.48+j*.984,-18.271,1.427,.046,.32,2.61,'Dark')
        for k in range(6):
            z=.423+k*.398
            box(0,-18.17,z,3.24,.39,.052,'Wood')
            box(0,-17.965,z,3.24,.025,.021,'Brass')
        # Ground floor service hatch faces the pavement. Brass feet,
        # stainless return, dark wood below the worktop and a glazed case.
        box(0,-15.994,.503,2.56,.596,.959,'Wood')
        box(0,-15.956,.965,2.64,.741,.071,'Chrome')
        box(0,-15.564,.927,2.658,.042,.074,'Wood')
        for x0 in (-1.245,-.383,.371,1.245):
            box(x0,-15.677,.49,.046,.062,.872,'Jade')
        box(.854,-15.868,1.272,.945,.382,.018,'Chrome')
        box(.854,-15.868,1.545,.969,.395,.032,'Chrome')
        box(.854,-15.653,1.274,.934,.009,.504,'Glass')
        for x0 in (.381,1.327):
            for y0 in (-15.65,-16.082):
                box(x0,y0,1.27,.021,.021,.534,'Chrome')
            box(x0,-15.86,1.27,.006,.382,.522,'Glass')
        box(0,-15.401,2.877,3.794,.964,.115,trim)
        box(0,-15.225,2.799,1.881,.122,.066,'Lamp')
    elif studio and i==-1:
        # Leave 3.2 metres behind the open watchmaker's counter.
        box(x,-19.978,1.481,4.139,2.277,2.963,m)
    elif studio and i==-2:
        box(x,-20.42,1.84,4.139,1.392,3.68,m)
    else:
        box(x,-18.521,height/2,4.139,5.19,height,m)
        box(x,-15.846,1.54,3.77,.192,3.08,'Dark')
    box(x,-15.726,3.26,4.064,.356,.66,trim)
    for z in (2.992,3.529):
        box(x,-15.537,z,3.963,.018,.021,'Canvas')
    if i==0:
        pass  # Open hatch above.
    elif studio and i==-1:
        box(x,-15.401,2.877,3.794,.964,.115,trim)
        box(x,-15.225,2.799,1.881,.122,.066,'Lamp')
        box(-4.147,-15.962,1.462,.125,.129,.018,'Lamp')
    elif studio and i==-2:
        # Existing glass, lamp and awning groups keep the renderer count.
        box(x,-15.402,2.886,3.895,.904,.092,trim)
        box(x,-15.221,2.798,1.019,.182,.043,'Lamp')
        box(-7.578,-15.49,1.218,1.951,.014,.724,'Glass')
        box(-7.578,-15.789,1.586,1.958,.616,.008,'Glass')
        box(-7.594,-16.016,1.511,1.862,.051,.028,'Lamp')
        box(-8.471,-17.98,2.783,1.534,.177,.042,'Lamp')
    elif i%4==1:
        box(x,-15.677,1.476,3.626,.146,2.95,'Shutter')
        box(x,-15.59,.158,.246,.05,.103,'Dark')
    else:
        for j in range(5):
            dx=x+(j-2)*.707
            # Shaded recesses with a narrow transom instead of full-height
            # light sources, particularly behind the watch repair counter.
            box(dx,-15.698,1.607,.681,.097,2.561,'Dark' if (i+j)%5 else 'Ink')
            if j in (0,3):
                box(dx,-15.635,2.685,.63,.026,.227,'WarmPane')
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
    if studio and i in (-2,-1,0):
        # The three occupied upper floors are generated around open
        # verandas, through a separate set of openings in each house.
        continue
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
if studio:
    from jiangwan_returns import river_backs,north_lights,street_approach
    def section(x0,x1,outline,m):
        bm=parts.setdefault(('FarBlocks',m),bmesh.new())
        rings=[[bm.verts.new((x,y,z)) for y,z in outline] for x in (x0,x1)]
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[1])
        for j in range(len(outline)):
            bm.faces.new([rings[0][j-1],rings[0][j],rings[1][j],rings[1][j-1]])
    def north_plane(x,y,z,w,h,mat):
        # Only the north-facing side of these opaque backed windows is seen.
        bm=parts.setdefault(('FarBlocks',mat),bmesh.new())
        bm.faces.new([bm.verts.new((x+u*w,y,z+v*h)) for u,v in
                      ((-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5))])
for side in (-1,1):
    for j in range(7):
        if studio and side>0 and j==0:continue
        x=side*(20+j*4.86)
        h=8.366+(j*3+side)%5*2.645
        if studio and side<0 and j==0:
            # Last old bay sits between the ironmonger's party wall and
            # the next terrace. Keep its back flush with the west lane.
            x=-21.147
            box(x,.299,h*.5,2.601,4.442,h,'Lime')
            box(x+1.184,.31,h-.269,.267,4.825,.195,'Paint')
            for k in range(2):
                z=15.193+k*2.044
                box(x,-2.034,z,1.237,.229,1.197,'Ink')
                box(x,-2.187,z,.076,.142,1.23,'Dark')
                box(x+.319,-2.087,z-.647,1.896,.541,.114,'Paint')
                box(x+1.347,.161,z,.136,2.818,1.178,'Dark')
                for j in range(3):
                    box(x+1.438,-.826+.975*j,z,.063,.103,1.181,'Tile')
            box(x,-2.074,1.451,2.118,.313,2.988,'Shutter')
            box(x,-2.293,3.246,2.562,.605,.551,'Jade')
            for k in range(5):
                z=4.67+k*2.747
                u=x+.136*(-1)**k
                box(u,-2.015,z,1.486,.273,1.612,'Ink' if k!=1 else 'WarmPane')
                box(u,-2.167,z,.076,.062,1.661,'Dark')
                box(u,-2.213,z-.836,1.637,.649,.142,'Lime')
                box(u,2.549,z,1.443,.122,1.264,'Dark')
            box(x,.23,h,2.713,4.724,.236,'Paint')
            continue
        box(x,1.058,h*.5,4.891,5.96,h,['Lime','Paint','Tile'][j%3])
        if studio and side>0 and j<=5:
            river_backs(j,x,h,box,north_plane)
        box(x,-2.074,1.451,4.093,.313,2.988,'Shutter')
        box(x,-2.293,3.246,4.773,.605,.551,'Jade' if j%2 else 'Rose')
        for k in range(4):
            z=4.671+k*2.677
            if z+.936>h:break
            for dx in (-1.117,1.117):
                box(x+dx,-2.015,z,1.823,.273,1.591,'Ink' if (j+k+int(dx>0))%4 else 'WarmPane')
                box(x+dx,-2.167,z,.072,.062,1.648,'Dark')
                if studio:
                    box(x+dx,-2.226,z+.425,1.866,.083,.061,'Dark')
                    box(x+dx,-2.1,z-.874,2.016,.617,.129,'Lime')
                    if (j+k)%3==0:
                        box(x+dx,-2.431,z-.579,1.873,.131,.512,'Jade')
    for j in range(9):
        h=12+((5*j+side)%7)*2.81
        y=-30+j*5.894
        if studio and side>0 and y>4:continue
        if studio:
            if j==3:
                street_approach(side,box,roundel,section)
                continue
            # Set the lower wing completely behind the original kerb.
            if j==4:y=-4.323 if side<0 else -4.838
        x=side*(39.211+3*sin(j))
        if studio and j==4:x=side*(43.369 if side<0 else 42.637)
        box(x,y,h*.5,8,6,h,['Tile','Lime','Paint'][j%3])
        if studio and side>0 and j==5:
            north_lights(x,y,h,box,north_plane,roundel)
        for k in range(7):
            if 4+k*3>h: break
            for dy in (-1.312,1.312):
                if studio:
                    # Roof lines above the tea court. Deep eaves for
                    # apartment blocks, slim rippled sunshades for offices.
                    z=2.83+3*k
                    tall=1.91 if j%2 else 1.526
                    w=1.472 if j%2 else 2.111
                    box(x-side*4.058,y+dy,z,.208,w,tall,
                        'WarmPane' if (k+j*4+int(dy>0))%6==0 else 'Ink')
                    box(x-side*4.167,y+dy,z,.083,.102,tall+.046,'Dark')
                    box(x-side*4.236,y+dy,z+.494*tall,.749,w+.341,.134,'Lime')
                    if j%2:
                        box(x-side*4.43,y+dy,z-.846,1.06,2.178,.165,'Paint')
                        box(x-side*4.949,y+dy,z-.466,.127,2.072,.618,'Jade')
                else:
                    box(x-side*4.058,y+dy,2.83+3*k,.208,1.966,1.59,
                        'WarmPane' if (k+j*4+int(dy>0))%6==0 else 'Ink')
        if studio:
            box(x,y,h,8.22,6.28,.268,'Paint')
            box(x+1.24,y-1.026,h+.865,3.92,2.813,1.718,'Tile' if j%2 else 'Paint')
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
if studio:
    # Allow the full width of a bus at the two distant approaches.
    # The existing road and street boundaries are unchanged.
    for (g,m),bm in parts.items():
        if g!='FarBlocks':continue
        for face in bm.faces:
            if any(all(t(v.co) for v in face.verts) for t in (
                lambda p:p.z>4.18,lambda p:p.z<0,lambda p:p.y> -8.39,
                lambda p:p.y< -13.41,lambda p:p.x< -48,lambda p:p.x>48)):continue
            assert False,(g,m,face.verts[0].co)
    print('Bus approach clear to 48 m each side, 5.02 wide by 4.18 high',flush=True)
    # CharacterController tests alone cannot see a renderer without a
    # collider. Sweep both arm spans across the real return corner on
    # both street LODs. These three prisms include the eye and head.
    runs=[(-18.52,-4.75,2.85,4.25,.082,2.09),
          (-18.54,-17.69,3.13,13.96,.461,2.413),
          (-18.52,-6.98,12.82,14.26,.475,2.487)]
    tested=0
    for (g,m),bm in parts.items():
        if g not in ('FarBlocks','Frontage','Tenants','Fascia'):continue
        for f in bm.faces:
            co=[v.co for v in f.verts]
            if min(p.x for p in co)>-4.75 or max(p.y for p in co)<2.85:continue
            limits=[(min(p[j] for p in co),max(p[j] for p in co)) for j in range(3)]
            tested+=1
            for run in runs:
                assert any(hi < run[2*j] or lo > run[2*j+1] for j,(lo,hi) in enumerate(limits)),(g,m,limits)
    assert tested>0
    print('West lane clear',tested,'candidate faces, 3 corridors, distant',distance)

if studio and not distance:
    from jiangwan_walkway import bake
    from jiangwan_avenue import planting_beds
    planting_beds(parts)
    bake(parts,dest)
if not distance and not tea_wall and not studio:
    import runpy
    runpy.run_path(str(Path(__file__).with_name('ice_occlusion.py')))['bake'](parts,dest)
for (group,m),bm in parts.items():
    north=group=='StreetBackdrop' and m in ('Dark','Ink','Paint','WarmPane','Cotton','Glass',
                                             'Wood','Tea','Linen','Canvas','Jade','Brass','Lamp',
                                             'Ceiling','Chrome','Lime','Rose','Tile')
    if studio and not north and group not in ('Frontage','Tenants','Fascia','FarBlocks','Trees'):
        bm.free()
        continue
    if tea_wall and group!='Shell':
        bm.free()
        continue
    if distance and (group not in ('StreetBackdrop','Frontage','Tenants','Pavement','FarBlocks',
                     'Kitchen','Malt','Bakery','Cooler','Register','TeaBar','Underbar','Compressor',
                     'Table00','Table01','Table02','Table03','Lighting','Arcade','Strainer')
                     or m in ('Frond','Glass','Stone','Wood','Lime','Contact','Print','Muslin','Crust','Confection')
                     or len(bm.faces)<20):
        bm.free()
        continue
    bm.normal_update()
    # The 7 mm rounds on buildings beyond the playable street fall
    # below a pixel. Keep the real ledges, sills and overhangs instead.
    if (not distance and m not in ('Glass','Contact') and
            group not in ('Arch','Cloth','Trees','Cycle','Laundry') and
            not (studio and group=='FarBlocks')):
        edges=[e for e in bm.edges if e.is_manifold and not any(f.smooth for f in e.link_faces) and e.calc_face_angle()>.65]
        if studio and north:
            edges=[e for e in edges if all(-12.48<v.co.x<12.48 and v.co.z<3.7 for v in e.verts)]
        if studio and group=='Frontage':
            # Upper sashes use their own depth, and do not need the tiny
            # rounds on the lettering and stalls at walking height.
            edges=[e for e in edges if max(v.co.z for v in e.verts)<4.02 and min(v.co.x for v in e.verts)>-10.85]
        if edges:
            bmesh.ops.bevel(bm,geom=edges,offset=.007,segments=2,affect='EDGES',clamp_overlap=True)
    bm.normal_update()
    uv=bm.loops.layers.uv.verify()
    for f in bm.faces if m not in ('Contact','Print','Crust','Frond','Confection','Muslin') else []:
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
if studio:
    from jiangwan_avenue import bake_fronts,grow
    bake_fronts()
    from jiangwan_clockwork import build as bench
    bench(materials['Wood'],distance)
    from jiangwan_north import build as homes
    homes(materials['Paint'],distance)
    if not distance:grow(materials)
stem = 'TeaShell' if tea_wall else ('IceDistance' if distance else 'IceRoom')
if studio:
    stem='StudioStreetLow' if distance else 'StudioStreet'
    print(stem,'triangles',sum(len(o.data.loop_triangles) for o in bpy.context.scene.objects if o.type=='MESH'))
if not distance:
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(stem+'.blend')))
output = stem+'.fbx'
bpy.ops.export_scene.fbx(filepath=str(dest/output),object_types={'MESH'},bake_anim=False,
                         apply_scale_options='FBX_SCALE_UNITS',use_triangles=True,
                         colors_type='LINEAR' if studio else 'SRGB')
