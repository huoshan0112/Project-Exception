"""Domestic additions to the brick corner. All depths are relative to the wall."""
from street import *

reed=finish("c89d69",3,.27,1.39)
paint=finish("57817a",4,.26,2.851)
aluminium=finish("7d8983",-2)

def drape(f,u,d,h,w,length,cloth):
    # Fabric folded over the drying rail. Hems and folds share one set of vertices.
    for i in range(13):
        q=i/12
        x=u+q*w
        a=d+.013*sin(q*23)
        tail=length*(1+.032*sin(q*9)-.021*q)
        swing=.041*sin(q*18)+.027*cos(q*9)
        row=[(*f.xy(x,b),c) for b,c in ((a-.051,h-.31),(a-.034,h+.012),
             (a+.004,h+.039),(a+.043,h+.019),(a+.052+swing*.41,h-.26*tail),
             (a+.05+swing,h-.81*tail),(a+.069+swing,h-.891*tail),
             (a+.08+swing,h-.937*tail),(a+.09+swing,h-tail))]
        if i:
            for j in range(1,len(row)):
                quad=[prev[j-1],prev[j],row[j],row[j-1]]
                m=cream if j==7 else cloth
                face(m,quad);face(m,quad[::-1])
        prev=row
    for x in (u+.083*w,u+.867*w):f.B(wood,x,x+.022,d-.062,d+.051,h-.038,h+.078)

def vines(f,u,d,h,extent,count,seed):
    # Tapering heart-shaped leaves. Each pair arches away from the stem,
    # then hangs under its own weight. The blade shares a curved midrib.
    rng=random.Random(seed)
    for k in range(count):
        x=u+.118*k
        n=max(4,round(rng.uniform(.49,1.02)*extent/.145))
        pt=(*f.xy(x,d-.071),h)
        z=h
        for i in range(n):
            a=i*.99+2*k
            x+=.044*sin(a)+rng.uniform(-.025,.025)
            y=d+.103+.057*cos(i*.6+k)
            new=(*f.xy(x,y),z)
            tube("526334",pt,new,.0065,4,.004,False)
            pt=new
            for sign in (-1,1):
                if i and rng.random()<.11:continue
                size=rng.uniform(.153,.266)*(1-.27*i/n)
                reach=rng.uniform(.42,.87)*sign
                drop=(1.07-abs(reach)*.51)
                tint=rng.choice(("32542c","557838","3d682a","28482a","50702f","756932"))
                if i==n-1:tint=rng.choice(("82973d","6f8231","93844a"))
                m=finish(tint,-4)
                # Broad lobes taper to a narrow drip tip. The local tilt
                # changes along the runner, so neighbouring leaves catch
                # different parts of the sun. Smooth across the shared rib.
                roll=.39*sin(3.2*i+k*4.28+sign*1.9)
                curl=.17+.094*cos(1.37*i+2.71*k)
                def blade(t,v):
                    width=.34*sin(pi*max(.001,min(.999,t))**.68)**.89
                    w=v*width
                    ear=.147*abs(v)*sin(pi*(1-t)**4)
                    q=t-ear
                    sag=curl*t**2+.060*v*v+roll*w
                    return (*f.xy(x+size*(q*reach+w*drop),
                                  y+size*(.72*t-.32*t*t-sag)),
                            z-size*(q*q*drop-w*reach))
                def normal(t,v):
                    along=sub(blade(min(1,t+.018),v),blade(max(0,t-.018),v))
                    across=sub(blade(t,v+.03),blade(t,v-.03))
                    return norm(cross(along,across))
                rows=(0,.11,.26,.46,.72,.89,1.)
                for j,t in enumerate(rows):
                    row=[blade(t,v) for v in (-1,0,1)]
                    ns=[normal(t,v) for v in (-1,0,1)]
                    if j:
                        for a in (0,1):
                            poly=[last[a],row[a],row[a+1],last[a+1]]
                            normals=[prev[a],ns[a],ns[a+1],prev[a+1]]
                            uv=[(a*.5,rows[j-1]),(a*.5,t),((a+1)*.5,t),((a+1)*.5,rows[j-1])]
                            face(m,poly,uv=uv,normals=normals)
                    last,prev=row,ns
            z-=rng.uniform(.119,.163)

def blind(f,x,w,h,drop,d):
    n=max(4,round(drop/.053))
    f.B(reed,x,x+w,d,d+.016,h-drop,h)
    for j in range(n):
        y=h-j*drop/n
        f.B("82613d",x,x+w,d+.015,d+.023,y-.012,y)
    f.pipe(teak,x-.039,d+.03,h-drop,x+w+.033,d+.03,h-drop,.044)
    for u in (x+.087,x+w-.089):
        f.pipe("64452d",u,d+.026,h+.064,u,d+.026,h-drop-.037,.008)
    f.pipe(reed,x+w-.049,d+.078,h,x+w-.07,d+.078,h-drop-.209,.007)

def home():
    zone("Lodging")
    f=Front(0,8.5)
    # The projecting nursery. Hanging foliage is confined to the edge over the drain.
    f.B(wood,2.816,3.462,1.238,1.515,4.566,4.79)
    f.B(teak,2.781,3.493,1.231,1.534,4.769,4.817)
    for x in (2.866,3.383):
        f.pipe(steel,x,1.141,4.37,x,1.48,4.568)
        f.pipe(steel,x,1.16,4.563,x,1.51,4.563)
    vines(f,2.824,1.467,4.854,1.784,5,194)
    blind(f,2.034,1.236,6.298,.616,1.281)
    # Copper flashing, an awning hinge, an angled projecting casement.
    f.B(brass,.021,3.509,1.359,1.415,6.435,6.475)
    for x in (.063,1.094,2.027,3.322):
        f.pipe(steel,x,1.176,6.077,x,1.374,6.426)
        f.B(paint,x-.036,x+.036,1.185,1.263,5.912,6.172)
    for u in (-1.935,-1.334,-.736):
        f.B(paint,u,u+.041,.035,.446,6.263,6.372)
        f.pipe(steel,u,.077,5.853,u,.425,6.267,.016)
    # Stone lintel, aged brass letter slots and glazing returns alongside the shutters.
    for j in range(3):
        v=2.31+.226*j
        f.B(paint,-2.759,-2.574,.434,.531,v,v+.206)
        f.B(ink,-2.739,-2.601,.527,.539,v+.138,v+.167)
        f.B(cream,-2.718,-2.629,.534,.541,v+.063,v+.092)
    for x in (-2.731,-1.91,-.7,.822):
        f.B(ink,x,x+.009,.477,.481,4.099,4.528)
    # Near-level awning of the top flat, ending before the shared glazed bridge.
    a=Front(0,8.08)
    a.B(teak,1.473,3.287,.68,.938,6.762,6.974)
    a.B(wood,1.435,3.309,.656,.959,6.961,7.023)
    for x in (1.6,2.361,3.071):
        a.pipe(steel,x,.067,6.592,x,.886,6.773,.034)
    for x in (1.715,2.063,2.706,3.12):a.plant(x,.787,7.023,.131)
    vines(a,1.506,.933,7.014,.898,3,178)
    a.awning(1.294,2.056,9.249,1.013,"657958")
    blind(a,2.553,.662,8.914,1.283,.377)
    # An upper home with timber shutters, slightly raised roofs and a stair bay.
    f.B(stone,-6.312,-3.23,.045,.301,12.711,13.216)
    f.B(limestone,-6.378,-3.176,.036,.403,13.181,13.296)
    f.B(brick,-3.39,-.512,-2.981,-.151,12.614,13.771)
    f.B(stone,-3.604,-.362,-3.231,.044,13.726,13.904)
    for i in range(3):
        x=-3.148+i*.754
        f.B(ink,x,x+.574,-.159,-.105,12.997,13.49)
        for j in range(5):
            f.B(paint,x,x+.592,-.113,-.023,13.004+j*.091,13.052+j*.091)
    # West-facing drying rack and paired bamboo screens.
    west=Front(-9.6,0,pi/2)
    for k,x in enumerate((.319,2.961)):
        west.B(stone,x,x+2.341,.17,1.046,6.731,6.85)
        west.pipe(aluminium,x,1.016,7.698,x+2.347,1.016,7.698)
        for u in (x+.046,x+2.303):
            west.pipe(aluminium,u,.018,8.816,u,1.083,8.661)
            west.pipe(aluminium,u,1.011,6.811,u,1.011,8.709)
        west.pipe(zinc,x+.009,1.049,8.681,x+2.338,1.049,8.681)
        for j in range(11):
            u=x+.176+j*.193
            west.pipe(paint,u,1.012,6.826,u,1.012,7.704,.014)
        if k:
            drape(west,x+.218,1.043,8.68,.613,.961,"96aca8")
            drape(west,x+1.067,1.043,8.68,.876,1.204,"e4cfad")
        else:
            blind(west,x+.136,1.949,8.693,1.035,.962)
            vines(west,x+.191,1.035,7.181,.81,4,888)
            west.B(wood,x+.062,x+.896,.682,1.096,6.851,7.172)
    # Lower street below the bridge. Let a security cage and a laundry balcony
    # occupy different storeys, with large blank walls still visible between them.
    b=Front(3.31,14.4,pi)
    for x,w,z in ((.152,2.83,3.731),(3.432,2.773,6.796),(6.732,2.484,6.796)):
        b.B(stone,x,x+w,.046,.884,z-.214,z-.048)
        for u in (x+.105,x+w-.105):
            b.pipe(steel,u,.02,z-.566,u,.771,z-.2,.035)
            b.B(steel,u-.031,u+.031,.771,.829,z-.097,z+2.325)
        for h in (z+.134,z+.956,z+2.284):b.B(paint,x,x+w,.776,.884,h,h+.054)
        for u in np.arange(x+.143,x+w-.089,.178):
            b.B(steel,u,u+.024,.789,.823,z-.068,z+.98)
        if z<5:
            b.awning(x-.081,w+.152,z+2.776,.984,"6b5243")
            for u in (x+.231,x+.633,x+1.917):b.plant(u,.591,z-.046,.218)
            vines(b,x+.191,.76,z+.662,1.192,3,625)
        else:
            b.pipe(steel,x+.022,.986,z+2.21,x+w-.027,.986,z+2.21,.014)
            drape(b,x+.916,.977,z+2.209,.741,1.213,"b1b499" if x<5 else "cb7c57")
            blind(b,x+.129,.656,z+2.212,1.362,.843)
    side=Front(3.31,8.5,pi/2)
    side.awning(2.743,2.482,6.339,.551,"687d72")
    for z in (4.406,5.171,5.833):
        side.B(aluminium,2.865,5.113,.301,.36,z,z+.029)
    for i in range(12):
        u=2.871+i*.201
        side.B(aluminium,u,u+.019,.293,.341,4.436,5.841)
    side.B(teak,3.639,5.152,.266,.607,4.154,4.431)
    vines(side,4.14,.574,4.433,.826,6,954)

    # The underside of the bridge has room for a recessed service light and battens,
    # keeping the lowest fixture more than two metres above the landing.
    zone("Lane")
    box(limestone,-9.651,-6.337,8.536,10.751,6.362,6.411)
    for j in range(13):
        y=8.592+j*.171
        box(wood,-9.597,-6.365,y,y+.084,6.321,6.37)
    for x in (-8.618,-7.37):
        box(ink,x-.075,x+.075,8.846,10.422,6.294,6.361)
        box(shine,x-.052,x+.052,8.869,10.403,6.284,6.31)
    west.pipe("909688",7.96,.132,4.024,7.96,.132,6.534,.061)
    west.pipe(ink,7.96,.132,4.025,7.96,.132,4.462,.075)
    for z in (4.538,6.145):west.B(steel,7.866,8.057,0,.207,z,z+.042)
    # Recessed kitchen vent grille and sash returns of the dwelling under the bridge.
    house=Front(-9.6,8.17,pi/2)
    house.B(teak,.392,2.951,.183,.369,6.087,6.229)
    for u in (.43,2.837):
        house.B(teak,u,u+.061,.168,.321,4.558,6.134)
        for v in range(7):
            house.B(brass,u,u+.068,.317,.332,4.642+.218*v,4.671+.218*v)
    house.B(wood,.417,2.915,.176,.473,4.486,4.607)
    house.B(None,.421,2.911,.015,.44,4.141,4.559,True)
    house.plant(.891,.278,4.609,.129)
    house.plant(1.237,.303,4.609,.105)
    house.B(steel,3.002,3.716,.024,.187,4.384,5.702)
    for i in range(14):
        house.B(paint,3.067,3.651,.171,.248,4.506+i*.079,4.551+i*.079)
    # A treadle and a flat belt connect hand wheel to the sewing table below.
    for u in (.651,1.798):
        west.pipe(ink,u,.377,4.341,u,.766,3.618+.084*u,.018)
        west.pipe(ink,u,.775,4.339,u,.379,3.619+.084*u,.018)
    for i in range(8):
        u=.883+i*.046
        west.pipe(steel,u,.487,3.69,u,.699,3.643,.014)
    west.pipe(brass,.762,.624,3.682,1.739,.624,3.682,.017)
    for i in range(18):
        a=i*pi/9;b=a+pi/9
        west.pipe(ink,1.587,.566+.195*cos(a),3.928+.195*sin(a),
                  1.587,.566+.195*cos(b),3.928+.195*sin(b),.014)
        if i%3==0:west.pipe(steel,1.587,.566,3.928,1.587,.566+.193*cos(a),3.928+.193*sin(a),.012)
    for a in (-1,1):
        west.pipe(teak,1.587,.566+.192*a,3.91,1.549,.566+.154*a,4.769,.009)
    # Scalloped canvas hem fitted over the tailor, cut separately from the flat fascia.
    for j in range(12):
        u=.141+j*3.199/12
        y=3.637+2.86-.471
        c=(*west.xy(u+.133,.804),y+.037)
        for k in range(7):
            def pt(i):
                t=i*pi/7
                return (*west.xy(u+.133-.131*cos(t),.805),y-.077*sin(t))
            face(paint,[c,pt(k),pt(k+1)])
            face(paint,[c,pt(k+1),pt(k)])

def waterfront_bay():
    # The lower store faces the quay, directly across from the newspaper kiosk.
    # Both reveals are cut into the old footprint. Keep the walk boundary.
    f=Front(-2.19,18.04,pi)
    b=f.B
    tile=finish("d7d6c8",-8)
    rust=finish("894537",4,.34,1.42)
    sash=finish("407577",4,.31,1.74)
    rope=finish("bc965e",3,.38,.32)
    clip(-5.86,-2.19,14.416,18.04,-.19,8.37)
    b(tile,0,3.67,-3.624,-1.386,-.19,8.37)
    b(tile,3.351,3.67,-1.386,0,-.19,8.37)
    # The shopkeeper can reach the lane through the side hatch. Carry the
    # return up to the flat, with the same recess behind a bamboo blind.
    b(tile,0,.293,-.232,0,-.19,8.37)
    for lo,hi in ((-.19,.967),(2.454,4.588),(6.223,8.37)):
        b(tile,0,.293,-1.386,-.232,lo,hi)
    lane=Front(-2.19,16.654,pi/2)
    for lo,hi in ((.967,2.454),(4.588,6.223)):
        lane.B(limestone,-.11,1.245,-.31,.128,lo-.081,lo+.023)
        for u in (.023,1.127):
            lane.B(sash,u-.026,u+.026,-.177,.025,lo+.022,hi)
        for z in (lo+.023,hi-.35,hi-.052):
            lane.B(sash,.047,1.103,-.158,.04,z,z+.052)
        lane.B(glass,.046,1.106,-.081,-.067,hi-.298,hi-.052)
        lane.B(sash,.551,.596,-.121,-.015,hi-.328,hi-.051)
    # A folded timber shutter lies flat against the tiling.
    for x in (-.991,-.503):
        lane.B(teak,x,x+.447,.021,.083,.977,2.098)
        for j in range(12):
            z=1.052+.081*j
            lane.B(wood,x+.049,x+.4,.082,.123,z,z+.063)
        for z in (1.138,1.956):
            lane.B(steel,x-.025,x+.144,.121,.139,z,z+.043)
    lane.B(wood,-.109,1.26,-.298,.252,.942,1.015)
    for u in (.113,1.029):
        lane.pipe(steel,u,.021,.669,u,.208,.952,.024)
    lane.pipe(brass,.612,-.136,2.099,.612,-.136,1.792,.01)
    lane.B("833826",.323,.908,-.152,-.123,1.629,1.873)
    sign(lane,"渡口",.395,-.109,1.852,.214)
    lane.plant(.194,.066,1.017,.132)
    blind(lane,.081,.793,5.87,.823,-.046)
    for h in (4.67,5.051):
        lane.pipe(rust,-.048,.113,h,1.199,.113,h,.025)
    for j in range(8):
        u=.073+j*.144
        lane.pipe(rust,u,.112,4.67,u,.112,5.047,.013)
    vines(lane,.857,.03,4.766,.846,2,860)
    lane.plant(.956,.009,4.612,.136)
    for z,Z in ((-.19,.57),(2.71,3.68),(6.479,8.37)):
        b(tile,.293,3.351,-1.386,0,z,Z)
    b(limestone,-.051,3.742,-.02,.091,.031,.194)
    b(limestone,-.118,3.79,-.041,.278,7.837,8.031)
    b(sash,-.09,3.761,.001,.167,8.311,8.398)
    b(wood,.274,3.378,-1.386,.176,.557,.665)
    b(teak,.246,3.394,-.095,.18,2.602,2.741)
    b("726452",.293,3.351,-1.381,-1.338,.665,2.615)
    for i in range(14):
        x=.324+.216*i
        b(teak,x,x+.022,-1.337,-1.307,.672,2.611)
    # Brass and painted sheaves, a hung lifebuoy with four canvas bands,
    # and smaller coils of hawser. Share radial rings between segments.
    def coil(x,d,h,radius,thick,coat,sectors=28,bands=False):
        for i in range(sectors+1):
            a=2*pi*i/sectors
            center=(*f.xy(x+radius*cos(a),d),h+radius*sin(a))
            normals=[(-cos(a)*cos(t*pi/4),sin(t*pi/4),sin(a)*cos(t*pi/4)) for t in range(8)]
            ring=[add(center,mul(n,thick)) for n in normals]
            if i:
                m=cream if bands and (i+1)%(sectors//4)<3 else coat
                for j in range(8):
                    poly=[last[j-1],last[j],ring[j],ring[j-1]]
                    ns=[prev[j-1],prev[j],normals[j],normals[j-1]]
                    if sum(a*b for a,b in zip(cross(sub(poly[1],poly[0]),sub(poly[3],poly[0])),ns[0]))<0:
                        poly.reverse();ns.reverse()
                    face(m,poly,normals=ns)
            last,prev=ring,normals
    for x in (.36,1.403,2.393,3.289):
        b(sash,x-.042,x+.041,-.09,.104,.653,2.622)
    for h in (.65,2.21,2.563):
        b(sash,.299,3.35,-.056,.121,h,h+.06)
    for l,r in ((.39,1.362),(1.44,2.35),(2.425,3.256)):
        b(glass,l,r,.028,.049,.689,2.574)
    for x in (.827,1.856):
        f.pipe(ink,x,-.761,2.61,x,-.761,2.296,.012)
        tube(sash,(*f.xy(x,-.761),2.269),(*f.xy(x,-.761),2.388),.164,16,.042)
        tube(shine,(*f.xy(x,-.761),2.24),(*f.xy(x,-.761),2.265),.069,12,.12)
    f.pipe(rope,.876,-.908,2.612,.876,-.908,2.044,.013)
    coil(.876,-.908,1.643,.362,.088,"cc4b1e",40,True)
    for i in range(3):
        coil(1.896,-.981+i*.061,1.512,.244+.009*i,.041,rope,22)
    f.pipe(brass,1.895,-1.361,1.716,1.895,-.733,1.716,.029)
    for h in (.93,1.537,2.053):
        b(wood,2.286,3.323,-1.364,-.197,h,h+.046)
        for j in range(4):
            x=2.41+j*.227
            for r,z,Z,m in ((.086,.047,.073,brass),(.061,.073,.244,steel),(.086,.244,.265,brass)):
                tube(m,(*f.xy(x,-.423),h+z),(*f.xy(x,-.423),h+Z),r,12)
    for x,w,h in ((.41,.657,.324),(1.114,.54,.232),(1.84,.413,.411)):
        b(finish("b68255",3,.53,1.13),x,x+w,-.877,-.225,.666,.666+h)
        b(wood,x-.012,x+w+.012,-.88,-.214,.664+h,.713+h)
        for u in (x+.061,x+w-.076):b(steel,u,u+.026,-.88,-.201,.662,.716+h)
        b("ceb894",x+.129,x+w-.124,-.224,-.217,.78,.87)
        for i in range(3):
            b("694d36",x+.143,x+w-.142-.026*i,-.217,-.213,.797+.024*i,.807+.024*i)
        b(brass,x+.064,x+.113,-.201,-.185,.708,.757)
    f.awning(.047,3.578,2.886,.746,"a85b46")
    # Above the display a narrow veranda was partially glazed. Fold the
    # glass around both returns. The corner nearest the ferry stays open.
    b(stone,.109,3.549,-1.391,.949,3.506,3.694)
    b(sash,.102,3.558,.939,.974,3.597,3.689)
    b(tile,.201,3.497,-1.393,.916,6.457,6.638)
    b(limestone,.113,3.575,.906,1.091,6.482,6.664)
    # The light has an actual opal ceiling fixture and a switch cord.
    for m,z,Z,r in ((sash,6.401,6.463,.221),(shine,6.349,6.402,.182)):
        tube(m,(*f.xy(2.154,-.063),z),(*f.xy(2.154,-.063),Z),r,20)
    f.pipe("675b47",2.343,-.064,6.41,2.343,-.064,5.88,.005)
    b("8c7560",.301,3.35,-1.362,-1.318,3.692,6.468)
    b(wood,.312,3.334,-1.319,-.878,3.695,4.518)
    for i in range(5):
        u=.32+i*.61
        b("ba996e",u,u+.569,-1.311,-1.239,5.478,6.344)
        b(brass,u+.452,u+.548,-1.243,-1.202,5.59,5.627)
    for h in (4.642,5.942,6.379):
        b(sash,1.247,3.465,.799,.886,h,h+.063)
    for u in (.241,1.247,1.986,2.723,3.427):
        b(sash,u-.027,u+.027,.807,.879,3.692,6.486)
    for u,v in ((1.247,1.986),(1.986,2.723),(2.723,3.427)):
        b(glass,u+.015,v-.015,.838,.851,4.697,6.422)
    b(glass,3.413,3.428,.006,.828,4.679,6.435)
    for h in (4.642,5.942,6.379):
        b(sash,3.386,3.472,-.012,.87,h,h+.063)
    b(tile,1.242,3.458,.676,.837,3.687,4.663)
    b(tile,3.319,3.459,.011,.829,3.687,4.663)
    b(stone,1.21,3.496,.611,.985,4.611,4.686)
    for h in (3.817,4.565):
        b(rust,.159,1.241,.771,.892,h,h+.052)
        b(rust,.162,.239,-.018,.877,h,h+.052)
    for i in range(7):
        u=.233+i*.144
        b(rust,u,u+.027,.791,.838,3.686,4.578)
    f.pipe(rust,.186,.662,6.213,1.312,.662,6.213,.018)
    drape(f,.303,.653,6.212,.593,.975,"d9b56d")
    blind(f,2.78,.602,6.379,.945,.774)
    vines(f,1.451,.904,4.718,.769,4,408)
    f.plant(2.226,.836,4.689,.162)
    for u in (1.451,1.874):
        tube("a55f3b",(*f.xy(u,.812),4.688),(*f.xy(u,.812),4.885),.089,10,.135)
    for u in (.268,3.319):
        f.pipe(rust,u,.031,3.028,u,.812,3.498,.048)
    f.stack(3.581,.231,7.525)

def corner_house():
    # An inherited four-storey stair corner with a rounded cantilever, later
    # glazed on just one level. Lowest underside is above both stair rails.
    f=Front(-9.6,18.5,pi)
    b=f.B
    zone("QuayWest")
    render=finish("d4a37a",0,.37,1.69)
    ochre=finish("ae6953",5,.32,1.77)
    grey=finish("6c837e",4,.27,1.623)
    b(stone,-.054,7.292,.002,.088,.071,.264)
    b(ochre,.263,2.679,.001,.146,.09,2.578)
    b(ink,.456,2.464,.139,.155,.134,2.437)
    b(teak,.517,2.405,.158,.177,.138,2.365)
    # Folding iron grille over a glazed lobby door.
    for u in (.546,1.428,2.311):
        b(wood,u,u+.063,.161,.205,.162,2.346)
    for u in (.613,1.507):
        b("423f36",u,u+.787,.175,.191,.748,2.308)
        b(glass,u,u+.787,.192,.201,.759,2.308)
        for j in range(5):
            x=u+j*.154
            f.pipe(grey,x,.23,.24,x,.23,2.314,.013)
            for z in (.267,1.278):
                f.pipe(grey,x,.215,z,x+.154,.215,z+.473,.012)
                f.pipe(grey,x+.154,.215,z+.473,x,.215,z+.95,.012)
    f.light(2.855,.067,1.773)
    for j in range(3):
        for k in range(3):
            u=3.269+j*.324
            z=.913+.242*k
            b((grey,ochre,paint)[(2*k+j)%3],u,u+.308,.01,.156,z,z+.221)
            b(ink,u+.04,u+.262,.153,.162,z+.131,z+.173)
            b(cream,u+.091,u+.21,.158,.166,z+.038,z+.087)
    f.stack(7.171,.082,14.024)
    # Run the slab out over the eastern return and round it back to the river.
    path=[(-.534,-.669),(-.534,.31)]
    path.extend([(.206-.74*cos(i*pi/16),.31+.74*sin(i*pi/16)) for i in range(1,9)])
    path.extend([(1.309,1.05),(2.456,1.05),(3.605,1.05),(4.59,1.05),(4.59,.013)])
    outline=[f.xy(u,d) for u,d in path[:-1]]+[f.xy(4.59,-.669)]
    # Offset both sides of the rail at the angle bisector. Independent
    # squared ends left daylight gaps where the curve meets its tangents.
    def ribbon(coat,width,lo,hi):
        points=[f.xy(u,d) for u,d in path]
        normals=[]
        for (x,y),(X,Y) in zip(points,points[1:]):
            d=hypot(X-x,Y-y)
            normals.append(((Y-y)/d,(x-X)/d))
        rails=[]
        for j,(x,y) in enumerate(points):
            a,b=normals[max(0,j-1)]
            c,d=normals[min(j,len(normals)-1)]
            t=width*.5/(1+a*c+b*d)
            rails.append([(x+s*t*(a+c),y+s*t*(b+d),h)
                          for s,h in ((1,lo),(1,hi),(-1,hi),(-1,lo))])
        # Looking along the path, the right face points outwards.
        face(coat,rails[0])
        face(coat,rails[-1][::-1])
        for p,q in zip(rails,rails[1:]):
            for i in range(4):
                face(coat,[p[i-1],q[i-1],q[i],p[i]])
    for k in range(5):
        z=2.822+2.921*k
        prism(limestone,outline,z-.196,z)
        b(limestone,4.591,7.41,.003,.222,z-.196,z)
        ribbon(ochre,.036,z-.164,z-.081)
        if k==4:break
        f.window(5.961,1.769,z+.711,1.671,2,grey,limestone)
        if k==1:condenser(f,6.073,z+.127)
        b(wood,.182,3.684,.008,.084,z,z+2.47)
        for j in range(4):
            u=.261+.841*j
            b("3a4844",u,u+.761,.082,.096,z+.106,z+2.393)
            b(glass,u,u+.761,.099,.114,z+.153,z+2.393)
            if j>1:
                b(cream,u-.021,u+.781,.097,.119,z+.163,z+.742)
        if k==2:
            blind(f,.165,1.008,z+2.466,1.446,.224)
        for u,d in (path[0],path[1],path[9],path[12],path[-2]):
            b(render,u-.06,u+.06,d-.062,d+.062,z,z+2.729)
        ribbon(render,.121,z,z+(.939 if k==1 else .321))
        ribbon(limestone,.157,z+.936,z+1.012)
        ribbon(ochre,.135,z+.258,z+.292)
        if k==1:
            ribbon(glass,.021,z+1.012,z+2.732)
            ribbon(grey,.057,z+2.276,z+2.322)
        for (u,d),(v,e) in zip(path,path[1:]):
            if k==1:
                b(grey,u-.028,u+.028,d-.024,d+.024,z+.883,z+2.753)
            else:
                n=max(1,round(hypot(v-u,e-d)/.183))
                for j in range(n):
                    a=u+(v-u)*j/n
                    q=d+(e-d)*j/n
                    b(grey,a-.016,a+.016,q-.018,q+.018,z+.311,z+.961)
        if k in (0,2):
            f.pipe(grey,.18,.79,z+2.316,3.417,.79,z+2.316,.023)
            for u in (.184,3.41):
                f.pipe(ink,u,.79,z+2.316,u,.79,z+2.754,.014)
            for j,m in enumerate((("d29c71","779691","e4d5b2"),("abb6c6","e5bc83"))[k//2]):
                drape(f,.449+.738*j,.786,z+2.317,.467+.061*j,.936+.21*cos(k+j),m)
        if k==0:
            f.plant(3.89,.513,z+.003,.285)
            b(ochre,.386,1.297,.929,1.172,z+1.013,z+1.208)
            vines(f,.454,1.155,z+1.211,1.438,7,358)
        if k==3:blind(f,2.337,1.976,z+2.608,1.743,.911)
    f.B(ochre,.102,7.41,.004,.192,14.635,14.95)

def paper_rack():
    # The old kiosk had a blank back visible at eye height from the stair return.
    zone("QuayPaper")
    f=Front(3.18,16.63,pi/2)
    f.B(teak,.013,2.327,.004,.083,.129,2.62)
    f.B("162f32",.107,2.228,.081,.099,.326,2.499)
    for u in (.118,2.134):
        f.B(wood,u,u+.076,.075,.202,.316,2.533)
    from newsstand import cover
    for i in range(4):
        z=.372+.52*i
        f.B(wood,.151,2.201,.098,.264,z,z+.05)
        for j in range(6):
            x=.234+.311*j
            f.B("d6c5a5",x,x+.274,.101,.17,z+.053,z+.456)
            cover(f,x,x+.274,.173,z+.054,z+.454,(j+5*i)%12)
        f.pipe(brass,.127,.205,z+.142,2.201,.205,z+.142,.011)
    f.B(paint,.006,2.333,.065,.414,2.531,2.599)
