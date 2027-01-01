"""The watch repair shop at the northern bus crossing. Blender, metres.
Positive Y faces the pavement. Use one pigment mesh for the workroom,
independent of the three pairs of hands. No projected images or glass probes.
"""
from math import cos,sin,pi
import bpy
from mathutils.bvhtree import BVHTree
import jiangwan_ferry as g
from jiangwan_daylight import contact_colours

paints={
    'teak':('925134',.56),'edge':('502e24',.49),'cedar':('b87a4a',.54),
    'linen':('eed9ab',.78),'paper':('fff2cf',.74),'oxide':('675345',.78),
    'blue':('447471',.47),'tile':('40726c',.655),'black':('171e22',.43),
    'brass':('d3a558',.31),'zinc':('9ea8a6',.36),'navy':('234943',.45),
    'well':('292624',.79),'leather':('793a29',.72),'jade':('438275',.53),
    'peach':('caaa82',.8),'sky':('69969a',.25),'red':('992c20',.512),
    'chalk':('ebdfbe',.83),'glass':('344748',.226),'felt':('486658',.82)
}
P=g.box
rod=g.bar


def build(material,far):
    previous=g.ZONE
    g.ZONE='Bench'
    def face(m,points):
        g.put('Bench_'+m,points,[tuple(range(len(points)))])
    def dial(m,x,y,h,r,n=24):
        # The customer looks south. Numbers increase clockwise from twelve.
        pts=[(x+r*sin(2*pi*i/n),y,h+r*cos(2*pi*i/n)) for i in range(n)]
        face(m,pts)
    def strip(m,x,y,h,a,u,v,w):
        dx,dz=-sin(a),cos(a)
        face(m,[(x+t*dx+s*dz,y,h+t*dz-s*dx) for t,s in ((u,-w),(v,-w),(v,w),(u,w))])
    def marks(x,y,h,r):
        for j in range(12):
            strip('black',x,y,h,j*pi/6,r*(.705 if j%3==0 else .797),r*.946,r*(.037 if j%3==0 else .024))
    def pull(x,y,h):
        P('brass',x-.044,x+.044,y,y+.012,h-.018,h+.018)
        P('paper',x-.034,x+.034,y+.012,y+.014,h-.011,h+.011)
        if not far:rod('brass',(x-.024,y+.025,h-.032),(x+.024,y+.025,h-.032),.007,6)

    # Iron bracket and double-faced pavement clock. A passenger can
    # locate the repair bench before seeing the recessed storefront.
    px,py,pz=-5.605,-14.576,2.804
    P('navy',px-.094,px+.094,-15.683,-15.414,3.115,3.669)
    rod('navy',(px,-15.533,3.445),(px,py+.281,3.445),.041,10)
    rod('brass',(px,-15.546,3.14),(px,py-.247,3.444),.023,8)
    for j in range(7):
        a=j*pi/7
        b=(j+1)*pi/7
        rod('navy',(px,py-.451+.227*cos(a),3.434+.154*sin(a)),
            (px,py-.451+.227*cos(b),3.434+.154*sin(b)),.017,6)
    rod('brass',(px,py+.23,3.391),(px,py+.23,3.514),.053,8)
    for s in (-1,1):
        y=py+.175*s
        rod('black',(px,y,3.14),(px,y,3.46),.026,8)
    def disk(m,l,r,rad):
        rod(m,(px+l,py,pz),(px+r,py,pz),rad,32 if not far else 20)
    disk('navy',-.102,.102,.374)
    disk('brass',-.107,.107,.359)
    disk('black',-.111,.111,.348)
    disk('linen',-.116,.116,.332)
    for s in (-1,1):
        for j in range(12):
            a=j*pi/6
            long=j%3==0
            inner,w=(.211,.019) if long else (.266,.012)
            face('black',[(px+.12*s,py+s*(sin(a)*d+cos(a)*k),pz+cos(a)*d-sin(a)*k)
                for d,k in ((inner,w),(.313,w),(.313,-w),(inner,-w))])
    disk('brass',-.148,.148,.029)
    # Thin shadow lines from the repaired wood lintel under the old sign.
    for x in (-6.011,-2.251):
        P('cedar',x-.116,x+.116,-15.678,-15.392,2.177,2.509)
        P('brass',x-.13,x+.13,-15.667,-15.364,2.391,2.431)
        for j in range(3):
            P('teak',x-.15,x+.15,-15.596,-15.402+.073*j,2.432+j*.096,2.523+j*.096)

    # The transfer beam leaves the existing shop plate and fluorescent
    # bar in place. Step the threshold back into the original tenancy.
    P('teak',-6.196,-2.079,-18.825,-15.498,-.047,.038)
    P('linen',-6.206,-2.079,-18.931,-18.768,.011,2.997)
    P('chalk',-6.198,-2.082,-18.833,-15.565,2.898,2.995)
    for x in (-6.204,-2.219):
        P('peach',x,x+.141,-18.842,-15.582,.018,2.975)
        P('navy',x-.012,x+.153,-18.852,-15.548,.018,1.152)
        P('edge',x-.014,x+.166,-15.864,-15.484,.014,2.969)
    P('navy',-6.088,-2.176,-18.767,-18.717,.038,1.147)
    P('teak',-6.104,-2.167,-18.751,-18.631,1.106,1.182)
    P('edge',-6.148,-2.136,-15.695,-15.462,2.466,2.562)
    for j in range(8):
        x=-6.049+.477*j
        P('sky' if j%3 else 'blue',x,x+.445,-15.693,-15.618,2.522,2.891)
        P('teak',x-.048,x+.012,-15.688,-15.501,2.511,2.911)
        rod('brass',(x,-15.6,2.54),(x+.424,-15.6,2.879),.012,5)
    # Older suspended enamel repair board under the transom.
    P('brass',-4.085,-3.019,-15.507,-15.452,2.289,2.534)
    P('red',-4.069,-3.036,-15.459,-15.443,2.303,2.515)
    for x in (-3.916,-3.217):
        rod('brass',(x,-15.412,2.514),(x,-15.564,2.59),.005,6)
    # The old wooden shutters fold back on the left. The repairer
    # uses a narrow louvred door on the right of the open counter.
    for j in range(4):
        x=-2.349-.075*j
        P('teak',x,x+.057,-16.235,-15.471-.021*j,.061,2.472)
        P('brass',x-.002,x+.059,-15.467-.021*j,-15.458-.021*j,1.03,1.109)
    P('edge',-6.054,-5.335,-16.074,-15.974,.04,2.489)
    P('blue',-5.989,-5.42,-15.984,-15.961,.123,1.05)
    P('glass',-5.989,-5.42,-15.993,-15.954,1.116,2.397)
    for i in range(9):
        h=1.567+i*.098
        P('cedar',-5.999,-5.41,-15.963,-15.912,h,h+.052)
    for x in (-5.381,-2.642):
        P('edge',x-.061,x+.061,-15.833,-15.417,.034,2.49)
        P('brass',x-.024,x+.024,-15.419,-15.408,.167,2.456)
    rod('brass',(-5.499,-15.894,1.021),(-5.499,-15.894,1.254),.021)
    for h in (1.021,1.254):
        rod('brass',(-5.499,-15.995,h),(-5.499,-15.883,h),.017)
    # The repair room has a cork board beside the regulator. Loose
    # receipts and one faded technical diagram, visible from the counter.
    P('teak',-6.066,-5.994,-18.054,-16.565,1.336,2.344)
    P('oxide',-6.011,-5.98,-18.016,-16.599,1.381,2.313)
    for i in range(5):
        z=1.44+.356*(i%2)+.044*sin(i*3)
        y=-17.951+i*.246
        P('paper' if i!=3 else 'peach',-5.989,-5.967,y,y+.213,z,z+.327)
        rod('red',(-5.986,y+.112,z+.309),(-5.944,y+.112,z+.309),.012)
        for k in range(4):
            h=z+.159-.028*k
            P('oxide',-5.97,-5.964,y+.03,y+.153+.036*cos(i+k),h,h+.008)
    # Recessed enamel panels, a rubbed brass nosing and a linoleum top.
    P('navy',-5.348,-2.646,-16.26,-15.573,.013,.936)
    P('edge',-5.38,-2.637,-16.342,-15.409,.887,.969)
    P('cedar',-5.364,-2.651,-16.331,-15.414,.965,.993)
    P('brass',-5.347,-2.648,-15.42,-15.406,.928,.949)
    for j in range(4):
        x=-5.291+.655*j
        P('teak',x,x+.614,-15.601,-15.541,.108,.842)
        P('tile' if j!=2 else 'blue',x+.039,x+.575,-15.549,-15.522,.151,.8)
    # Keep one continuous front edge, split the top only for baked light.
    P('felt',-4.998,-3.371,-16.292,-15.494,.993,.995)
    nx,ny=(10,5) if far else (38,19)
    for i in range(nx):
        for j in range(ny):
            face('felt',[(-4.998+1.627*(i+s)/nx,-16.292+.798*(j+t)/ny,.998)
                         for s,t in ((0,0),(1,0),(1,1),(0,1))])
    # A seconds regulator mounted on the back panel. Dial and moving
    # mesh share the axis (-4.994, 2.046, -17.981) in Unity.
    x=-4.994
    P('teak',-5.697,-4.374,-18.794,-18.327,.031,2.848)
    P('edge',x-.479,x+.479,-18.336,-18.176,.67,2.556)
    P('cedar',x-.42,x+.42,-18.198,-18.148,.72,2.501)
    P('well',x-.316,x+.316,-18.169,-18.124,.821,1.765)
    for a,w in ((.682,.489),(.776,.441),(1.584,.482),(2.486,.504),(2.578,.419),(2.666,.294)):
        P('teak',x-w,x+w,-18.304,-18.011,a,a+.082)
        P('brass',x-w,x+w,-18.013,-17.993,a+.014,a+.026)
    rod('brass',(x,-18.056,1.635),(x,-18.056,1.091),.018,8)
    rod('brass',(x,-18.096,1.086),(x,-18.02,1.086),.146,18)
    dial('cedar',x,-18.013,1.086,.121)
    rod('edge',(x,-18.169,2.046),(x,-18.076,2.046),.467,32)
    rod('brass',(x,-18.091,2.046),(x,-18.025,2.046),.429,32)
    dial('black',x,-18.019,2.046,.404,40)
    dial('paper',x,-18.012,2.046,.388,40)
    marks(x,-18.003,2.046,.381)
    if not far:
        for i in range(60):
            if i%5:strip('oxide',x,-18.004,2.046,i*pi/30,.351,.369,.0025)
    rod('brass',(x,-18.019,2.046),(x,-17.951,2.046),.022)
    # Shallow service drawers, ticker envelopes and brown paper bundles.
    P('edge',-4.292,-2.322,-18.786,-18.331,.042,2.669)
    for j in range(6):
        u=-4.238+.31*j
        for k in range(4):
            z=1.242+.198*k
            v=-18.264 if (j,k)!=(3,2) else -18.132
            P('cedar' if (j+k)%4 else 'teak',u,u+.293,-18.403,v,z,z+.182)
            pull(u+.15,v,z+.104)
        for k in range(3):
            if j==2 and k==0:continue
            a=u+k*.09
            P(('linen','oxide','leather','paper')[(j*3+k)%4],a,a+.077,-18.399,-18.226,2.12,2.427+.113*sin(j+k))
    for h in (.996,2.061,2.63):
        P('teak',-4.314,-2.277,-18.421,-18.074,h,h+.068)

    # Brass and green task lamp with a counterbalanced elbow.
    lx,ly=-3.586,-16.098
    rod('black',(lx,ly,.998),(lx,ly,1.042),.126,18)
    rod('brass',(lx,ly,1.039),(lx,ly,1.093),.074,14)
    for bias in (-.024,.024):
        rod('navy',(lx+bias,ly,1.057),(-3.47+bias,-16.237,1.546),.013)
        rod('blue',(-3.47+bias,-16.237,1.546),(-4.147+bias,-15.962,1.605),.014)
    for a,b,z in ((lx,ly,1.089),(-3.47,-16.237,1.546),(-4.147,-15.962,1.605)):
        rod('brass',(a,b-.036,z),(a,b+.036,z),.037,12)
    rod('navy',(-4.147,-15.962,1.627),(-4.147,-15.962,1.585),.049,14)
    def bell(t,z,r):
        return (-4.147+r*cos(t),-15.962+r*sin(t),z)
    for i in range(24):
        a,b=i*pi/12,(i+1)*pi/12
        face('jade',[bell(a,1.491,.193),bell(b,1.491,.193),bell(b,1.598,.065),bell(a,1.598,.065)])
        face('brass',[bell(a,1.47,.196),bell(b,1.47,.196),bell(b,1.495,.196),bell(a,1.495,.196)])
    rod('paper',(-4.147,-15.962,1.467),(-4.147,-15.962,1.598),.064,16)
    # Glazed case of leather straps, two brass pegs above each register.
    P('teak',-3.341,-2.688,-16.201,-15.691,.99,2.483)
    P('navy',-3.304,-2.722,-15.71,-15.659,1.056,2.433)
    for j in range(4):
        u=-3.224+j*.137
        for k in range(3):
            h=1.11+k*.447
            m=('oxide','cedar','leather','black')[(k*2+j)%4]
            P(m,u-.032,u+.032,-15.671,-15.623,h,h+.323)
            P('brass',u-.041,u+.041,-15.635,-15.609,h+.263,h+.31)
            P(m,u-.029,u+.029,-15.614,-15.605,h+.274,h+.301)
            if not far:
                for i in range(5):dial('black',u,-15.613,h+.037+i*.027,.005,6)
    # One hinged movement cradle. Brass plate, exposed train and key.
    P('teak',-5.218,-4.782,-16.192,-15.683,.993,1.038)
    P('well',-5.114,-4.873,-16.081,-15.829,1.038,1.106)
    u=-4.998
    rod('edge',(u,-16.048,1.207),(u,-15.894,1.207),.171,32)
    rod('brass',(u,-15.956,1.207),(u,-15.888,1.207),.162,32)
    dial('edge',u,-15.882,1.207,.151,32)
    dial('oxide',u,-15.877,1.207,.137,28)
    for dx,dz,r in ((-.044,.031,.071),(.048,-.026,.052),(.041,.063,.031),(-.049,-.067,.026)):
        x,z=u+dx,1.207+dz
        dial('brass',x,-15.871,z,r,20)
        dial('edge',x,-15.868,z,r*.806,18)
        for k in range(6):
            strip('brass',x,-15.864,z,k*pi/3,0,r*.91,.005)
        if not far:
            for k in range(21):strip('brass',x,-15.87,z,k*2*pi/21,r*.947,r*1.089,.0028)
        dial('zinc',x,-15.86,z,r*.275,12)
    for a in (0,2.09,4.19):
        x,z=u+.145*cos(a),1.207+.145*sin(a)
        rod('zinc',(x,-15.886,z),(x,-15.824,z),.008)
        dial('black',x,-15.821,z,.003,6)
    # The teller writes out a single duplicate receipt. The carbon copy
    # is just visible at the edge. Top page sits askew and bends up.
    P('leather',-4.876,-4.596,-15.813,-15.571,.998,1.016)
    P('linen',-4.868,-4.604,-15.805,-15.578,1.016,1.037)
    P('blue',-4.863,-4.607,-15.803,-15.58,1.037,1.039)
    def slip(m,x,y,w,h,d=.0):
        face(m,[(-4.843+a-.127*b,-15.822+b+.127*a,1.041+d+.034*b)
                for a,b in ((x,y),(x+w,y),(x+w,y+h),(x,y+h))])
    slip('paper',0,0,.252,.215)
    slip('red',.056,.173,.129,.013,.001)
    for j in range(5):
        slip('blue',.014,.029+.032*j,.222,.002,.0018)
        if not far:
            for i in range(4):
                slip('black',.034+.044*i,.036+.032*j,.017+.009*sin(i*7+j),.004,.0023)
    for i in range(3):
        slip('blue',.014+.111*i,.029,.002,.128,.001)
    slip('red',.172,.019,.046,.036,.003)
    slip('paper',.177,.023,.036,.027,.0035)
    # Two service watches on a dark green felt pad, one with its back
    # removed. Strap holes, spring bars and buckles follow the strap.
    for i in range(2):
        x,y=-4.394+.15*i,-15.739-.026*i
        a=.11 if i else -.228
        def plan(u,v,z):
            return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),z)
        for s in (-1,1):
            g.edge('leather' if i==0 else 'black',plan(0,.021*s,0)[:2],plan(0,.151*s,0)[:2],.034,.999,1.006)
            rod('zinc',plan(-.022,.032*s,1.007),plan(.022,.032*s,1.007),.004,6)
        rod('zinc',plan(0,0,.999),plan(0,0,1.018),.038,20)
        rod('brass',plan(0,0,1.018),plan(0,0,1.022),.036,20)
        rod('paper' if not i else 'oxide',plan(0,0,1.022),plan(0,0,1.024),.032,20)
        if not far:
            for k in range(4):
                rod('oxide',plan(0,.068+.018*k,1.006),plan(0,.068+.018*k,1.007),.003,6)
            for s in (-1,1):
                rod('brass',plan(s*.02,-.106,1.009),plan(s*.02,-.149,1.009),.003,5)
                rod('brass',plan(-.02,-.127+s*.022,1.009),plan(.02,-.127+s*.022,1.009),.003,5)
        for j in range(8 if i else 12):
            t=pi*j/4 if i else pi*j/6
            rod('brass' if i else 'black',plan(.022*cos(t),.022*sin(t),1.024),
                plan(.03*cos(t),.03*sin(t),1.024),.0019,5)
    # Hand tools in use, caps on the side near the small parts tin.
    for i,(x,y,dx,dy) in enumerate(((-4.081,-15.909,.112,.239),(-3.89,-15.843,-.037,.231),
                                    (-3.83,-15.843,-.021,.237),(-3.751,-15.851,.004,.245))):
        def point(t):return (x+dx*t,y+dy*t,1.012)
        rod('zinc',point(0),point(1),.006,6)
        rod('black' if i!=3 else 'red',point(.226),point(.746),.013,8)
        rod('brass',point(.211),point(.298),.015,8)
        rod('zinc',point(.734),point(.78),.013,8)
    for x,y in ((-4.348,-16.046),(-3.61,-15.644)):
        rod('black',(x,y,.998),(x,y,1.021),.05,16)
        rod('black',(x,y,1.019),(x,y,1.078),.038,16)
        rod('brass',(x,y,1.076),(x,y,1.084),.043,16)
        rod('glass',(x,y,1.083),(x,y,1.086),.034,16)
    rod('zinc',(-4.594,-16.094,.998),(-4.594,-16.094,1.05),.102,20)
    rod('oxide',(-4.594,-16.094,1.05),(-4.594,-16.094,1.056),.094,20)
    for i in range(7):
        x=-4.587+.053*sin(i*2.428)
        y=-16.093+.051*cos(i*1.429)
        rod('brass',(x,y,1.057),(x,y,1.064),.015,6)
    # A round, low stool inside the shop.
    rod('leather',(-4.276,-16.942,.573),(-4.276,-16.942,.657),.256,18)
    for i in range(4):
        a=i*pi/2
        rod('edge',(-4.276+.206*sin(a),-16.942+.206*cos(a),.039),
            (-4.276+.124*sin(a),-16.942+.124*cos(a),.582),.031)
    vs,fs,keys=[],[],[]
    for name in list(g.parts):
        if not name.startswith('Bench_'):continue
        points,polys=g.parts.pop(name)
        start=len(vs)
        vs.extend(points)
        fs.extend(tuple(j+start for j in p) for p in polys)
        keys.extend([name.split('_')[1]]*len(polys))
    g.ZONE=previous
    assert max(y for x,y,z in vs if z<2.35)<-15.35
    assert min(z for x,y,z in vs if y>-15.35)>2.38
    assert min(z for x,y,z in vs if y>-14.81)>2.4
    assert max(y for x,y,z in vs)<-14.19  # pavement edge at -14.0
    bvh=BVHTree.FromPolygons(vs,fs)
    # All service points behind the existing collision plane. The clock
    # has to be readable from both the crossing and the near-side counter.
    from mathutils import Vector
    for eye in ((-3.32,-14.56,1.632),(-3.32,-4.23,1.632),(-4.14,-14.56,1.632)):
        for x,z in ((-4.994,2.046),(-5.275,2.046),(-4.713,2.046),(-4.994,2.358)):
            ray=Vector((x,-17.951,z))-Vector(eye)
            assert bvh.ray_cast(eye,ray.normalized(),ray.length-.01)[0] is None,(eye,x,z)
    for s,eye in ((1,(4.82,-14.91,1.632)),(-1,(-8.08,-14.51,1.632))):
        ray=Vector((px+.131*s,py,pz))-Vector(eye)
        assert not bvh.ray_cast(eye,ray.normalized(),ray.length-.037)[0]
    mesh=bpy.data.meshes.new('Watch_Wood')
    mesh.from_pydata(vs,[],fs)
    assert not mesh.validate(verbose=True)
    mesh.update()
    assert min(f.area for f in mesh.polygons)>1e-7
    contact_colours(bvh,keys,paints,'Bench')(mesh)
    # Warm pool on the bench from the fixed shade, plus daylight on
    # the top of the clock case. No real-time local light or shadow map.
    color=mesh.color_attributes['Bench'].data
    for face_,key in zip(mesh.polygons,keys):
        for loop in face_.loop_indices:
            x,y,z=mesh.vertices[mesh.loops[loop].vertex_index].co
            dx,dy=x+4.109,y+15.876
            energy=max(0,1-1.86*dx*dx-3.2*dy*dy-4.81*(z-1.08)**2)**2
            back=max(0,1-(x+4.88)**2*.231-(z-2.031)**2*.26-(y+18.25)**2*.69)
            glow=.48+.25*cos(83*x+2*sin(y*7)) if key in ('teak','cedar') else .55
            boost=.92+.226*glow+.614*back
            r,g_,b,w=color[loop].color
            color[loop].color=(r*(boost+2.341*energy),g_*(boost+1.571*energy),b*(boost+.774*energy),w)
    mesh.materials.append(material)
    obj=bpy.data.objects.new(mesh.name,mesh)
    bpy.context.scene.collection.objects.link(obj)
