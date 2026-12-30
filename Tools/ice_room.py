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
               Paint='d4c5a1', Contact='34291e', Terrazzo='f5f1de',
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
box(0,7.95,1.95,8,.2,3.9,'Paint')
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
    box(s*3.795,4,.782,.02,7.95,1.25,'Grout')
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
            box(s*3.79,.15+i*.25,.285+j*.25,.04,.247,.247,'Tile' if j==4 or repaired else 'Porcelain')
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
    roundel(x,y,.79,.543,.012,'Porcelain',n=48)
    roundel(x,y,.39,.067,.7,'Chrome')
    roundel(x,y,.052,.32,.095,'Dark',.58)
    for j in range(3):
        a=j*2*pi/3+.31*i
        u,v=x+.78*cos(a),y+.78*sin(a)
        shade(u,v,.45)
        m='Rose' if (i+j)%3 else 'Jade'
        roundel(u,v,.438,.186,.062,m)
        roundel(u,v,.397,.17,.033,m)
        for k in range(4):
            b=a+k*pi/2
            shade(u+.19*cos(b),v+.19*sin(b),.10)
            bar((u+.19*cos(b),v+.19*sin(b),.018),(u+.13*cos(b),v+.13*sin(b),.42),.026,m)
    for j in range(2):
        u,v=x-.1+j*.12,y+.25
        shade(u,v,.1,.797)
        roundel(u,v,.88,.042,.163,'Tea' if j else 'Rose')
        roundel(u,v,.97,.042,.037,'Tea' if j else 'Rose',.51)
        roundel(u,v,1,.022,.04,'Brass')
        roundel(u,v,.89,.043,.072,'Canvas')
    roundel(x+.22,y,.875,.047,.15,'Dark',1.3)
    for j in range(7):
        bar((x+.22,y,.83),(x+.22+.049*cos(j),y+.049*sin(j),1.11+.012*sin(j)),.005,'Wood')
    if i in (0,2):
        roundel(x-.12,y-.21,.852,.063,.11,'Porcelain',1.86)
        roundel(x-.12,y-.21,.91,.105,.003,'Tea')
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
group='Service'
box(.46,6.38,.51,4.7,.75,1.02,'Jade')
for i in range(31):
    box(-1.81+i*.152,5.99,.54,.127,.035,.91,'Wood')
box(.46,6.38,1.055,4.88,.91,.083,'Porcelain')
box(.46,5.913,1.05,4.89,.03,.034,'Brass')
box(-2.9,7.12,1.11,1.24,1.05,2.22,'Porcelain')
for j in [-1,1]:
    box(-2.9+j*.29,6.58,1.13,.54,.05,1.78,'Dark')
    for i in range(5):
        box(-2.9+j*.29,6.54,.42+i*.323,.52,.044,.03,'Chrome')
        for k in range(4):
            roundel(-3.08+j*.29+.12*k,6.52,.54+i*.323,.042,.2,['Rose','Canvas','Jade'][(i+k)%3])
    box(-2.9+j*.29,6.454,1.13,.54,.012,1.78,'Glass')
    box(-2.9+j*.065,6.423,1.13,.033,.044,.58,'Chrome')
box(.46,7.79,2.32,4.45,.1,1.52,'Wood')
box(.46,7.72,2.32,4.31,.055,1.39,'Dark')
for i in range(12):
    roundel(-1.3+.075*i,6.14,1.164,.034,.134,'Porcelain',1.15)
roundel(1.73,6.25,1.27,.095,.35,'Rose')
roundel(1.73,6.25,1.48,.089,.07,'Chrome')
group='Register'
box(.43,6.19,1.16,.32,.38,.105,'Ink')
box(.43,6.285,1.221,.25,.089,.026,'Dark')
for row in range(4):
    for col in range(5):
        box(.32+col*.055,6.054+row*.05,1.22,.045,.042,.023,
            'Rose' if col==4 else 'Ceiling' if row else 'Jade')
for i in range(3):
    box(.91,6.21,1.102+i*.006,.33,.23,.005,'Porcelain',.03+i*.08)
bar((.78,6.13,1.125),(1,6.18,1.125),.008,'Ink')
for i in range(9):
    box(1.025,6.20+i*.009,1.119,.035+.02*sin(i),.003,.001,'Dark')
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
        edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle()>.65]
        if edges:
            bmesh.ops.bevel(bm,geom=edges,offset=.007,segments=2,affect='EDGES',clamp_overlap=True)
    bm.normal_update()
    uv=bm.loops.layers.uv.verify()
    for f in bm.faces if m!='Contact' else []:
        axis=max(range(3),key=lambda i:abs(f.normal[i]))
        for loop in f.loops:
            p=loop.vert.co
            loop[uv].uv=(p[1 if axis==0 else 0],p[1 if axis==2 else 2])
    mesh=bpy.data.meshes.new(group+'_'+m)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(materials[m])
    obj=bpy.data.objects.new(mesh.name,mesh)
    bpy.context.collection.objects.link(obj)
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'IceRoom.blend'))
bpy.ops.export_scene.fbx(filepath=str(dest/'IceRoom.fbx'),object_types={'MESH'},bake_anim=False,
                         apply_scale_options='FBX_SCALE_UNITS',use_triangles=True)
