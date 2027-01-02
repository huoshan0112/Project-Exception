"""A two-bay alterations shop. Local u goes uphill, negative d goes indoors."""
from street import *
from living import drape

floor_z=3.69
tile=finish("305d52",-8)
cream_tile=finish("e9dabb",-8)
lacquer=finish("64402e",3,.68,1.28)
oak=finish("b58b5b",3,.53,1.46)
board=finish("945c38",3,.63,1.26)
plum=finish("723e35",4,.38,1.29)
bolts=("587774","cd974a","a75e4d","49596d","c2bd96","668399","8d543d","495b42")
room=Front(-9.6,0,pi/2)


def cloth(i):
    return finish(bolts[i%len(bolts)],-14,1+(i%4),(.277,.26,.448,.302)[i%4])


def shell():
    zone("Uphill")
    # Preserve the existing upper floors and shared walls. The old single
    # solid filled the entire volume. All obstacles use the walking mesh.
    box(plaster,-18,-9.6,.06,8.17,6.566,13.04,True)
    box(plaster,-18,-14.52,.06,8.17,H,6.566,True)
    box(plaster,-14.52,-9.6,4.121,8.17,H,6.566,True)
    box(plaster,-14.52,-9.6,.06,.224,H,6.566,True)
    # Old terrazzo, with a narrow brass and jade perimeter inset, stops
    # at the granite sill. The collision slab is continuous across joints.
    box(finish("af9473",-9),-14.52,-9.6,.224,4.121,H,floor_z,True)
    for u,v,d,e in ((.674,.78,-4.46,-.51),(3.523,3.629,-4.46,-.51),
                    (.78,3.523,-4.46,-4.354),(.78,3.523,-.616,-.51)):
        room.B(finish("436c5d",-9),u,v,d,e,3.689,3.693)
        if v-u<.122:room.B(brass,u+.012,u+.023,d,e,3.691,3.694)
        else:room.B(brass,u,v,d+.012,d+.023,3.691,3.694)
    b=room.B
    b(tile,.224,2.72,-.245,.047,H,4.397,True)
    b(tile,2.573,2.72,-.245,.047,4.397,6.566,True)
    b(tile,4.013,4.149,-.31,.05,3.661,6.566,True)
    b(lacquer,.215,4.016,-.206,.052,6.171,6.567,True)
    # Sill matches the workshop floor. A single step from the low end.
    b(stone,2.72,4.013,0,.385,3.41,3.7,True)
    b(None,.221,2.586,-.098,.124,4.39,6.184,True)
    b(None,1.532,2.589,-3.19,-1.797,floor_z,4.588,True)
    b(None,2.025,2.631,.038,.61,3.465,4.602,True)
    b(None,.216,4.109,-4.924,-4.475,floor_z,6.023,True)
    b(None,.224,.634,-4.49,-.209,floor_z,5.559,True)
    b(None,3.647,4.119,-4.48,-1.832,floor_z,5.716,True)
    b(None,.952,1.355,-.491,-.103,floor_z,4.141,True)
    b(None,2.04,2.573,-.649,-.023,floor_z,5.557,True)


def point(u,d,z):
    return (*room.xy(u,d),z)


def turned(m,u,d,profile,n=16,ratio=1,lobes=0):
    # A lathed spindle, lampshade or padded form. Keep continuous side normals.
    for i,(z,r) in enumerate(profile):
        z0,r0=profile[max(i-1,0)]
        z1,r1=profile[min(i+1,len(profile)-1)]
        row=[];ns=[]
        for j in range(n):
            a=2*pi*j/n
            radius=r*(1+lobes*cos(a*9+.47*z))
            row.append(point(u+radius*cos(a),d+radius*ratio*sin(a),z))
            ns.append(norm(((z1-z0)*sin(a)/ratio,(z1-z0)*cos(a),r0-r1)))
        if i:
            for j in range(n):
                face(m,[last[j-1],row[j-1],row[j],last[j]],normals=[prev[j-1],ns[j-1],ns[j],prev[j]])
        else:face(m,row)
        last,prev=row,ns
    face(m,row[::-1])


def spool(u,d,z,m,size=1):
    for lo,hi,r,c in ((0,.012,.036,oak),(.012,.083,.029,m),(.083,.094,.036,oak)):
        tube(c,point(u,d,z+lo*size),point(u,d,z+hi*size),r*size,10)


def cylinder(u,d,z,h,i,lean=0):
    # The end grain of the roll is wound around an open, recessed paper
    # core. Keep the wrap seam on the street side of the front row.
    m=cloth(i)
    near=d>0
    radius=(.073 if near else .081)+.004*sin(i*3)
    count=18 if near else 12
    start=pi*.5+.59*cos(i*2.7)
    selvage=finish(("cabba0","d8bb85","ba9983","939094")[i%4])
    top=z+h
    # An unbroken strip makes the last layer thicker towards its selvage.
    for k in range(count+1):
        t=k/count
        a=start+2*pi*t
        c,s=cos(a),sin(a)
        r=radius+.004*t
        lip=top+.003*sin(3*a+i)
        def p(rad,height):
            q=(height-z)/h
            return point(u+lean*q+rad*c,d-.074*q+rad*s,height)
        section=[p(r,z),p(r,lip-.009),p(r-.004,lip),p(.022,top+.002),
                 p(.022,top+.021),p(.016,top+.021),p(.016,top-.045)]
        n=norm((s,c,(.074*s-lean*c)/h))
        if k:
            for j,mat in enumerate((m,selvage,selvage,"ad754e","e0c39a","61402c")):
                quad=[last[j],last[j+1],section[j+1],section[j]]
                if j==0:
                    x=2*pi*radius/m[3]/count
                    uv=[((k-1)*x,0),((k-1)*x,h/m[3]),(k*x,h/m[3]),(k*x,0)]
                    face(mat,quad,uv=uv,normals=[n0,n0,n,n])
                else:
                    face(mat,quad)
        else:
            first=section
            inner=[]
        last,n0=section,n
        if k<count:inner.append(section[-1])
    face("37271e",inner[::-1])
    for j in (0,1):
        face(selvage,[last[j],last[j+1],first[j+1],first[j]])


def form(u,d):
    # A linen dress form on an adjustable brass stem. Project the yoke,
    # princess seam and waist tape as real piping around the cloth.
    turned(lacquer,u,d,[(3.69,.163),(3.711,.197),(3.75,.19),(3.788,.067),(3.834,.044)])
    room.pipe(brass,u,d,3.823,u,d,4.503,.018)
    profile=[(4.289,.199),(4.373,.211),(4.491,.19),(4.612,.141),
             (4.713,.157),(4.852,.202),(4.957,.181),(5.001,.206),
             (5.041,.174),(5.085,.079),(5.157,.063)]
    turned(finish("d8ba8c",0,.23,.412),u,d,profile,24,.713)
    turned(plum,u,d,[(4.591,.153),(4.612,.149),(4.634,.151)],24,.719)
    turned(lacquer,u,d,[(5.156,.066),(5.174,.069),(5.189,.027),(5.231,.019),(5.249,.031),(5.273,.012)])
    for t in (.32,1.57,2.82):
        for (z,r),(Z,R) in zip(profile,profile[1:]):
            room.pipe("90664d",u+r*cos(t),d+.713*r*sin(t),z,u+R*cos(t),d+.713*R*sin(t),Z,.0031)
    room.pipe("cf9d3e",u-.11,d+.062,5.067,u-.082,d+.144,4.54,.011)
    room.pipe("cf9d3e",u+.113,d+.061,5.067,u+.131,d+.141,4.378,.011)


def pendant(u,d,h,r):
    room.pipe(ink,u,d,6.566,u,d,h+.166,.009)
    turned(steel,u,d,[(h,r),(h+.024,r*1.016),(h+.049,r*.808),(h+.116,r*.409),
                        (h+.148,r*.275),(h+.205,r*.213)],20)
    turned(shine,u,d,[(h-.047,r*.219),(h-.022,r*.58),(h,r*.887)],20)


def workbench(data):
    b=room.B
    for u in (1.618,2.478):
        for d in (-3.095,-1.889):
            turned(lacquer,u,d,[(floor_z,.051),(3.76,.064),(3.802,.04),(4.233,.061),(4.283,.076),(4.546,.058)],10)
        b(oak,u-.023,u+.023,-3.098,-1.895,3.923,3.985)
    b(lacquer,1.584,2.523,-3.107,-1.856,4.352,4.523)
    edge(oak,-12.788,-11.396,1.532,2.59,4.504,4.586,.013)
    for u in (1.621,2.077):
        b(board,u,u+.42,-1.863,-1.832,4.364,4.499)
        room.pipe(brass,u+.205,-1.84,4.434,u+.205,-1.803,4.434,.024)
    # A partially cut length, with its own grain direction, cascades over
    # the long edge rather than intersecting the edge of the cutting table.
    profile=[(2.322,4.589),(1.967,4.59),(1.623,4.59),(1.552,4.589),
             (1.528,4.577),(1.512,4.54),(1.508,4.413),(1.483,4.239),(1.455,4.195)]
    for i in range(17):
        t=i/16
        y=-2.975+.686*t
        line=[point(x+max(0,4.575-z)*.09*sin(t*21),y,z+.0022*cos(24*t)) for x,z in profile]
        if i:
            for j in range(1,len(line)):
                a=[last[j-1],last[j],line[j],line[j-1]]
                m=cloth(4)
                uv=[(v*.686/m[3],(2.322-x+4.589-h)/m[3]) for v,(x,h) in
                    ((t-1/16,profile[j-1]),(t-1/16,profile[j]),(t,profile[j]),(t,profile[j-1]))]
                face(m,a,uv=uv);face(m,a[::-1],uv=uv[::-1])
        last=line
    b(oak,2.374,2.448,-3.122,-2.101,4.587,4.6)
    for j in range(51):
        y=-3.117+j*.02
        b(ink,2.379,2.415 if j%5==0 else 2.397,y,y+.0027,4.599,4.602)
    # Bent scissor handles against the fabric on the table.
    for sign in (-1,1):
        x=1.933+sign*.036
        for k in range(14):
            a=k*pi/7
            e=a+pi/7
            room.pipe(brass,x+.031*cos(a),-2.423+.054*sin(a),4.607,
                      x+.031*cos(e),-2.423+.054*sin(e),4.607,.005)
        room.pipe(zinc,x,-2.47,4.606,x-sign*.06,-2.704,4.606,.008)
    inject(data,"Cup",point(2.429,-1.958,4.589),1.033,.927)
    for j in range(3):spool(1.713+j*.116,-2.022,4.587,bolts[4+j],1.24)

def shears():
    # Double-faced enamel blade sign. It sits beside the canopy on two links,
    # above the walking clearance on the high side of the slope.
    u=3.912
    d=.773
    h=6.243
    room.B(steel,u-.089,u+.089,.008,.11,6.217,6.795)
    room.pipe(steel,u,.086,6.692,u,1.207,6.692,.03)
    room.pipe(steel,u,.103,6.35,u,.396,6.69,.025)
    for e in (d-.142,d+.142):
        room.pipe(brass,u,e,6.68,u,e,6.508,.016)
    tube(brass,point(u-.039,d,h),point(u+.039,d,h),.326,40)
    tube(jade,point(u-.047,d,h),point(u+.047,d,h),.296,40)
    white=finish("fff1c7",-5,.928)
    for side in (-1,1):
        plane=u+side*.057
        for j in (-1,1):
            for i in range(16):
                a=i*pi/8
                e=a+pi/8
                room.pipe(white,plane,d+.106*j+.066*cos(a),h-.126+.065*sin(a),
                          plane,d+.106*j+.066*cos(e),h-.126+.065*sin(e),.012)
            room.pipe(white,plane,d+.071*j,h-.066,plane,d-.121*j,h+.198,.017)
        tube(brass,point(plane,d,h+.026),point(plane+side*.022,d,h+.026),.03,10)


def hem_rows():
    # Use a single length coordinate along the fabric. It must stay above
    # the 4.453 m worktop, then in front of its 0.852 m edge at every fold.
    for j in range(19):
        t=j/18
        u=.627+.447*t
        wave=.66*sin(17*t)+.34*cos(27*t)
        curl=.45*cos(12*t)-.55*sin(6*t)
        profile=((.544,4.493),(.731,4.493),(.772,4.478),
                 (.816,4.461),(.844,4.461),(.856,4.457),
                 (.863,4.445),(.866,4.419),(.871,4.37),
                 (.876,4.268),(.88,4.156),(.888,4.125),(.893,4.11))
        row=[]
        for k,(d,h) in enumerate(profile):
            q=max(0,4.451-h)/.341
            pleat=q**.72*(.034*wave+.023)
            row.append(point(u+.011*q*curl,d+pleat,h+.0017*wave+.023*q*q*curl))
        yield row


def hem():
    m=cloth(5)
    for k,row in enumerate(hem_rows()):
        if not k:
            length=[0]
            for a,b in zip(row,row[1:]):
                length.append(length[-1]+sqrt(sum(v*v for v in sub(b,a))))
        else:
            for j in range(1,len(row)):
                quad=[last[j-1],last[j],row[j],row[j-1]]
                uv=[(.447*a/18/m[3],length[b]/m[3])
                    for a,b in ((k-1,j-1),(k-1,j),(k,j),(k,j-1))]
                dye="d4c6aa" if j==len(row)-1 else m
                face(dye,quad,uv=uv)
                face(dye,quad[::-1],uv=uv[::-1])
        last=row


def tailor_table():
    hem()
    # Raised presser foot straddles the narrow needle. A dial and a
    # tensioner break up the silhouette of the enamel faceplate.
    for u in (.911,.951):
        room.B(zinc,u,u+.013,.549,.618,4.496,4.503)
    room.B(zinc,.911,.964,.544,.556,4.499,4.527)
    room.pipe(zinc,.941,.549,4.516,.941,.549,4.683,.008)
    room.pipe(zinc,.936,.566,4.49,.936,.566,4.553,.0025)
    for rad,d,e,mat in ((.042,.619,.639,zinc),(.024,.637,.646,brass),(.013,.645,.662,ink)):
        tube(mat,point(.945,d,4.744),point(.945,e,4.744),rad,14)
    for y in (.427,.723):
        room.pipe(brass,.844,y,4.488,1.563,y,4.488,.003)
    for a in (.84,1.561):
        room.pipe(brass,a,.428,4.488,a,.72,4.488,.003)
    turned(ink,1.399,.566,[(4.484,.132),(4.491,.139),(4.502,.131),(4.533,.108),(4.583,.097)],18)
    turned(brass,1.399,.566,[(4.491,.14),(4.498,.136)],18)
    # Inset drawer with a single cup pull clear of the handwheel belt.
    room.B(lacquer,1.096,1.493,.485,.817,4.204,4.367)
    room.B(board,1.118,1.472,.816,.843,4.223,4.345)
    for u in (1.243,1.343):room.pipe(brass,u,.839,4.286,u,.88,4.286,.01)
    room.pipe(brass,1.24,.877,4.284,1.347,.877,4.284,.012)
    for i,color in enumerate(("8b3343","ba8b52","b9c1a9")):
        spool(1.176+i*.126,.773,4.454,color,.913+i*.11)
    room.pipe("deb679",1.301,.583,4.957,.933,.62,4.845,.0026)
    room.pipe("deb679",.933,.62,4.845,.934,.574,4.521,.0026)


def furnish(data):
    zone("Uphill")
    f=room
    b=f.B
    shears()
    tailor_table()
    # The counter and the adjusting treadle stay on the street. Folding
    # shutters stack to one side. The opening is clear behind the handwheel.
    b(oak,.186,2.63,-.272,.29,4.388,4.454)
    for u in (.267,1.774,2.598,4.017):
        b(lacquer,u-.047,u+.047,-.176,.108,4.431,6.269)
        b(brass,u-.031,u+.031,.105,.12,4.491,4.543)
    for h in (5.796,6.133):
        b(lacquer,.254,4.031,-.124,.116,h,h+.062)
    for k in range(8):
        a=.316+.456*k
        b(glass,a,a+.446,-.052,-.034,5.863,6.131)
        b(lacquer,a+.431,a+.466,-.079,.074,5.857,6.141)
    b(glass,1.828,2.571,-.049,-.025,4.477,5.793)
    for u in (.328,.386,.444):
        b(board,u,u+.046,-.256,.118,4.455,5.791)
        for z in (4.658,5.524):b(brass,u,u+.035,.111,.134,z,z+.058)
    b(teak,2.586,2.709,-.192,.109,3.661,4.493)
    # Recessed door leaf secured to the uphill return.
    b(oak,3.962,4.035,-1.227,-.138,3.711,5.791)
    b("415054",3.943,3.969,-1.104,-.266,4.472,5.679)
    b(glass,3.925,3.934,-1.097,-.284,4.486,5.661)
    for z in (3.982,4.247,4.987,5.316):
        b(board,3.926,3.958,-1.11,-.251,z,z+.052)
    f.pipe(brass,3.893,-1.054,4.559,3.893,-1.054,4.909,.021)
    for z in (4.561,4.91):f.pipe(brass,3.874,-1.054,z,3.964,-1.054,z,.02)
    for d in (.143,.234,.326):
        f.pipe(lacquer,2.72,d,3.702,4.007,d,3.702,.006)
    # Short, half-full outdoor cradle. The bolts rise from the sloping kerb.
    for u in (2.024,2.603):
        b(steel,u,u+.037,.086,.639,3.526,4.197)
    b(lacquer,2.025,2.632,.091,.634,3.546,3.626)
    for h in (3.638,4.13):
        b(board,2.044,2.617,.589,.632,h,h+.052)
    for j in range(3):
        cylinder(2.143+.179*j,.442,3.626,1.171+.122*sin(5.6*j),j+1,.008*cos(3*j))
        cylinder(2.144+.181*j,.224,3.626,1.359+.119*cos(8*j),j+4)
    # Staggered cabinets behind the sales opening. Keep a separate lit edge
    # and close the dead strip below the outside sill.
    b(tile,.236,4.118,-4.914,-4.882,3.696,4.63)
    b(wood,.267,4.082,-4.861,-4.487,3.692,4.546)
    for j in range(8):
        u=.286+j*.475
        for k in range(3):
            z=3.746+.254*k
            b(board,u,u+.446,-4.487,-4.458,z,z+.229)
            b(brass,u+.161,u+.283,-4.461,-4.43,z+.089,z+.14)
    for h in (4.54,5.891,6.348):
        b(lacquer,.279,4.093,-4.913,-4.464,h,h+.046)
    for u in (.292,1.89,3.998):
        b(teak,u,u+.066,-4.891,-4.469,4.58,6.359)
    for i in range(8):
        cylinder(2.12+i*.239,-4.606,4.589,1.068-.161*cos(i*2.649),i,.024*cos(i))
    for j in range(6):
        b(wood,.363,1.89,-4.86,-4.502,4.642+j*.209,4.673+j*.209)
        for i in range(3):
            a=.422+.486*i
            for k in range(2+(i+j)%2):
                z=4.676+j*.209+.051*k
                pad(cloth(i+j*3+k),-14.441,-14.111+.034*sin(5*i+k),a,a+.409+.018*sin(j),z,z+.048,.023)
    # A length rail and sample lengths span the south wall. Rear cabinets
    # are not used as fake mirrors or painted backgrounds.
    south=Front(-9.6,.225,pi)
    south.B(tile,.244,4.593,.005,.044,3.719,4.484)
    south.B(oak,.257,4.508,.023,.356,3.728,4.431)
    south.B(wood,.228,4.533,.012,.412,4.427,4.485)
    south.pipe(brass,.691,.219,5.846,4.197,.219,5.846,.023)
    for u in (.73,3.951):
        south.pipe(teak,u,.013,5.838,u,.303,5.838,.038)
        south.pipe(brass,u,.256,5.82,u,.036,6.011,.018)
    for i in range(5):
        drape(south,.839+i*.621,.21,5.849,(.446,.519,.565,.334,.454)[i],
              (.817,1.218,1.106,1.027,.889)[i],cloth(i))
    for i in range(8):spool(.561,-2.11-.144*i,4.487,bolts[i],1.32)
    inject(data,"Alarm",point(.476,-1.319,4.489),1.16,pi)
    inject(data,"Aloe",point(.493,-3.977,4.489),1.505,1.03)
    # North wall fitting curtain. Quiet, curved folds stop just off the floor.
    north=Front(-14.52,4.119)
    north.B(cream_tile,.45,4.291,0,.045,3.722,4.516)
    north.pipe(brass,.445,.336,6.046,2.924,.336,6.046,.024)
    for i in range(5):
        drape(north,.524+i*.461,.337,6.037,.454,2.142-.011*cos(i),cloth(7))
    # A short stool kept against the end panel leaves the entry clear.
    for a in (0,2*pi/3,4*pi/3):
        room.pipe(lacquer,1.148+.183*cos(a),-.293+.183*sin(a),3.69,
                  1.148+.107*cos(a),-.293+.107*sin(a),4.109,.022)
    turned(oak,1.148,-.293,[(4.097,.185),(4.121,.199),(4.143,.183)],18)
    for u in (.477,2.892):north.pipe(brass,u,.02,6.033,u,.342,6.043,.022)
    # Cornice and two bands of trim pick up the passage toward the slope.
    for d in (-1.041,-3.971):
        b(lacquer,.225,4.117,d-.061,d+.061,6.363,6.564)
    for z in (3.74,4.605,6.311):
        for u in (.233,4.046):b(teak,u,u+.063,-4.912,-.218,z,z+.039)
    form(2.32,-.38)
    workbench(data)
    for u,d,h,r in ((2.14,-1.762,5.87,.216),(2.153,-3.91,5.936,.193),
                    (3.353,-.86,6.024,.159),(.733,-3.186,5.576,.141)):
        pendant(u,d,h,r)
