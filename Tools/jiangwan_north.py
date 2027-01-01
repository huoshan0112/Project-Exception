"""The north stop, three alterations to a 4.14 m row of shop houses.
Metres, +Y faces out towards the crossing. Non-playable upper floors.
Keep the street opening below each beam, the party walls and the bus
envelope independent. One vertex-painted render section per LOD.
"""
from math import sin,cos,pi
import bpy
from mathutils.bvhtree import BVHTree
import jiangwan_ferry as g
from jiangwan_daylight import contact_colours

pigments={
    'crust':('cd7131',.614),'yolk':('ffd355',.42),'honey':('ed9b37',.56),
    'print':('eee5cb',.771),'eaves':('c6ad82',.662),'caramel':('853713',.574),
    'lime':('ecd2a2',.782),'wash':('feedd2',.797),'cement':('ac9c87',.787),
    'tile':('88beb1',.655),'red':('b96545',.881),'kiln':('733d32',.88),
    'glass':('566970',.213),'glint':('92aeb1',.218),'shade':('243538',.46),
    'iron':('2f423e',.49),'green':('26695b',.5),'wood':('703f28',.55),
    'sand':('ecbb77',.603),'zinc':('837f70',.429),'steel':('a2a39c',.32),
    'slate':('536074',.577),'cotton':('eee5cb',.771),'apron':('bd5738',.638),
    'leaf':('607930',.456),'chive':('95a848',.52),'pot':('ae5936',.689),
    'jade':('407e73',.655),'rust':('a15339',.561),'amber':('b78a5b',.219),
    'plum':('763c45',.551),'denim':('477d9b',.678)
}
P=g.box


def build(material,far):
    # Retain the flanking buildings, but bake their window pigments as
    # well. A plain opaque mesh has no roughness channel and reads as
    # brick in the house shader. Limit the change to the new street pair.
    for key,colour in (('Ink','shade'),('WarmPane','glint')):
        part=bpy.data.objects.get('StreetBackdrop_'+key)
        if part:
            tint=part.data.color_attributes.new(name='Glass',type='BYTE_COLOR',domain='CORNER')
            rgb,_=pigments[colour]
            rgba=tuple((int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4))+(.219,)
            for item in tint.data:item.color=rgba
    old=g.ZONE
    g.ZONE='Homes'
    def rod(m,a,b,r=.018,n=7):
        g.bar(m,a,b,r,min(n,5) if far and r<.07 else n)
    def quad(m,a,b,c,d):
        g.put('Homes_'+m,[a,b,c,d],[(0,1,2,3)])
    def frame(x,y,b,w,h,m,n,glazing='glass',open_leaf=-1):
        # Each reveal is deep enough for the hinged leaf to clear the sill.
        u=x-w/2
        P('shade',u,u+w,y-.129,y,b,b+h)
        for k in range(n):
            l=u+w*k/n
            r=u+w*(k+1)/n
            P(m,l,l+.046,y,y+.089,b,b+h)
            P('glint' if k%3==1 else glazing,l+.045,r-.004,y,y+.028,b+h-.416,b+h-.046)
            if k==open_leaf:
                for j in range(8):
                    z=b+.125+j*(h-.648)/8
                    P('wood',l+.063,r-.018,y+.029,y+.063,z,z+.082)
            else:
                P(glazing,l+.047,r-.008,y,y+.018,b+.04,b+h-.454)
        P(m,u+w-.025,u+w+.028,y,y+.087,b,b+h)
        for z in (b,b+h-.457,b+h-.053):
            P(m,u,u+w,y+.019,y+.093,z,z+.054)
    def herb(x,y,z,size,seed):
        rod('pot',(x,y,z),(x,y,z+.201*size),.151*size,9)
        rod('rust',(x,y,z+.159*size),(x,y,z+.206*size),.166*size,9)
        for i in range(8 if far else 15):
            t=2.4*i+seed
            a=.099+(i%5)*.052
            h=.27+.038*(i%6)
            def tip(d,w,k):
                return (x+(cos(t)*a*d-sin(t)*w)*size,y+(sin(t)*a*d+cos(t)*w)*size,z+k*size)
            ps=[tip(0,0,.184),tip(.68,.048,h+.131),tip(1,0,h),tip(.68,-.048,h+.131)]
            g.put('Homes_'+('leaf' if i%3 else 'chive'),ps+ps,[(0,1,2),(0,2,3),(6,5,4),(7,6,4)])
    def pipe(x,y,b,t):
        rod('zinc',(x,y,b),(x,y,t),.042)
        for i in range(int((t-b)/2)+1):
            h=b+.32+i*1.97
            if h<t:
                rod('iron',(x,y,h),(x,y,h+.043),.054)
                P('iron',x-.035,x+.035,y-.34,y,h,h+.035)
    def line(x,y,z,w):
        # A sagging pole, two cotton cloths and a long indigo apron.
        def point(u,d=0):
            return (x+u,y+.058*sin(6*u)+.034*sin(2.9*u+d*6),
                    z-.062*sin(u*pi/w)-d)
        for u in (0,w):
            rod('iron',(x+u,y-.99,z+.043),point(u),.022)
        for i in range(14):rod('steel',point(i*w/14),point((i+1)*w/14),.012,5)
        for u,v,h,m in ((.088,.343,.62,'cotton'),(.541,.61,.919,'denim'),(1.481,.492,.508,'apron')):
            for j in range(6):
                a=u+v*j/6
                b=a+v/6
                for d,e,key in ((0,h-.047,m),(h-.047,h,'sand' if m!='cotton' else 'slate')):
                    ps=(point(a,d),point(b,d),point(b,e),point(a,e))
                    quad(key,*ps)
                    quad(key,*reversed(ps))
            for t in (u+.024,u+v-.024):
                a,b,c=point(t)
                rod('sand',(a,b-.012,c+.043),(a,b+.03,c-.049),.016,5)
    def fan(x,y,b):
        P('cement',x-.444,x+.444,y-.318,y,b,b+.517)
        P('wash',x-.471,x+.47,y-.302,y+.011,b+.493,b+.559)
        rod('shade',(x-.129,y,b+.261),(x-.129,y+.027,b+.261),.208,18)
        for j in range(7):
            h=b+.112+j*.048
            P('steel',x-.324,x+.068,y+.026,y+.039,h,h+.016)
        for dx in (-.318,.325):
            P('iron',x+dx,x+dx+.044,y-.489,y+.02,b-.032,b)
            rod('iron',(x+dx,y-.45,b-.253),(x+dx,y,b-.023))
        rod('steel',(x+.441,y-.122,b+.272),(x+.499,y-.122,b-.314),.023)
        rod('steel',(x+.499,y-.122,b-.314),(x+.565,y-.816,b-.342),.023)

    # The grocer extended a concrete wash balcony into a glazed kitchen.
    # A screen protects its gas bottles. The top floor stays open to dry
    # clothes and the undersides of the terrazzo slabs remain visible.
    P('tile',-2.068,2.068,-21.116,-16.817,2.969,9.466)
    P('cement',-2.069,2.069,-16.943,-15.888,2.964,3.677)
    for side in (-1,1):
        x=side*1.961
        P('tile',x-.105,x+.105,-16.924,-15.911,3.55,9.461)
        P('wash',x-.134,x+.134,-15.94,-15.819,3.567,9.453)
    for b,y in ((3.62,-14.809),(6.384,-14.821),(9.315,-15.194)):
        P('cement',-2.061,2.061,-17.03,y,b,b+.14)
        P('wash',-2.066,2.066,y-.036,y+.173,b+.061,b+.191)
    # Kitchen projected on steel brackets, with one end of the sash open.
    P('jade',-1.942,1.956,-15.201,-14.963,3.779,4.526)
    P('wash',-1.973,1.979,-15.227,-14.932,4.497,4.576)
    for x in (-1.939,.94,1.906):
        P('green',x-.052,x+.052,-15.188,-14.946,4.552,6.414)
    for x in (-1.903,1.854):
        P('tile',x-.047,x+.047,-16.041,-15.043,3.732,6.385)
    frame(-.492,-15.176,4.557,2.781,1.841,'green',5,'glass',3)
    for i in range(10):
        h=4.623+i*.174
        P('tile',.999,1.858,-15.144,-14.982,h,h+.079)
    pipe(1.804,-14.876,3.812,6.36)
    for i in range(3):herb(-1.487+i*.493,-14.859,4.575,.784+.16*i,i)
    frame(.107,-16.792,6.572,3.351,2.46,'wood',4,'amber',1)
    P('tile',-1.946,1.967,-15.17,-14.991,6.561,7.041)
    for k in range(17):
        u=-1.881+.232*k
        rod('iron',(u,-15.038,7.009),(u,-15.038,7.579),.017)
    P('iron',-1.969,1.951,-15.082,-14.998,7.579,7.631)
    for x in (-1.891,1.892):
        P('tile',x-.073,x+.073,-15.981,-14.947,6.53,7.599)
        rod('green',(x,-15.032,7.594),(x,-15.032,9.33),.047)
    line(-1.735,-15.242,8.588,2.773)
    herb(1.307,-15.31,6.568,2.143,7)
    P('tile',-2.017,2.009,-15.912,-15.721,9.453,9.792)
    P('wash',-2.048,2.05,-15.952,-15.69,9.792,9.866)
    P('cement',-.152,1.856,-19.825,-17.697,9.447,10.783)
    P('zinc',-.227,1.927,-19.895,-17.542,10.783,10.894)
    fan(.934,-15.614,9.891)

    # Clockmaker's rooms. An open loggia with a bellied concrete slab,
    # steel handrail and two original timber shutters. The floor above
    # was enclosed later, keeping the splayed corners of the old parapet.
    P('lime',-6.207,-2.071,-21.116,-17.043,2.948,12.379)
    P('cement',-6.207,-2.071,-17.081,-15.914,2.951,3.677)
    for x in (-6.021,-2.262):
        P('lime',x-.186,x+.186,-17.141,-15.848,3.674,12.424)
        P('wash',x-.155,x+.153,-15.971,-15.678,3.663,10.037)
        P('sand',x-.043,x+.043,-15.701,-15.634,4.213,9.878)
    def bow(r):
        return [(-6.162,-17.311),(-2.129,-17.311),(-2.129,-15.412)]+[
            (-4.145+2.016*cos(i*pi/18),-15.412+r*sin(i*pi/18)) for i in range(1,19)]
    for b in (3.658,6.938):
        g.loft('eaves',bow(.924),b,b+.148)
        g.loft('wash',bow(.981),b+.093,b+.173)
        g.loft('cement',bow(.929),b+.176,b+.21)
    frame(-4.134,-17.017,3.869,2.969,2.736,'wood',4,'amber',1)
    for x,s in ((-5.624,1),(-2.64,-1)):
        for j in range(2):
            y=-16.877+j*.619
            a=(x,y)
            b=(x+s*.142,y+.621)
            g.edge('green',a,b,.077,3.96,6.175)
            for k in range(12):
                g.edge('jade',(a[0]+.011*s,a[1]+.057),(b[0],b[1]-.051),.108,4.111+k*.161,4.157+k*.161)
            x+=s*.142
    def rail(i,z):
        a=pi*i/24
        return (-4.14+1.843*cos(a),-15.493+.793*sin(a),z)
    for i in range(24):
        for z in (4.017,4.625,4.791):
            rod('iron',rail(i,z),rail(i+1,z),.031 if z>4.7 else .016)
        rod('iron',rail(i,3.847),rail(i,4.801),.024 if i%4==0 else .013)
        if i%4==2:
            pts=[rail(i-1,4.321),rail(i,4.599),rail(i+1,4.321),rail(i,4.041)]
            for a,b in zip(pts,pts[1:]+pts[:1]):rod('rust',a,b,.016)
    for x in (-5.989,-2.292):P('iron',x-.022,x+.022,-15.848,-15.444,4.761,4.81)
    for i,x in enumerate((-5.434,-5.061,-3.407,-3.041)):
        herb(x,-15.364+.237*sin(i),3.868,1.031+.446*(i%3),i)
    # Linen rush blind on one side, tied off half way up.
    rod('wood',(-5.77,-15.615,6.798),(-4.284,-15.615,6.798),.038)
    for j in range(12):
        h=5.542+j*.102
        P('sand',-5.732,-4.35,-15.617,-15.575,h,h+.088)
    rod('wood',(-5.746,-15.58,5.551),(-4.297,-15.58,5.551),.069)
    for x in (-5.56,-4.522):rod('wood',(x,-15.548,5.487),(x,-15.548,6.8),.009)
    # One continuous 1930s bay. Small panes carry a skewed horizon.
    points=[(-6.005,-15.906),(-5.825,-15.116),(-5.117,-14.758),(-4.136,-14.676),
            (-3.132,-14.758),(-2.469,-15.116),(-2.266,-15.93)]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        g.edge('lime',a,b,.211,7.132,7.938)
        g.edge('wash',a,b,.265,7.84,7.944)
        g.edge('green',a,b,.158,7.955,9.866)
        for j in range(2):
            p,q=[(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f) for f in (.054+j*.5,.458+j*.5)]
            g.edge('glass' if (i+j)%3 else 'glint',p,q,.176,8.018,9.326)
            g.edge('amber',p,q,.174,9.383,9.788)
        P('wash',a[0]-.069,a[0]+.069,a[1]-.128,a[1]+.116,7.14,9.873)
    g.loft('lime',bow(.906),9.828,9.997)
    g.loft('wash',bow(.984),9.921,10.021)
    # A recessed roof store leaves part of the flat roof open.
    P('lime',-6.171,-2.112,-17.156,-16.72,10,12.371)
    frame(-4.103,-16.681,10.157,2.683,1.972,'green',4,'glass',0)
    P('lime',-6.179,-2.083,-15.771,-15.558,9.973,10.593)
    for i in range(7):
        u=-5.922+i*.508
        P('wash',u-.087,u+.087,-15.723,-15.486,10.563,10.982)
    P('wash',-6.17,-2.091,-15.829,-15.416,10.932,11.036)
    P('wash',-6.2,-2.081,-19.521,-15.315,12.242,12.477)
    P('lime',-5.92,-2.312,-17.167,-15.65,12.451,12.926)
    P('wash',-5.354,-2.891,-17.109,-15.577,12.914,13.157)
    for i in range(3):
        P('rust',-4.379+.207*i,-4.281+.207*i,-15.589,-15.5,12.524,13.089)
    pipe(-6.094,-15.54,.038,12.342)

    # The old bakery. Thick piers span two windows under genuine segmental
    # brick heads. A single run of lintels and flue ties the floors together.
    P('kiln',-10.346,-6.212,-21.117,-16.501,3.657,13.343)
    for k,z in enumerate((3.728,6.983,10.108)):
        P('cement',-10.334,-6.222,-16.521,-15.605,z-.105,z+.068)
        P('wash',-10.33,-6.229,-15.693,-15.516,z+.011,z+.108)
        P('red',-10.323,-6.228,-16.679,-15.755,z+.104,z+.761)
        for x,w in ((-10.171,.339),(-8.274,.447),(-6.383,.331)):
            P('red',x-w*.5,x+w*.5,-16.563,-15.701,z+.703,z+3.09)
            P('lime',x-w*.5-.053,x+w*.5+.053,-16.415,-15.638,z+2.031,z+2.157)
        for j,x in enumerate((-9.174,-7.363)):
            # The abutment and inner jambs conceal the square frame corners.
            frame(x,-16.409,z+.635,1.479,2.067,'wood',3,'amber' if k+j==1 else 'glass')
            P('lime',x-.783,x+.789,-16.458,-15.433,z+.685,z+.799)
            for s in (-1,1):
                a=x+.693*s
                P('red',a-.107,a+.107,-16.493,-15.704,z+.786,z+2.114)
            for i in range(12):
                a,b=i*pi/12,(i+1)*pi/12
                def wedge(t,r,y):
                    return (x+r*cos(t),y,z+2.114+.795*r*sin(t))
                for y,depth,r,finish in ((-15.73,.798,.653,'red'),(-15.631,.113,.628,'rust')):
                    p,q=wedge(a,r,y),wedge(b,r,y)
                    u,v=wedge(a,r,y-depth),wedge(b,r,y-depth)
                    E,F=((pt[0],y,z+3.115) if finish=='red' else wedge(t,.799,y)
                         for pt,t in ((p,a),(q,b)))
                    quad(finish,q,F,E,p)
                    quad('kiln',u,v,q,p)
                if i%3==0:
                    quad('lime',wedge(a+.021,.644,-15.622),wedge(a+.021,.803,-15.622),
                         wedge(a-.021,.803,-15.622),wedge(a-.021,.644,-15.622))
            P('wash',x-.107,x+.107,-15.827,-15.565,z+2.559,z+2.831)
            if k==0:
                # Shallow metal guard across a real window ledge.
                for n in range(7):
                    t=x-.59+n*.191
                    rod('iron',(t,-15.573,z+.786),(t,-15.573,z+1.27),.015)
                P('iron',x-.715,x+.715,-15.617,-15.517,z+1.242,z+1.291)
        P('red',-10.312,-6.229,-16.565,-15.774,z+2.812,z+3.192)
    P('lime',-10.331,-6.232,-16.648,-15.445,13.235,13.412)
    P('red',-10.291,-6.278,-16.012,-15.729,13.408,13.934)
    P('cement',-10.329,-6.241,-16.037,-15.671,13.922,14.029)
    P('kiln',-9.928,-9.202,-17.78,-17.131,13.314,15.363)
    P('lime',-10.008,-9.119,-17.854,-17.055,15.234,15.397)
    pipe(-10.192,-15.394,.055,13.591)

    # The bakery keeps its shopfront beam. Two early racks are now empty
    # in the back. Bread comes out at left and is wrapped on the right.
    P('cotton',-10.346,-6.211,-19.73,-15.687,2.923,3.627)
    P('jade',-10.33,-6.22,-19.803,-15.698,.019,.053)
    P('wash',-10.323,-6.229,-19.755,-19.633,.05,2.948)
    for x in (-10.332,-6.438):
        P('red',x,x+.216,-19.714,-15.613,.013,2.951)
        P('wood',x-.009,x+.226,-15.683,-15.514,.048,2.871)
        for z in (.816,2.113):
            P('sand',x-.017,x+.235,-15.761,-15.489,z,z+.039)
    # Ventilating transom, older rolling shutter and enamel ticket.
    P('wood',-10.206,-6.364,-15.877,-15.665,2.551,2.929)
    for i in range(16):
        u=-10.112+.226*i
        P('amber' if i%3 else 'glass',u,u+.189,-15.71,-15.63,2.588,2.87)
    for i in range(4):
        h=2.681+i*.041
        P('steel',-10.125,-6.409,-15.646,-15.581,h,h+.033)
    P('sand',-9.966,-8.651,-15.706,-15.579,2.192,2.497)
    P('plum',-9.939,-8.686,-15.588,-15.56,2.217,2.471)
    for x in (-9.883,-8.715):
        rod('iron',(x,-15.643,2.486),(x,-15.661,2.657),.009)
    # The old oven door uses a sprung tubular handle. No realtime fire.
    P('iron',-9.788,-8.207,-19.552,-18.484,.052,2.282)
    for k in range(3):
        h=.271+.557*k
        P('steel',-9.742,-8.251,-18.525,-18.434,h,h+.532)
        P('shade',-9.681,-8.496,-18.441,-18.418,h+.088,h+.386)
        P('amber',-9.612,-8.557,-18.431,-18.409,h+.172,h+.34)
        for j in range(5):
            x=-9.529+j*.21
            rod('sand',(x,-18.415,h+.215),(x,-18.398,h+.215),.068,8)
        for x in (-9.437,-8.758):
            rod('wood',(x,-18.442,h+.439),(x,-18.291,h+.439),.028)
        rod('wood',(-9.512,-18.295,h+.438),(-8.656,-18.295,h+.438),.032)
        for j in range(2):
            rod('iron',(-8.369,-18.438,h+.16+.222*j),(-8.369,-18.371,h+.16+.222*j),.058)
    P('zinc',-9.928,-8.132,-19.569,-18.322,2.273,2.449)
    P('iron',-9.157,-8.701,-19.37,-18.761,2.443,2.989)
    for x in (-7.989,-6.876):
        for y in (-18.328,-19.162):
            P('zinc',x,x+.052,y,y+.054,.049,2.416)
    for j in range(7):
        h=.328+.321*j
        P('zinc',-8,-6.812,-19.171,-18.226,h,h+.044)
        if j in (2,4):continue
        for k in range(4):
            a=-7.929+k*.261
            P('sand',a,a+.231,-19.043,-18.357,h+.053,h+.146)
            P('rust',a,a+.231,-19.043,-18.358,h+.132,h+.166)
    # Rosewood doors, stone toe and brass seal below a black stone top.
    P('cement',-10.132,-6.412,-16.432,-15.611,.007,.124)
    P('wood',-10.115,-6.446,-16.413,-15.563,.121,.817)
    P('shade',-10.159,-6.429,-16.452,-15.466,.792,.849)
    for j in range(5):
        x=-9.759+.737*j
        P('plum',x-.337,x+.337,-15.583,-15.524,.171,.746)
        P('wood',x-.307,x+.307,-15.552,-15.514,.209,.697)
        rod('sand',(x,-15.538,.461),(x,-15.503,.461),.176,8)
        rod('plum',(x,-15.521,.461),(x,-15.493,.461),.157,8)
        for k in range(5):
            a=k*.4*pi
            u,z=x+.067*sin(a),.461+.067*cos(a)
            rod('sand',(u,-15.511,z),(u,-15.487,z),.042,6)
    def pastry(x,y,b,kind,seed):
        # Outside-to-centre lathe profiles. The tarts have a crimped rim
        # above their custard. The little savoury cakes are flat and uneven.
        rim=('crust','honey','caramel','crust')[seed%4]
        if kind==2:
            rings=[(.033,0,'sand'),(.052,.029,'honey'),(.053,.036,rim),(.042,.036,'crust'),(.036,.029,'yolk')]
        elif kind==1:
            rings=[(.04,0,'crust'),(.052,.014,rim),(.046,.021,'caramel'),(.027,.025,'honey')]
        elif kind==0:
            rings=[(.039,0,'sand'),(.051,.023,'crust'),(.042,.041,'honey'),(.026,.048,rim)]
        else:
            rings=[(.042,0,'cotton'),(.063,.024,'cotton'),(.06,.047,'cotton'),(.041,.071,'cotton'),(.016,.079,'sand')]
        n=8 if far else (20 if kind==2 else 12)
        scale=.943+.072*sin(seed*1.938)
        def ring(r,h):
            out=[]
            for i in range(n):
                t=i*2*pi/n
                a=t+seed
                rr=r*scale*(1+.055*sin(5*t+seed)+(.057*(-1)**i if kind==2 else .019*cos(3*a)))
                out.append((x+rr*cos(a),y+rr*sin(a),b+h*(1+.061*cos(6*t+seed))))
            return out
        p=ring(*rings[0][:2])
        if not far and kind!=3:
            # A narrow contact band imprinted on the baking paper. Fade to
            # the sheet colour at the edge, with the same fixed lamp falloff.
            r=rings[0][0]
            q=ring(r+.014,.0009)
            f=ring(r-.003,.0009)
            g.put('Homes_print',q+f,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
        for r,h,m in rings[1:]:
            q=ring(r,h)
            g.put('Homes_'+m,p+q,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
            p=q
        g.put('Homes_'+rings[-1][2],p+[(x,y,b+rings[-1][1]+.002)],[(i,(i+1)%n,n) for i in range(n)])
        if far or kind==3:return
        # Flecks of toasted sesame, egg wash or caramelised custard.
        for j in range(3 if kind!=1 else 6):
            a=seed+j*2.4
            r=.008+.003*j
            z=b+rings[-1][1]+.0027
            cx,cy=x+r*cos(a),y+r*sin(a)
            u,v=.005*cos(a),.005*sin(a)
            quad('caramel' if kind==2 else 'cotton',
                 (cx-u,cy-v,z),(cx+v*.6,cy-u*.6,z),(cx+u,cy+v,z),(cx-v*.6,cy+u*.6,z))

    def ticket(x,y,h,digit):
        # Embossed digit strokes share the opaque mesh. No per-card fonts or canvases.
        P('plum',x-.069,x+.069,y-.022,y,h-.01,h+.057)
        P('cotton',x-.065,x+.065,y,y+.003,h-.006,h+.053)
        if far:return
        def stroke(x0,z0,x1,z1):
            quad('plum',(x-x0,y+.004,h+z0),(x-x1,y+.004,h+z0),
                 (x-x1,y+.004,h+z1),(x-x0,y+.004,h+z1))
        for dx,d in ((-.048,digit),(.004,0),(.031,0)):
            for code in {0:'abcefg',2:'acdeg',3:'acdfg',5:'abdfg',6:'abdefg',8:'abcdefg'}[d]:
                if code in 'adg':
                    dz={'a':.037,'d':.022,'g':.007}[code]
                    stroke(dx,dz,dx+.021,dz+.004)
                else:
                    u=dx+(.017 if code in 'cf' else 0)
                    v=.024 if code in 'bc' else .009
                    stroke(u,v,u+.004,v+.014)
        stroke(-.016,.007,-.01,.013)

    # Front and rear stiles of the glazed case, leaving a wrapping shelf.
    for x in (-8.565,-7.591,-6.594):
        for y in (-16.08,-15.491):
            P('iron',x-.021,x+.021,y-.022,y+.024,.843,1.754)
        P('zinc',x-.015,x+.015,-16.128,-15.458,1.559,1.597)
    P('sand',-8.595,-6.57,-15.583,-15.472,1.589,1.772)
    P('plum',-8.57,-6.598,-15.58,-15.466,1.607,1.753)
    P('wood',-8.599,-6.57,-16.16,-15.473,1.756,1.792)
    for j in range(3):
        h=.864+j*.231
        P('zinc',-8.547,-6.612,-16.091,-15.523,h,h+.026)
        P('sand',-8.57,-6.599,-15.567,-15.511,h-.026,h+.013)
        for k in range(3):
            u=-8.535+k*.632
            P('wood',u,u+.624,-16.031,-15.569,h+.024,h+.051)
            P('cotton',u+.013,u+.61,-16.024,-15.577,h+.052,h+.056)
            if k==1:ticket(u+.452,-15.505,h+.016,(6,3,5)[j])
            for t in range(8):
                seed=t+7*k+9*j
                if seed%13 in (3,6) or (far and t>=4):continue
                x=u+.084+.151*(t%4)+.012*sin(1.78*seed)
                y=-15.677-.166*(t//4)+.021*cos(2.1*seed)
                pastry(x,y,h+.056,j,seed)
    # One half-packed paper box, knotted cord and two nested bamboo baskets.
    P('rust',-9.913,-9.464,-16.221,-15.741,.851,1.068)
    P('wash',-9.922,-9.451,-16.229,-15.722,1.057,1.112)
    for u in (-9.754,-9.63):
        P('plum',u,u+.013,-16.234,-15.717,.849,1.116)
    P('plum',-9.928,-9.442,-15.983,-15.964,.849,1.119)
    for i in range(2):
        b=.849+i*.153
        rod('sand',(-8.981,-15.876,b),(-8.981,-15.876,b+.15),.299,24)
        for h in (b+.017,b+.124):
            rod('rust',(-8.981,-15.876,h),(-8.981,-15.876,h+.013),.301,24)
    rod('wood',(-8.981,-15.876,1.149),(-8.981,-15.876,1.154),.263,24)
    for i in range(6):
        u,v=-8.981+.164*sin(i*pi/3),-15.876+.164*cos(i*pi/3)
        if i!=1:pastry(u,v,1.154,3,i)
    pastry(-8.981,-15.876,1.154,3,11)
    # Open tongs laid across the rim of the steamer.
    for dx in (-.091,.091):
        rod('steel',(-9.265,-15.774,1.173),(-8.995+dx,-15.626,1.204),.009)
        rod('zinc',(-9.016+dx,-15.641,1.202),(-8.954+dx,-15.6,1.208),.017)
        rod('wood',(-9.26,-15.772,1.173),(-9.181+dx*.3,-15.731,1.182),.015)

    vs,fs,keys=[],[],[]
    for name in list(g.parts):
        if not name.startswith('Homes_'):continue
        pts,faces=g.parts.pop(name)
        first=len(vs)
        vs.extend(pts)
        fs.extend(tuple(first+i for i in face) for face in faces)
        keys.extend([name.split('_')[1]]*len(faces))
    g.ZONE=old
    assert max(y for x,y,z in vs if z<3.59)<-15.33
    assert max(y for x,y,z in vs)<-14.414
    mesh=bpy.data.meshes.new('Homes_Paint')
    mesh.from_pydata(vs,[],fs)
    assert not mesh.validate(verbose=True)
    mesh.update()
    assert min(face.area for face in mesh.polygons)>1e-7
    bvh=BVHTree.FromPolygons(vs,fs)
    contact_colours(bvh,keys,pigments,'Homes')(mesh)
    # Warm spill under the glass display and oven hood, including the
    # remaining loaves at the rear. The player has no local light here.
    color=mesh.color_attributes['Homes'].data
    for face,key in zip(mesh.polygons,keys):
        for corner,loop in enumerate(face.loop_indices):
            x,y,z=mesh.vertices[mesh.loops[loop].vertex_index].co
            if x>-6.39 or z>2.944:continue
            front=max(0,1-((x+7.61)*.716)**2-((y+15.76)*1.361)**2-((z-1.216)*1.157)**2)
            back=max(0,1-((x+8.59)*.49)**2-((y+18.41)*.599)**2-((z-1.426)*.627)**2)
            energy=1.784*front+2.117*back+.46
            red,green,blue,a=color[loop].color
            shade=.104 if key=='print' and corner>=2 else 1
            color[loop].color=(red*shade*(1+energy),green*shade*(1+.681*energy),blue*shade*(1+.317*energy),a)
    mesh.materials.append(material)
    obj=bpy.data.objects.new(mesh.name,mesh)
    bpy.context.scene.collection.objects.link(obj)
