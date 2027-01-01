"""Tree pits, positions and corner sight lines belong to the walkable street."""
from math import cos, sin, pi, tanh
import random

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import jiangwan_ferry as g


def tree(x,y,seed,arms,base,wide):
    rng=random.Random(seed)
    branch,spray=g.fig_growth(rng)
    offset={n:len(g.parts[n][0]) for n in ('Fig_Bark','Fig_Leaf')}
    origin=Vector((x,y,.087))
    right=seed==67
    yard=seed==113
    # Kept low by the old shop canopy on the west. At the camera shop
    # the crown is raised over the awning and pruned back from the wires.
    elbow=origin+Vector((-.147 if right else .143,.064,base*.58))
    fork=origin+Vector((-.244 if right else .046,.044,base))
    r=.328 if yard else .204
    branch([origin,origin+Vector((.039,.031,.365)),elbow,fork],
           [r*1.42,r*1.13,r*.79,r*.886],11)
    for k in range(7):
        a=k*2.39
        d=Vector((cos(a),sin(a),0))
        if yard:
            branch([origin+d*.643,origin+d*r+Vector((0,0,.339)),
                    elbow+d*r*.762,fork+d*r*.57],[.071,.079,.042,.016],6)
            continue
        # Buttresses split close to grade. Veer along the inside of the
        # curb, leaving a recess between adjacent roots instead of a cone.
        side=Vector((-d.y,d.x,0))
        sign=-1 if k%2 else 1
        toe=origin+d*(.436+.041*sin(a*3))+side*.044*sign
        knee=origin+d*.337+side*.086*sign+Vector((0,0,.042+.024*sin(a)))
        trunk=origin+d*r+side*.041*sign+Vector((0,0,.323+.111*cos(a)))
        branch([toe-Vector((0,0,.035)),knee,trunk,elbow+d*r*.762,fork+d*r*.57],
               [.019,.083,.064,.042,.016],7)
        for j in (-1,1):
            tip=origin+d*.427+side*.206*j-Vector((0,0,.039))
            branch([knee,knee.lerp(tip,.47)+Vector((0,0,.011)),tip],[.042,.031,.008],6)
    for i in range(arms):
        a=2.39996*i+seed*.27
        d=Vector((cos(a),sin(a),0))
        reach=wide*rng.uniform(.68,1.19)
        rise=rng.uniform(.84,1.58)
        if i%4==1:
            reach*=.53
            rise+=.943
        if right and d.x>.25:
            reach*=.48
            rise+=.57
        if not yard:
            # Street pruning: one broad and low, one swept into an upper
            # fan. Keep the photo shop's high glazing clear below.
            if right:
                rise+=.96 if i in (0,3,7) else .28*d.y
                reach*=.78 if i%3 else 1.03
            else:
                reach*=1.34 if d.x<0 else .87
                rise+=.21+.42*cos(a*2)
        bend=fork.lerp(elbow,rng.uniform(.031,.34))
        mid=fork+d*reach*.47+Vector((.09*cos(i),.113*sin(i),rise*.836))
        end=fork+d*reach+Vector((.076*cos(a),.062*sin(a),rise))
        branch([bend,bend.lerp(mid,.45)+Vector((.03,-.05,.187)),mid,end],
               [.108,.092,.065,.022],7)
        if i%3==0:
            v=mid.lerp(end,.531)
            for k in range(2):
                drop=min(v.z-2.47,rng.uniform(.49,1.488))
                p=v+Vector((.027*k,.007*k,0))
                branch([p,p+Vector((-.057,.039,-drop*.68)),p+Vector((.024,.073,-drop))],
                       [.012,.008,.003],4)
        for k in range(4):
            t=a+1.711*k
            trunk=mid.lerp(end,.56+k*.139)
            end2=end+Vector((.569*cos(t),.536*sin(t),rng.uniform(-.154,.646)))
            branch([trunk,trunk.lerp(end2,.535)+Vector((.063,.013,.12)),end2],
                   [.041,.031,.009],5)
            for j in range(5):
                u=2.4*j+t
                bud=end2+Vector((.288*cos(u),.28*sin(u),rng.uniform(-.269,.31)))
                branch([end2,bud],[.012,.004],4)
                if yard:
                    spray(bud,u,9,i%4==0)
                else:
                    spray(bud,u,13,i%4==0,True)
    # A continuous bend rather than clipping off all vertices on one
    # plane. Apply it equally to the twig, stem, leaf and rib.
    for n,start in offset.items():
        vertices=g.parts[n][0]
        for i in range(start,len(vertices)):
            a,b,h=vertices[i]
            if yard:
                if a<12.47:a=12.47-1.318*tanh((12.47-a)/1.318)
                b=y+(b-y)*1.129
            else:
                # Do not run a crown through the three overhead wires.
                if b<y:b=y+1.205*tanh((b-y)/1.371)
                else:b=y+1.992*tanh((b-y)/2.18)
                assert b> -7.065
                if right and h>2.7:
                    a-=.397*min(1,(h-2.7)/1.51)
                    if a>x+.107:a=x+.107+.554*tanh((a-x-.107)/.82)
            vertices[i]=(a,b,h)
            if n=='Fig_Leaf':
                col=g.fig_tint[n][i]
                light=.54+.546*max(0,min(1,(h-base-.597)/2.44))
                if right:col=(col[0]*1.143,col[1]*1.093,col[2]*.942)
                g.fig_tint[n][i]=tuple(v*light for v in col[:3])+(1,)
                assert h>2.219,h


def storefront(b,x,box,bar,roundel):
    """Keep these three front windows outside the playable interior."""
    if b==0:
        for dx in (-1.842,-1.23,-.613,0,.613,1.23,1.842):
            box(x+dx,-2.345,1.533,.067,.114,3.07,'Jade')
        for h in (.17,.84,2.352,3.031):
            box(x,-2.345,h,3.792,.114,.089,'Chrome')
        for i in range(11):
            z=2.387+.057*i
            box(x,-2.384,z,3.72,.101,.043,'Dark')
        for j in range(8):
            box(x-.937+j*.275,-2.289,1.894,.184,.055,.502,'Cotton' if j%3 else 'Canvas')
        return
    # Dark timber apothecary. A fanlight runs above a shallow gallery of
    # drawers, stoppered ceramic jars and a two-panel folding door.
    if b==1:
        for side in (-1,1):
            u=x+side*1.904
            box(u,-2.401,1.558,.193,.37,3.12,'Rose')
            box(u,-2.411,.215,.261,.428,.442,'Dark')
            box(u,-2.424,2.816,.297,.416,.189,'Canvas')
            bar((u,-2.466,2.555),(u,-3.021,2.897),.039,'Dark',6)
        box(x,-2.68,2.996,4.424,1.017,.168,'Rose')
        box(x,-3.186,2.977,4.408,.042,.035,'Canvas')
        for j in range(14):
            u=x-1.713+j*.263
            box(u,-2.34,2.689,.219,.084,.304,'WarmPane' if j%4 else 'Canvas')
            box(u-.124,-2.387,2.66,.037,.095,.358,'Rose')
        box(x+.544,-2.41,.483,2.533,.271,.967,'Rose')
        for j in range(5):
            u=x-.43+j*.483
            box(u,-2.561,.442,.409,.053,.66,'Dark')
            box(u,-2.592,.442,.348,.041,.578,'Rose')
        for z in (1.513,1.958,2.381):
            for k in range(7):
                u=x-.468+k*.334
                box(u,-2.318,z,.298,.137,.374,'Rose')
                box(u,-2.395,z+.045,.141,.022,.084,'Ceiling')
                box(u,-2.412,z-.051,.085,.035,.043,'Canvas')
        box(x+.537,-2.522,.963,2.613,.487,.098,'Dark')
        for j in range(9):
            u=x-.472+j*.244
            h=.233+.029*(j%3)
            roundel(u,-2.591,1.017+h*.5,.092,h,'Ceiling',.91,10)
            roundel(u,-2.591,1.033+h,.085,.057,'Rose',.84,10)
            box(u,-2.681,1.138,.069,.02,.098,'Cotton')
        for u in (x-1.517,x-.986):
            box(u,-2.417,1.272,.479,.149,2.48,'Rose')
            box(u,-2.502,1.751,.407,.051,1.27,'Ink')
            for k in range(4):
                box(u-.146+.093*k,-2.541,1.751,.022,.036,1.257,'Dark')
        for u in (x-.721,x+.517,x+1.794):
            box(u,-2.615,1.667,.057,.045,1.646,'Dark')
        box(x,-2.491,2.483,3.847,.293,.085,'Dark')
        return
    # The last bay has just raised its shutter. Rolls of cloth and a
    # treadle table show under the edge even with all signage removed.
    for s in (-1,1):
        box(x+s*1.902,-2.373,1.546,.125,.234,3.112,'Jade')
    box(x,-2.472,2.389,3.783,.133,1.431,'Tile')
    for j in range(13):
        box(x,-2.548,1.722+j*.113,3.788,.038,.041,'Jade')
    box(x,-2.491,1.666,3.833,.206,.083,'Dark')
    for k in range(8):
        h=1.126+(k%3)*.122
        m=('Jade','Cotton','Canvas','Lime','Rose')[k%5]
        u=x-1.629+.184*k
        roundel(u,-2.467,h*.5,.087,h,m,1,10)
        roundel(u,-2.467,h*.62,.09,.043,'Ceiling',1,10)
    box(x+.851,-2.497,.793,1.523,.457,.092,'Rose')
    for u in (x+.219,x+1.488):
        box(u,-2.522,.431,.075,.137,.803,'Dark')
    box(x+.858,-2.508,1.109,.65,.194,.145,'Jade')
    box(x+1.064,-2.506,.943,.191,.199,.248,'Jade')
    box(x+.541,-2.519,.986,.046,.067,.252,'Ceiling')
    bar((x+1.208,-2.504,1.097),(x+1.257,-2.504,1.097),.14,'Chrome',12)

def neighbour(b,x,box,bar):
    """West of the tea house. The paved alley fixes the back at Y=2.52."""
    def post(a,y,z0,z1,w,finish):
        box(a,y,(z0+z1)*.5,w,w,z1-z0,finish)

    def sash(a,y,sill,w,h,n,frame,lit):
        box(a,y,sill+h*.5,w+.1,.121,h+.12,'Dark')
        for k in range(n):
            mid=a+w*((k+.5)/n-.5)
            box(mid,y-.078,sill+h*.5,w/n-.046,.069,h-.069,'WarmPane' if k==lit else 'Ink')
        for k in range(n+1):
            post(a+w*(k/n-.5),y-.128,sill,sill+h,.049,frame)
        for z in (sill,sill+h*.723,sill+h):
            box(a,y-.128,z,w+.073,.052,.058,frame)
        box(a,y-.107,sill-.105,w+.263,.349,.143,'Ceiling')

    def parapet(a,y,z,w,n):
        box(a,y,z+.129,w,.131,.252,'Tile')
        for j in range(n+1):
            p=a+w*(j/n-.5)
            post(p,y,z+.212,z+.921,.078,'Ceiling')
        box(a,y,z+.926,w+.155,.211,.108,'Lime')
        box(a,y,z+.58,w,.055,.049,'Jade')

    if b==0:
        # A narrow covered balcony over the ironmonger's shop. Existing
        # floor-level laundry remains at the old line of the handrail.
        box(x,.674,6.768,4.524,3.692,5.616,'Paint')
        for side in (-1,1):
            box(x+side*2.086,-1.932,6.744,.302,2.121,5.67,'Tile')
            post(x+side*1.871,-2.883,4.023,9.721,.18,'Ceiling')
        for i in range(2):
            z=4.16+2.712*i
            box(x,-2.047,z,4.486,2.15,.185,'Lime')
            sash(x-.819,-1.218,z+.238,1.397,2.037,3,'Rose',1 if not i else -1)
            sash(x+.969,-1.218,z+.747,1.514,1.505,3,'Jade',2 if i else -1)
            if not i:
                for k in range(17):
                    u=x-1.782+k*.22275
                    post(u,-2.982,z+.036,5.532,.027,'Dark')
                for h in (4.45,5.028,5.54):
                    box(x,-2.989,h,3.737,.058,.052,'Chrome')
            else:
                # A later balcony enclosure, chamber for the actual
                # compressor, and ledge beneath its two steel brackets.
                box(x,-2.932,7.364,3.827,.158,.833,'Tile')
                sash(x-.833,-2.836,7.886,1.694,1.462,4,'Jade',0)
                sash(x+1.335,-2.836,7.886,.747,1.462,2,'Jade',-1)
                box(x+.39,-3.218,8.082,1.296,.839,.091,'Lime')
                for dx in (-.43,.43):
                    bar((x+.4+dx,-2.946,7.684),(x+.4+dx,-3.551,8.053),.031,'Dark')
        box(x,-1.789,9.713,4.642,3.104,.246,'Lime')
        box(x,.921,9.703,4.583,3.261,.258,'Lime')
        parapet(x,-2.961,9.811,4.18,14)
        box(x-.472,.871,10.517,2.726,2.371,1.494,'Tile')
        box(x-.472,.871,11.273,2.929,2.577,.131,'Ceiling')
        sash(x-.551,-.351,10.062,1.585,.911,4,'Dark',-1)
    if b==1:
        # The next family's upper rooms retreat behind a long, lime
        # washed parapet. One lightwell, two different window openings.
        box(x,.211,6.575,4.503,4.618,5.226,'Tile')
        box(x-.424,.482,10.31,3.603,4.076,2.276,'Paint')
        for j,z in enumerate((4.892,7.397)):
            sash(x-.514,-2.13,z,2.566,1.62,4,'Jade',-1 if j else 2)
            sash(x+1.469,-2.13,z+.483,.607,1.098,2,'Dark',-1)
            box(x-.514,-2.476,z+1.815,2.971,.792,.121,'Ceiling')
            for i in range(12):
                post(x-1.791+i*.229,-2.478,z-.106,z+.638,.029,'Dark')
            box(x-.521,-2.379,z-.139,2.746,.61,.141,'Lime')
            box(x-.521,-2.478,z+.649,2.762,.066,.055,'Chrome')
        box(x,-.029,9.197,4.632,5.096,.184,'Lime')
        sash(x-.419,-1.58,9.566,2.766,1.521,5,'Rose',3)
        for j in range(6):
            t=j/6
            box(x-.424,-1.658-1.34*t,11.563-.373*t,3.996,.254,.121,'Rose')
        for dx in (-1.492,1.492):
            bar((x-.424+dx,-1.558,10.785),(x-.424+dx,-2.662,11.221),.043,'Dark',6)
        box(x-.424,.56,11.518,3.923,4.176,.169,'Lime')
        box(x+1.765,-1.17,9.527,.71,2.7,.575,'Tile')
    if b==2:
        # Stepped living quarters and a separate shaft of small landing
        # lights replace the former blind upper box.
        box(x,.349,8.552,4.512,4.342,9.202,'Paint')
        box(x-1.617,-1.966,8.922,1.231,1.31,9.901,'Lime')
        for i in range(3):
            z=4.994+2.866*i
            sash(x+.517,-1.861,z,2.636,1.724,4,'Jade',i if i%2 else -1)
            box(x+.51,-2.184,z+1.856,3.19,.878,.126,'Ceiling')
            sash(x-1.598,-2.645,z+.623,.741,1.449,2,'Dark',-1)
            if i!=1:
                box(x+.53,-2.24,z-.646,3.297,1.337,.17,'Ceiling')
                parapet(x+.53,-2.826,z-.541,3.082,12)
        box(x-.213,.254,13.217,4.993,4.836,.211,'Lime')
        box(x-1.617,-1.986,13.913,1.373,1.599,.188,'Ceiling')
    height=(9.714,9.212,13.113)[b]
    box(x+2.041,-3.089 if b==0 else -2.266,(height+3.931)/2,.089,.093,height-3.931,'Chrome')

def planting_beds(parts):
    """Mounded earth and grit inside the old square curb. Reuse Trees_Tea."""
    import bmesh
    bm=parts[('Trees','Tea')]
    rng=random.Random(389)
    for cx,cy in ((-6.049,-5.813),(6.386,-5.827)):
        last=None
        for i in range(17):
            row=[]
            for j in range(17):
                u,v=(i-8)*.0326*2,(j-8)*.0326*2
                d=max(abs(u),abs(v))
                h=.083+.025*(1-d/.523)+rng.uniform(-.009,.009)
                p=bm.verts.new((cx+u,cy+v,h))
                if last and j:
                    bm.faces.new((last[j-1],row[-1],p))
                    bm.faces.new((last[j-1],p,last[j]))
                row.append(p)
            last=row
        for j in range(85):
            a=rng.random()*pi*2
            p=Vector((cx,cy,.089))+Vector((cos(a),sin(a),0))*rng.uniform(.326,.479)
            r=rng.uniform(.008,.043)
            ring=[bm.verts.new(p+Vector((cos(k*1.57+a)*r,sin(k*1.57+a)*r*.72,0))) for k in range(4)]
            tip=bm.verts.new(p+Vector((r*.24,0,r*.638)))
            for k in range(4):
                bm.faces.new((ring[k-1],ring[k],tip))


def low_growth():
    # Folded leaf geometry in the existing double-sided tree mesh. The
    # west pit is colonised by broad shoots, the newer east curb by sedge.
    rng=random.Random(525)
    uv=((.5,0),(0,.43),(.5,.43),(1,.43),(.5,1))
    def blade(p,a,r,w,rise,bow,col):
        across=Vector((-sin(a),cos(a),0))*w
        delta=Vector((cos(a)*r,sin(a)*r,rise))
        b=p+delta*.46+Vector((0,0,bow))
        g.put('Fig_Leaf',list(map(tuple,[p,b-across,b+Vector((0,0,.37*w)),b+across,p+delta])),
              [(0,1,2),(0,2,3),(1,4,2),(2,4,3)])
        scale=rng.uniform(.65,1.235)
        for u,v in uv:
            g.fig_uv['Fig_Leaf'].append((u,v))
            g.fig_tint['Fig_Leaf'].append(tuple(c*scale*(.48+.54*v) for c in col)+(1,))
    for cx,cy in ((-6.049,-5.813),(6.386,-5.827)):
        west=cx<0
        for j in range(12 if west else 7):
            a=.9*j+1.11*cx
            r=rng.uniform(.379,.465)/max(abs(cos(a)),abs(sin(a)))
            p=Vector((cx+r*cos(a),cy+r*sin(a),.082))
            for i in range(8):
                angle=a+i*2.4
                size=rng.uniform(.085,.29)
                w=size*(.128 if west else .047)
                base=(.135,.206,.036) if i%3 else (.201,.259,.04)
                blade(p,angle,size*.76,w,rng.uniform(.081,.211),size*.272,base)
        # Wind carries a few dry leaves to the lee of each tree and
        # to the road, outside the raised stone perimeter.
        for k in range(46):
            a=rng.gauss(2.17 if west else -.46,.83)
            d=(.648+.63*rng.random()**3)/max(abs(cos(a)),abs(sin(a)))
            p=Vector((cx+d*cos(a),cy+d*sin(a),-.0075))
            if p.y<-7.22:continue
            size=rng.uniform(.051,.154)
            colour=rng.choice([(.261,.123,.025),(.175,.161,.049),(.406,.224,.043)])
            blade(p,a+rng.uniform(-1.35,1.35),size,size*.183,.002,size*.068,colour)

def bake_fronts():
    """Share the house shader. Bake the window reveals against adjoining
    walls and the shade beneath ledges for each mesh resolution separately.
    No additional in-game shadow pass, reflection probe or image map.
    """
    finishes={
        'Paint':('dcc5a4',.802),'Ceiling':('e9dfc6',.735),'Lime':('c5b596',.806),
        'Ink':('2e3d41',.222),'WarmPane':('9d8b6f',.229),'Dark':('2b3435',.52),
        'Chrome':('777b71',.41),'Jade':('30504b',.51),'Rose':('803b31',.556),
        'Tea':('564431',.81),'Shutter':('93998e',.641),'Tile':('8aa89f',.655),
        'Cotton':('956451',.722),'Canvas':('d4ad6e',.725)}
    meshes=[o.data for o in bpy.context.scene.objects if o.type=='MESH' and
            o.name.startswith(('Frontage_','FarBlocks_','Trees_Tea','Trees_Lime'))]
    verts=[]
    faces=[]
    for mesh in meshes:
        start=len(verts)
        verts.extend(tuple(v.co) for v in mesh.vertices)
        faces.extend(tuple(start+k for k in f.vertices) for f in mesh.polygons)
    tree=BVHTree.FromPolygons(verts,faces)
    samples=[]
    for j in range(8):
        a=j*2.39996
        t=(j+.5)/8
        samples.append((cos(a)*t**.5,sin(a)*t**.5,(1-t)**.5))
    count=0
    for mesh in meshes:
        key=mesh.name.split('_')[1]
        if key not in finishes:continue
        tint=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER')
        default=finishes[key]
        for face in mesh.polygons:
            centre=face.center
            name,rough=default
            if mesh.name=='Trees_Lime':
                name='958574' if centre.x<0 else 'ab9f88'
            if mesh.name=='Trees_Tea':
                name=('594a37','6b583e','725b43','4d4231')[int(abs(centre.x*253+centre.y*93))%4]
            # An earlier brick landing, the faded ochre shop and the blue
            # mosaic wing were repaired on different budgets.
            if key=='Rose' and -41<centre.x<-34 and -16.9<centre.y<-5.18:
                name,rough='9e6047',.896
            if key=='Lime' and -22.5<centre.x<-19.85 and centre.z>3.96:
                name,rough='926451',.895
            if key=='Paint' and -19.86<centre.x<-15.36 and centre.z>4:
                name='c59673'
            if key=='Tile' and -15.35<centre.x<-10.8:name='90a79a'
            if key=='Chrome' and -10.5<centre.x<-7 and centre.z<1.64:
                name,rough='a9a396',.41
            rgb=tuple((int(name[i:i+2],16)/255)**2.2 for i in (0,2,4))
            n=face.normal
            a=n.orthogonal().normalized()
            b=n.cross(a)
            dirs=[a*x+b*y+n*z for x,y,z in samples]
            # Use one value for small trim. Large walls interpolate
            # between corners, so the exposed edge stays brighter.
            small=face.area<.023
            light=None
            for loop in face.loop_indices:
                if not small or light is None:
                    v=mesh.vertices[mesh.loops[loop].vertex_index].co
                    p=(centre if small else v.lerp(centre,.031))+n*.003
                    blocked=0
                    for ray in dirs:
                        d=tree.ray_cast(p,ray,.68)[3]
                        if d is not None:blocked+=1-d/.68
                    light=max(.345,1-.804*blocked/len(dirs))
                    if centre.z<3.12 and -19.9<centre.x<-10.9:
                        light=.278+.722*light
                tint.data[loop].color=tuple(c*light for c in rgb)+(rough,)
        count+=1
    print('Painted fronts',count,flush=True)
    assert count>=10

def grow(materials):
    tree(-6.049,-5.813,62,10,2.476,1.826)
    tree(6.386,-5.827,67,10,3.041,1.786)
    tree(13.64,1.24,113,13,3.221,2.68)
    trees=[BVHTree.FromPolygons(*g.parts[n]) for n in ('Fig_Bark','Fig_Leaf')]
    eye=Vector((4.82,-14.91,1.632))
    for name,x,y,z,w,h in [('tea',0,-2.39,4.172,5.8,.42),
                            ('camera',8.572,-2.51,3.466,2.56,.39),
                            ('studio',8.572,-2.19,6.386,2.74,3.286)]:
        hidden=0
        for i in range(31):
            for j in range(15):
                target=Vector((x+w*(i/30-.5),y,z+h*(j/14-.5)))
                ray=target-eye
                if any(t.ray_cast(eye,ray.normalized(),ray.length)[0] is not None for t in trees):
                    hidden+=1
        print('Street sight',name,hidden,'of',31*15,flush=True)
        if name in ('tea','camera'):assert hidden==0
        if name=='studio':assert hidden<93
    low_growth()
    total=0
    for material in ('Leaf','Bark'):
        name='Fig_'+material
        verts,faces=g.parts[name]
        mesh=bpy.data.meshes.new('Trees_'+material)
        mesh.from_pydata(verts,[],faces)
        assert not mesh.validate(verbose=True)
        mesh.update()
        g.fig_attributes(name,mesh,mesh.uv_layers.new(name='GrowthUV'),verts,faces)
        mesh.materials.append(materials[material])
        obj=bpy.data.objects.new('Trees_'+material,mesh)
        bpy.context.scene.collection.objects.link(obj)
        total+=len(mesh.loop_triangles)
    count=sum(1 for u,v in g.fig_uv['Fig_Leaf'] if v==0)
    print('Street figs',count,'leaves',total,'triangles',flush=True)
    assert total<71000
