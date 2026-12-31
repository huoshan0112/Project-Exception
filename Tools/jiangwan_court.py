"""Domestic fabric of the tea room's open court. Called from jiangwan_tea."""
from math import sin,cos,pi,sqrt
import random
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import jiangwan_ferry as g
from jiangwan_ferry import box,bar,edge

# sRGB albedo and roughness. Only this trim batch uses the palette.
colours={
    'oak':('70422b',.53), 'heart':('48291e',.49), 'wax':('986138',.43),
    'oxide':('754931',.68), 'green':('294d42',.45), 'rail':('384241',.385),
    'bronze':('b58141',.315), 'aged':('865f36',.478), 'ink':('282922',.72),
    'warm':('d2b382',.75), 'chalk':('ecddc2',.81), 'clay':('9b5037',.74),
    'navy':('435d68',.37), 'umber':('67382a',.76), 'ash':('a09886',.79),
    'bud':('81a341',.62), 'mature':('51722d',.63), 'fern':('3d6a38',.63),
    'tip':('9bab53',.62), 'stem':('526529',.6), 'cane':('ba874f',.72),
    'porcelain':('f3eee1',.31), 'paper':('f5e5bd',.88), 'bun':('fff2d0',.74)
}


def pot(x,y,z,r,mat):
    # Foot ring, curved shoulder, water-stained rim and visible compost.
    profile=[(.57,0),(.61,.088),(.57,.124),(.762,.34),(.904,.718),
             (.89,.938),(.97,.97),(.966,1.099),(.824,1.111),(.82,.997)]
    n=16
    def point(a,s,h):return (x+r*s*cos(a),y+r*s*sin(a),z+r*h)
    for i in range(n):
        a,b=i*2*pi/n,(i+1)*2*pi/n
        for j,((s,h),(u,k)) in enumerate(zip(profile,profile[1:])):
            col='umber' if j in (0,5,8) else 'warm' if j==7 else mat
            g.put('Court_'+col,[point(a,s,h),point(b,s,h),point(b,u,k),point(a,u,k)],[(0,1,2,3)])
    bar('umber',(x,y,z),(x,y,z+r*.042),r*.573,12)
    bar('ink',(x,y,z+r*.976),(x,y,z+1.005*r),.829*r,n)


def leaf(at,angle,span,rise,drop,width,tint,curl=.14):
    along=Vector((cos(angle),sin(angle),0))
    across=Vector((-sin(angle),cos(angle),0))
    up=Vector((0,0,1))
    pts=[]
    # Smoothly tapered and asymmetric. Both sides use a single sheet.
    for k in range(6):
        t=k/5
        mid=at+along*(span*t)+across*curl*span*t*t+up*(rise*t-drop*t*t)
        w=width*(.044+sin(pi*t)**.68)*(1.104-.19*t)
        twist=up*w*(.26*sin(4*t+angle))
        pts.extend((mid-across*w+twist,mid+up*w*.307,mid+across*w-twist))
    faces=[(a,a+3,a+4,a+1) for i in range(5) for a in (3*i,3*i+1)]
    g.put('Court_'+tint,pts,faces)


def rosette(x,y,z,r,seed,mat):
    rng=random.Random(seed)
    pot(x,y,z,r,mat)
    for i in range(26):
        a=i*2.399+seed
        t=(i+rng.random())/26
        length=r*rng.uniform(1.38,2.34)
        at=Vector((x+.318*r*cos(a),y+.318*r*sin(a),z+r*.996))
        leaf(at,a,length*(1.193-t),length*(1.272+.78*t),length*(1.48-1.25*t),
             rng.uniform(.122,.265)*r,'tip' if t>.888 else rng.choice(('mature','fern','bud')))


def hanging(x,y,z,r,h,seed):
    # Three wire stays run from the pot lip to an actual soffit hook.
    pot(x,y,z,r,'green')
    for j in range(3):
        a=j*2*pi/3
        bar('rail',(x+r*.949*cos(a),y+r*.949*sin(a),z+.986*r),(x,y,h),.006,5)
    bar('bronze',(x,y,h-.045),(x,y,h+.021),.029,8)
    for j in range(6):
        a=j*2.399+seed
        p=Vector((x,y,z+r*1.002))
        q=p+Vector((r*1.068*cos(a),r*1.068*sin(a),r*.397))
        bar('stem',p,q,.008,5)
        p=q
        for k in range(4+(seed+j)%5):
            b=a+1.46*(-1 if k%2 else 1)
            q=p+Vector((.024*cos(k*1.53+a),.028*sin(k*1.979+a),-.111-.018*cos(j)))
            bar('stem',p,q,.005,4)
            leaf(p,b,.124+.026*cos(j+k),.073,.132,.053,'bud' if (k+j)%4==0 else 'fern')
            p=q


def screen(x,y,base,side):
    # Rebate and old painted timber louvres fixed back against the jambs.
    t=y+.126*side
    for s in (-1,1):
        u=x+s*.915
        box('oak',u-.049,u+.049,t-.044,t+.044,base+1.121,base+3.055)
        box('wax',u-.076,u+.076,t-.064,t+.064,base+1.148,base+1.209)
        p=u+s*.223
        for k in (-1,1):
            a=p+k*.178
            box('green',a-.029,a+.029,t-.037,t+.037,base+1.264,base+2.878)
        for k in range(15):
            z=base+1.284+.1*k
            box('green',p-.169,p+.169,t-.043,t+.032,z,z+.087)
            box('green',p-.19,p+.19,t-.051,t+.039,z+.067,z+.091)
        for z in (base+1.304,base+2.725):
            box('aged',u-.037,u+.037,t-.061,t+.061,z,z+.116)
    for m,w,z,h in [('heart',1.014,2.951,.096),('wax',1.06,3.038,.044),
                    ('oak',.998,1.061,.074),('chalk',1.046,1.117,.044)]:
        box(m,x-w,x+w,t-.091,t+.091,base+z,base+z+h)
    # Amber and indigo fanlight, with its centre kept clear.
    for i in range(4):
        u=x-.89+i*.445
        for j in range(2):
            p=u+.223
            edge('aged',(p,t),(p+(.169 if j else -.169),t+.002),.018,base+2.744,base+2.764)
        for s in (-1,1):
            bar('oak',(u+.224,t,base+2.591),(u+.224+s*.178,t,base+2.905),.013,5)
        bar('navy' if i in (0,3) else 'bronze',(u+.224,t-.019,base+2.752),
            (u+.224,t+.019,base+2.752),.061,8)


def rolling_blind(x,y,bottom,top):
    # Split cane, kept on the room side of the window. A small gap at
    # either edge leaves the jamb and the folded shutters visible.
    n=int((top-bottom)/.036)
    for k in range(n):
        z=bottom+(top-bottom)*k/n
        box('warm' if k%5 else 'cane',x-.826,x+.826,y-.012,y+.011,z,z+.034)
    for s in (-1,1):
        u=x+s*.638
        bar('heart',(u,y-.018,top+.062),(u,y-.018,bottom-.056),.009,5)
        bar('aged',(u,y-.016,top+.048),(u,y+.215,top+.048),.019,6)
    bar('wax',(x-.859,y,bottom),(x+.859,y,bottom),.038)
    bar('oak',(x-.861,y,top),(x+.861,y,top),.046)
    bar('aged',(x+.812,y-.049,top),(x+.812,y-.049,bottom-.211),.007,5)
    bar('oak',(x+.812,y-.049,bottom-.268),(x+.812,y-.049,bottom-.203),.015,7)


def breakfast():
    # Furniture centres match tea_table(). Bentwood backs follow the
    # perimeter of the existing stool without taking the through lane.
    for x,y,r in [(-11.927,8.67,.784),(-5.677,8.471,.672)]:
        for s in (-1,1):
            cy=y+s*(r+.245)
            for k in range(11):
                a=-1.185+.237*k
                p=(x+.219*sin(a),cy+s*.223*cos(a),.836+.043*cos(a))
                if k:
                    bar('oak',prev,p,.025,6)
                    bar('wax',(*prev[:2],prev[2]-.071),(*p[:2],p[2]-.071),.012,5)
                if not k%2:
                    q=(x+.186*sin(a),cy+s*.184*cos(a),.437)
                    bar('oak',p,q,.018 if k in (0,10) else .011,6)
                    bar('aged',q,(*q[:2],.491),.023,6)
                prev=p
            for j in range(4):
                u,v=((-.158,-.158),(-.158,.158),(.158,.158),(.158,-.158))[j]
                bar('rail',(x+u,cy+v,.001),(x+u*.964,cy+v*.964,.047),.027,6)
        for j in range(32):
            def p(k,h):return (x+r*1.002*cos(k*pi/16),y+r*1.002*sin(k*pi/16),h)
            bar('wax',p(j,.782),p(j+1,.782),.013,5)
    def dish(x,y,z,r):
        for tint,size,k,h in [('navy',.78,0,.01),('porcelain',1,.009,.024),('navy',.94,.022,.027),
                              ('porcelain',.876,.026,.029)]:
            bar(tint,(x,y,z+k),(x,y,z+h),size*r,18)
    # Bamboo baskets, two steamed buns and a vacant circular liner.
    x,y=-11.629,8.587
    dish(x,y,.784,.163)
    z=.812
    bar('wax',(x,y,z),(x,y,z+.021),.124,24)
    for j in range(24):
        a,b=j*pi/12,(j+1)*pi/12
        for mat,rise,h,w in [('cane',.01,.082,.011),('wax',.026,.009,.014),('warm',.091,.012,.013)]:
            edge(mat,(x+.128*cos(a),y+.128*sin(a)),(x+.128*cos(b),y+.128*sin(b)),
                 w,z+rise,z+rise+h)
    for i in range(3):
        x0=x+.064*cos(.32+i*2*pi/3)
        y0=y+.064*sin(.32+i*2*pi/3)
        bar('porcelain',(x0,y0,z+.021),(x0,y0,z+.024),.055,14)
        if i==2:continue
        for j in range(12):
            a,b=pi*j/6,pi*(j+1)/6
            def bun(t,u,h):
                r=u*(1+.07*cos(6*t))
                return (x0+r*cos(t),y0+r*sin(t),z+h)
            profile=[(.042,.024),(.053,.066),(.044,.101),(.015,.118),(.001,.113)]
            for (u,h),(v,k) in zip(profile,profile[1:]):
                g.put('Court_bun',[bun(a,u,h),bun(b,u,h),bun(b,v,k),bun(a,v,k)],[(0,1,2,3)])
    # Saucer, chopsticks on a rest, cream-coloured order slips.
    dish(-11.932,8.273,.784,.062)
    bar('umber',(-11.932,8.273,.815),(-11.932,8.273,.817),.047,16)
    box('navy',-11.656,-11.597,8.321,8.346,.783,.807)
    for u in (-11.647,-11.623):
        bar('heart',(u,8.186,.791),(u+.009,8.438,.827),.006,6)
    for i in range(3):
        box('paper',-11.676+.011*i,-11.492+.009*i,8.904-.022*i,9.034-.018*i,.784+.004*i,.788+.004*i)
    for i in range(6):
        box('oxide',-11.641,-11.52+.025*cos(i),8.882+.018*i,8.886+.018*i,.797,.798)
    # The second table is already cleared. A small ceramic cylinder
    # holds a handful of chopsticks by the folded napkins.
    x,y=-5.291,8.393
    bar('navy',(x,y,.782),(x,y,.946),.059,16)
    bar('porcelain',(x,y,.939),(x,y,.949),.063,16)
    bar('ink',(x,y,.948),(x,y,.951),.054,16)
    for j in range(9):
        a=j*2.4
        bar('wax',(x+.026*cos(a),y+.026*sin(a),.942),
            (x+.067*cos(a),y+.067*sin(a),1.067+.01*cos(j)),.006,5)
    box('paper',-5.435,-5.247,8.547,8.663,.783,.841)


def fit(a,b,c,d,upper,top):
    g.ZONE='Court'
    breakfast()
    rolling_blind(-11.62,11.842,2.324,2.915)
    rolling_blind(-7.337,11.832,5.959,6.977)
    rosette(a+.628,d-.679,.018,.367,31,'clay')
    rosette(a+1.287,d-.452,.018,.209,55,'navy')
    rosette(a+.411,d-1.314,.014,.189,66,'green')
    # The rain chain runs to the grate at the far edge. Keep the middle
    # and the path to the private rooms free.
    x,y=b-.261,d-.196
    bar('bronze',(x,y,.031),(x,y,7.739),.009,6)
    for j in range(32):
        z=.14+.238*j
        bar('aged',(x,y,z),(x,y,z+.062),.033,7)
        bar('bronze',(x,y,z+.062),(x,y,z+.078),.043,7)
    edge('oak',(x,y),(b+.008,y),.079,7.579,7.686)
    hanging(a+.338,c+.359,2.967,.164,3.738,5)
    hanging(b-.323,d-.482,3.193,.155,3.777,12)
    hanging(a+.52,d-.311,6.264,.212,7.548,4)
    hanging(b-.519,c+.34,6.552,.164,7.548,6)
    for base,left in ((0,-6.42),(upper,-5.44)):
        pitch=(left+16.82)/3
        for j in (1,2):
            screen(-16.82+pitch*(j+.5),12.052,base,-1)
        for j in (1,2,3):
            screen(-16.82+3.205*(j+.5),4.707,base,1)
        for z,h,m in [(.091,.033,'heart'),(.929,.073,'oak'),(1.009,.019,'wax')]:
            box(m,-13.095,left-.056,11.792,11.927,base+z,base+z+h)
    # Tie beams, stepped capitals, corner braces and a thin bronze inlay
    # project into the well, without covering the opening with a roof.
    corners=[(a,c),(b,c),(b,d),(a,d)]
    for i,p in enumerate(corners):
        q=corners[(i+1)%4]
        for z in (upper,top):
            for key,w,dz,h in [('oak',.246,-.389,.189),('heart',.284,-.247,.089),
                               ('wax',.273,-.409,.044),('aged',.267,-.335,.018)]:
                edge(key,p,q,w,z+dz,z+dz+h)
            for side in (1,-1):
                for j in range(3):
                    t=.5+side*(.5-(.042+.028*j))
                    u=p[0]+(q[0]-p[0])*t
                    v=p[1]+(q[1]-p[1])*t
                    bar('wax',(u,v,z-.663+.08*j),(u,v,z-.348),.059,6)
        x,y=p
        for z in (0,upper):
            for key,r,h,k in [('ash',.137,.013,.241),('chalk',.156,.222,.276),
                              ('aged',.118,.298,.343),('oak',.112,3.107,3.328),
                              ('wax',.152,3.277,3.363),('heart',.179,3.356,3.476)]:
                bar(key,(x,y,z+h),(x,y,z+k),r,12)
        # Repeated iron diamonds sit between the retained horizontal bars.
        for j in range(12):
            t=(j+.5)/12
            mid=Vector((x+t*(q[0]-x),y+t*(q[1]-y),upper+.572))
            v=Vector((q[0]-x,q[1]-y,0))/25
            h=Vector((0,0,.232))
            ring=[mid-h,mid+v,mid+h,mid-v,mid-h]
            for k in range(4):
                bar('rail',ring[k],ring[k+1],.012,5)
            if j%3==1:bar('aged',mid-h*.27,mid+h*.27,.03)
    # Extend four rafter tails to carry the hanging baskets.
    for x,y,z,u,v in [(a+.338,c+.359,3.738,a,c),(b-.323,d-.482,3.777,b,d),
                      (a+.52,d-.311,7.548,a,d),(b-.519,c+.34,7.548,b,c)]:
        edge('oak',(x,y),(u,v),.089,z-.017,z+.081)

    # Do not leave cut geometry or its throwaway materials in the FBX.
    points,polys,keys=[],[],[]
    for name in list(g.parts):
        if not name.startswith('Court_'):continue
        vs,fs=g.parts.pop(name)
        offset=len(points)
        points.extend(vs)
        polys.extend(tuple(q+offset for q in f) for f in fs)
        keys.extend([name.split('_')[1]]*len(fs))
    tree=BVHTree.FromPolygons(points,polys)
    for u in (-9.42,-9.0,-8.58):
        for v in (7.693,8.15,8.612):
            assert tree.ray_cast(Vector((u,v,1.62)),Vector((0,0,1)),6.55)[0] is None
    g.put('Court_Wood',points,polys)

    def tint(mesh):
        samples=[]
        for k in range(10):
            t=(k+.5)*.1
            a=k*2.399963
            samples.append((cos(a)*sqrt(t),sin(a)*sqrt(t),sqrt(1-t)))
        paint=mesh.color_attributes.new(name='Court',type='BYTE_COLOR',domain='CORNER')
        for f,material in zip(mesh.polygons,keys):
            rgb,rough=colours[material]
            base=[(int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4)]
            n=f.normal
            u=n.orthogonal().normalized()
            v=n.cross(u)
            rays=[u*x+v*y+n*z for x,y,z in samples]
            for idx in f.loop_indices:
                p=mesh.vertices[mesh.loops[idx].vertex_index].co.lerp(f.center,.063)+n*.001
                shade=0
                for ray in rays:
                    d=tree.ray_cast(p,ray,.41)[3]
                    if d is not None:shade+=1-d/.41
                factor=max(.262,1-.096*shade)
                paint.data[idx].color=tuple(factor*c for c in base)+(rough,)
        print('Light well',len(mesh.loop_triangles),'triangles, nine clear sky rays')
    return tint
