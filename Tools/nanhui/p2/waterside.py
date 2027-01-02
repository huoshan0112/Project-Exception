"""The riverward end of the 05B bypass. The stairs and gate remain public."""
from street import *

pale=finish("e4dfd1",0,.31,2.17)
granite=finish("8c887d",2,.64,1.585)
blue=finish("22525b",4,.15,2.31)
patina=finish("967248",-2)

def slip_stair():
    # The stair fans toward the water. Its walking surface and the visible nosings
    # share a profile, so the broad outer landing can be walked on too.
    zone("SlipStair")
    def point(t):
        return (7.802-1.474*t*t,10.85+6*t,H*(1-t))
    def side(t,dx,dz):
        x,y,z=point(t)
        return x+dx,y,z+dz
    def guard(t):
        return side(t,.106,.857)
    # Low retaining wedge between the two independent stair runs. The original
    # half-flight used to penetrate the new curved wall by as much as 40 cm.
    for i in range(11):
        y=10.963+.277*i
        h=max(.017,M-.56*(y-11))
        x=point((y-10.85)/6)[0]
        X=point((y+.277-10.85)/6)[0]
        prism(granite,[(7.16,y),(x-.157,y),(X-.157,y+.277),(7.16,y+.277)],-.073,h+.36,True)
    for i in range(20):
        t=i/20;u=(i+1)/20
        x,y,z=point(t);X,Y,Z=point(u)
        right=10.388
        poly=[(x,y),(right,y),(right,Y),(X,Y)]
        prism(None,poly,-.14,[z,z,Z,Z],True)
        h=(z+Z)*.5
        prism(granite,poly,h-.171,h)
        prism(limestone,[(X,Y-.024),(right,Y-.024),(right,Y+.007),(X,Y+.007)],h-.046,h+.002)
        # Offset the tread joints.
        for j in range(1,4):
            a=x+(right-x)*(j-.26*(i%2))/4
            box("58534b",a,a+.006,y+.005,Y-.028,h+.001,h+.003)
        # Continuous low parapet and inclined stone cap.
        prism(pale,[(x-.22,y),(x+.016,y),(X+.016,Y),(X-.22,Y)],-.081,[z+.916,z+.916,Z+.916,Z+.916],True)
        for a,b,m in ((.909,.956,limestone),(.828,.863,patina)):
            l=[side(v,d,a) for v,d in ((t,-.259),(t,.033),(u,.033),(u,-.259))]
            r=[(xx,yy,zz+b-a) for xx,yy,zz in l]
            face(m,r);face(m,l[::-1])
            for j in (0,1,2,3):
                if (j==0 and i!=0) or (j==2 and i!=19):continue
                face(m,[l[j-1],l[j],r[j],r[j-1]])
        tube(zinc,guard(t),guard(u),.031,10,caps=False)
        if i%4==0 or i==19:
            tube(zinc,side(t,-.033,.723),side(t,.106,.724),.017)
            tube(zinc,side(t,.106,.717),guard(t),.016)
            tube(patina,side(t,-.016,.723),side(t,.03,.723),.04)
    for t in (0,1):
        x,y,z=guard(t)
        tube(zinc,(x,y,z),side(t,-.061,.857),.032)
    tube(zinc,(10.192,10.85,H+.873),(10.192,16.85,.873),.035,12)
    for i in range(6):
        y=10.85+i*1.2
        z=H*(1-i/5)+.87
        tube(zinc,(10.194,y,z),(10.343,y,z),.028)
        tube(patina,(10.324,y,z),(10.385,y,z),.051)
    # Planted shoulder, below the other flight and clear of its landing.
    for i in range(8):
        t=.671+i*.04
        x,y,z=point(t)
        X,Y,Z=point(t+.04)
        prism(stone,[(x-.821,y),(x-.191,y),(X-.191,Y),(X-.821,Y)],-.04,.419,True)
        prism("493d28",[(x-.751,y),(x-.221,y),(X-.221,Y),(X-.751,Y)],.416,.432)
        if i%2==0:
            foliage(x-.511,y+.09,.417,.483+.138*sin(i))
    box(stone,5.637,6.137,16.784,16.892,0,.407)
    for i in range(3):
        x=7.72+i*.743
        for j in (0,1):
            tube("d1ae71",(x,17.098+j*.074,.001),(x+.61,17.098+j*.074,.001),.012,6)

def gallery():
    # A real service gallery behind dark steel glazing. The bypass stays outside.
    zone("DryGallery")
    # Set the end pier back so the 10 m turn clears a 52 cm capsule in both directions.
    f=Front(7.63,9.412,-pi/2)
    f.B(pale,.034,11.985,-1.474,-1.31,H,6.36,True)
    f.B(granite,.009,11.986,-1.334,.053,H,3.993,True)
    f.B(pale,.019,11.992,-1.322,.028,6.097,6.36,True)
    f.B(teak,.021,11.983,-1.292,.124,3.974,4.051)
    for j in range(5):
        u=.014+j*2.945
        f.B(pale,u,u+.195,-1.324,.081,3.973,6.146,True)
        # Wide chamfered pilasters avoid a comb of subpixel strips across the road.
        x,y=f.xy(u+.097,.091)
        pad(pale,x-.028,x+.036,y-.079,y+.079,3.988,6.145,.021)
        f.B(granite,u-.008,u+.211,.034,.127,3.971,4.133)
        f.B(limestone,u-.017,u+.223,.043,.139,5.927,6.066)
        if j==4:continue
        a=u+.203
        f.B(blue,a,a+2.741,-.023,.047,4.054,4.126)
        f.B(glass,a,a+2.741,-.084,-.066,4.125,6.097,True)
        for z in (5.683,6.031):
            f.B(blue,a,a+2.753,-.133,.017,z,z+.059)
        for x in (a+.02,a+.79,a+1.953,a+2.719):
            f.B(blue,x-.022,x+.023,-.152,.033,4.098,6.092)
        f.B(wood,a+.238,a+2.416,-.81,-.36,5.973,6.091)
        f.B(finish("f5d6a2",-5,1.11),a+.416,a+2.279,-.727,-.444,5.953,5.977)
        f.B(blue,a+.199,a+2.464,-.369,-.303,5.894,6.095)
        f.B("aba181",a+.087,a+2.642,-1.309,-1.263,4.133,5.942)
        if j%2:
            # A half-hull on a cradle, seen against the shed's ribbed back wall.
            f.B(teak,a+.251,a+2.478,-.991,-.451,4.141,4.22)
            for i in (a+.877,a+1.803):
                f.B(brass,i,i+.042,-.704,-.615,4.189,4.346)
            def hull(level,width,z):
                return [(*f.xy(a+1.361+v*level,-.647+w*width),z) for v,w in
                        ((-1,0),(-.788,1),(.672,1),(1,0),(.672,-1),(-.788,-1))]
            lower=hull(.74,.063,4.312)
            for v,w,h,m in ((.946,.132,4.437,teak),(1.073,.157,4.514,blue),(1.082,.159,4.557,cream)):
                upper=hull(v,w,h)
                for k in range(6):face(m,[lower[k-1],lower[k],upper[k],upper[k-1]])
                lower=upper
            face(wood,upper)
            f.B(cream,a+.672,a+1.98,-.774,-.52,4.555,4.775)
            for i in range(10):
                x=a+.698+.128*i
                f.B(ink,x,x+.106,-.571,-.511,4.598,4.742)
            f.B(blue,a+.575,a+2.066,-.819,-.487,4.774,4.807)
            f.B(cream,a+1,a+1.416,-.726,-.553,4.809,4.977)
            f.B(orange,a+1.614,a+1.714,-.712,-.572,4.803,5.047)
            f.pipe(brass,a+.721,-.659,4.803,a+.721,-.659,5.221,.009)
            f.B("364947",a+.813,a+1.887,-.412,-.379,4.119,4.241)
        else:
            for k in range(3):
                v=a+.092+k*.865
                f.B(teak,v,v+.773,-1.276,-1.198,4.471,5.595)
                f.B("deceab",v+.044,v+.729,-1.203,-1.194,4.514,5.551)
                for i in range(8):
                    f.B("48686a",v+.114,v+.14+i*.069,-1.193,-1.185,4.708,4.79+.089*sin(i+k)+.13)
            f.plant(a+.662,-.488,4.061,.202)
            f.B(wood,a+1.214,a+2.534,-1.124,-.414,4.058,4.442)
            for k in range(4):
                f.B(("867453","5b7961","e4d5b8","e4d5b8")[k],a+1.42+.196*k,a+1.61+.196*k,-.917,-.568,4.445,4.66+.061*sin(k))
    # Display return at the top of the slip stair. It reads from the dock below.
    end=Front(9.079,9.406,pi)
    end.B(blue,.085,1.385,.013,.067,3.874,5.961)
    end.B("e7d6ad",.14,1.325,.067,.075,4.052,5.808)
    for i in range(8):
        end.B("61757a",.261,.63+.456*cos(i*.47)**2,.075,.084,4.23+i*.091,4.253+i*.091)
    for k in range(3):
        end.B((cream,"976243","31464a")[k],.256,1.201,.075,.089,5.23+.137*k,5.303+.137*k)
    for y in (-1.47,5.695,8.761):pot(7.1,y,3.365,.284)

def wing():
    # Replace the duplicate residential block with a low, set-back port office.
    # The return is beyond the public boundary. Keep the lower shoreline continuous.
    zone("Porters")
    box(flood,22.974,36.14,-3.6,25.61,-1.51,-.026)
    box(granite,23.991,35.93,19.86,25.573,-.041,.001)
    box(pale,25.02,34.88,-2.8,17.52,-.3,5.153,True)
    box(granite,23.014,25.042,-2.81,13.44,-.41,3.027,True)
    box(blue,25.963,34.317,17.38,19.879,-.021,3.295,True)
    # Storage racks and sliding sash behind the glazing. Retain a clear gap at the corner.
    for x in (26.338,29.162,31.969):
        box(teak,x,x+2.31,19.827,20.167,.574,2.528)
        for j in range(4):
            z=.679+j*.443
            box(wood,x-.043,x+2.371,19.83,20.363,z,z+.057)
            for k in range(6):
                u=x+.089+k*.36
                box(("6c8a82","ceae79","b07748")[(j+k)%3],u,u+.323,20.161,20.31,z+.063,z+.301)
                box("e3dac4",u+.084,u+.21,20.281,20.318,z+.149,z+.198)
        tube(ink,(x+1,20.479,3.035),(x+1,20.479,2.544),.011)
        tube(blue,(x+1,20.479,2.47),(x+1,20.479,2.573),.172,16,.05)
        tube(shine,(x+1,20.479,2.447),(x+1,20.479,2.478),.111,12)
        box(wood,x-.242,x+2.231,20.964,21.43,.968,1.054)
        box(steel,x-.19,x+2.199,20.967,21.386,.471,.969)
    pot(25.854,21.066,.51,.411)
    for x in (24.948,25.194):
        for y in (17.981,18.851,19.776):
            box(wood,x,x+.195,y,y+.631,.584,1.751)
            for j in range(5):
                box("a68053",x-.041,x+.012,y,y+.63,.619+.227*j,.655+.227*j)
    # Continue the quay edge past the boundary to prevent a cut-off walkway.
    box(pale,33.672,35.37,21.609,25.567,0,2.631)
    for x in (33.73,34.43,35.21):
        box(blue,x,x+.111,21.573,25.584,.052,2.77)
    box(steel,33.34,35.837,21.423,25.727,2.751,2.917)
    for y in (21.09,22.28,23.66,25.04):
        tube(steel,(23.879,y,0),(23.879,y,.922),.04,10)
    for z in (.234,.891):
        tube(steel,(23.879,21.09,z),(23.879,25.512,z),.029)
    # Small radiused return of the eaves and the inset corner, following the main ribbon.
    def outline(r):
        return [(25.611-r,13.51),(35.316,13.51),(35.316,20.875+r)]+[
            (25.611-r*sin(i*pi/24),20.875+r*cos(i*pi/24)) for i in range(13)]
    for r,z,Z,m in ((1.093,0,.36,granite),(.88,.36,.504,limestone),(1.848,3.041,3.136,patina),
                    (1.88,3.136,3.55,pale),(1.83,3.555,3.604,limestone),
                    (.716,3.605,4.051,blue),(.831,5.727,5.94,limestone),(.921,5.94,6.021,steel)):
        prism(m,outline(r),z,Z)
    for r,base,head,frame in [(.814,.495,3.059,steel),(.412,4.011,5.791,blue)]:
        rim=outline(r)
        for a,b in list(zip(rim,rim[1:]+rim[:1]))[2:]:
            length=hypot(a[0]-b[0],a[1]-b[1])
            n=max(1,round(length/.901))
            beam(glass,a,b,.016,base,head)
            for h in (base,head-.42,head-.047):
                beam(frame,a,b,.094,h,h+.049)
            if length<.2:continue
            for j in range(n):
                x=a[0]+(b[0]-a[0])*j/n
                y=a[1]+(b[1]-a[1])*j/n
                box(frame,x-.041,x+.041,y-.047,y+.047,base,head)
    # Adjustable teak fins shade the deep horizontal window. Three unequal banks.
    box("244748",25.873,34.879,14.33,20.148,4.03,5.76)
    for start,count,a in ((25.946,8,.57),(29.86,5,-.84),(32.27,10,.28)):
        for i in range(count):
            x=start+i*.238
            beam(wood,(x,21.396),(x+.296*sin(a),21.396+.296*cos(a)),.05,4.029,5.862)
    for x in (24.192,28.72,33.84):
        tube(blue,(x,21.982,.011),(x,21.982,3.082),.088,12)
        tube(brass,(x,21.982,.007),(x,21.982,.193),.118,12)
    # Rail, a step in the roofline and a louvred equipment enclosure.
    for h in (3.804,4.336):
        beam(steel,(25.456,22.456),(35.105,22.456),.042,h,h+.032)
    for i in range(16):
        x=25.478+.637*i
        box(blue,x,x+.023,22.431,22.475,3.597,4.377)
    box(blue,29.432,33.72,15.02,19.86,6.01,6.967)
    for i in range(6):box(pale,29.329,33.835,19.833,19.968,6.107+.132*i,6.179+.132*i)
    for i in range(3):
        x=25.464+3.184*i
        edge(wood,x,x+2.49,23.112,23.683,.35,.443)
        for u in (x+.16,x+2.12):box(blue,u,u+.145,23.182,23.606,0,.356)
        pot(x+2.786,23.386,.009,.291)
    for h in (.173,.652,1.012):
        tube(steel,(23.51,25.54,h),(35.78,25.54,h),.032)
    for x in range(24,36):
        tube(steel,(x,25.54,.001),(x,25.54,1.018),.034)
    # Close the western side of the service yard behind the pier.
    box(pale,23.083,25.21,12.81,13.51,.01,2.884)
    for i in range(6):
        y=13.64+1.31*i
        tube(steel,(23.02,y,0),(23.02,y,1.042),.032)
    for h in (.24,.63,1.024):
        tube(zinc,(23.02,13.385,h),(23.02,20.18,h),.028)

def canopy():
    zone("Pier")
    # Two separate warm metal soffits, not emissive slabs. Recessed service hatches.
    for y in (14.132,18.466):
        for x in (13.567,15.167,16.767,18.367,19.967,21.567,23.167):
            if y>18 and x>22:continue
            tube(patina,(x,y,3.011),(x,y,3.068),.115,16)
            tube(shine,(x,y,3.004),(x,y,3.018),.084,14)
    for x in (13.312,18.916,22.687):
        y=15.176
        box("6e6655",x,x+.69,y,y+.68,3.046,3.068)
        box(limestone,x+.014,x+.676,y+.014,y+.666,3.039,3.053)
        for u in (x+.049,x+.643):
            for v in (y+.043,y+.637):
                tube(ink,(u,v,3.027),(u,v,3.043),.014,6)
    # Curved canopy on the upper approach; vision slit and a continuous brass drip.
    for i in range(16):
        a=pi*i/32;b=pi*(i+1)/32
        def pt(t,r):return 6.351-r*cos(t),-2.237-r*sin(t)
        p,q=pt(a,1.526),pt(b,1.526)
        for z,Z,m,w in ((6.386,6.491,orange,.096),(6.492,6.817,pale,.142),
                        (6.814,6.921,blue,.09),(6.914,7.183,limestone,.141)):
            beam(m,p,q,w,z,Z)
    for z,Z,m,w in ((6.399,6.491,orange,.072),(6.486,6.786,pale,.108),
                    (6.784,6.911,blue,.06),(6.91,7.134,limestone,.1)):
        beam(m,(4.825,-2.237),(4.825,8.393),w,z,Z)
    box(pale,4.866,5.059,-2.234,8.384,6.441,6.739)
    for i in range(8):
        y=-1.754+i*1.346
        box(pale,4.843,5.041,y,y+.104,6.727,7.109)
    for i in range(4):
        x=14.63+1.923*i
        tube(blue,(x,18.486,3.97),(x,18.486,9.227),.061,10)
        for h in (4.814,7.272,8.823):tube(brass,(x,18.486,h),(x,18.486,h+.111),.079,10)


def bridge_turn(clay):
    # Turn the last glazed bay onto the existing roof. Keep the through
    # line at y=9.55, with an independent opening facing the stair landing.
    # Each run has a continuous corner, no coincident caps on the returns.
    zone("Concourse")
    points=[(5.14,8.5),(5.14,7.49),(5.14,6.48),(5.14,5.47)]
    points.extend((6.04-.90*cos(i*pi/8),5.47-.90*sin(i*pi/8)) for i in range(1,5))
    points.extend([(6.73,4.57),(7.42,4.57),(8.11,4.57),(8.11,5.216)])
    # Solid spandrel and smoke vents share their mitres with the glazing.
    thickness=[]
    for a,b in zip(points,points[1:]):
        dx=b[0]-a[0]
        dy=b[1]-a[1]
        thickness.append((dy/hypot(dx,dy),-dx/hypot(dx,dy)))
    def inset(w):
        line=[]
        for i,(x,y) in enumerate(points):
            v=thickness[max(0,i-1)]
            u=thickness[min(i,len(points)-2)]
            c=w/(1+u[0]*v[0]+u[1]*v[1])
            line.append((x+c*(u[0]+v[0]),y+c*(u[1]+v[1])))
        return line
    def band(m,lo,hi,offset,width):
        a,b=inset(offset+width),inset(offset-width)
        for i in range(1,len(points)):
            poly=[a[i-1],a[i],b[i],b[i-1]]
            if m==glass:
                # One sheet, visible from either side. Leave every pane
                # edge inside a post and avoid stacking semi-transparent caps.
                p,q=points[i-1],points[i]
                plane=[(*p,lo),(*q,lo),(*q,hi),(*p,hi)]
                face(m,plane)
                face(m,plane[::-1])
            else:
                bottom=[(*v,lo) for v in poly]
                top=[(*v,hi) for v in poly]
                face(m,bottom[::-1])
                face(m,top)
                ends=[0,2]
                if i==1:ends.append(3)
                if i==len(points)-1:ends.append(1)
                for k in ends:
                    j=(k+1)%4
                    face(m,[bottom[k],bottom[j],top[j],top[k]])
    for a,b in zip(points,points[1:]):
        beam(None,a,b,.17,U,9.44,True)
    box(None,5.175,5.889,5.476,8.26,U,7.826,True)
    box(None,6.066,7.913,4.614,5.219,U,7.331,True)
    box(blue,7.652,8.16,8.374,8.542,U,9.431,True)
    if clay:
        band(steel,U,7.22,0,.072)
        band(glass,7.22,9.44,0,.012)
        return
    band(blue,6.709,7.183,0,.071)
    band(patina,7.183,7.219,0,.082)
    band(glass,7.219,9.375,0,.013)
    for z,h in ((7.221,.058),(8.762,.072),(9.374,.067)):
        band(steel,z,z+h,0,.053)
    for x,y in points:
        box(blue,x-.041,x+.041,y-.041,y+.041,U,9.46)
    # A projecting light shelf follows the rounded glazing, echoing the
    # larger curve of the ferry canopy. The brass lip faces the old street.
    roof=inset(.217)
    roof[0]=(roof[0][0],8.418)
    # Mullion lines split the panes. Do not triangulate collinear roof edges.
    roof=[roof[0],*roof[3:8],roof[10],(8.327,8.418)]
    prism(blue,roof,9.434,9.561)
    band(patina,9.459,9.506,.219,.009)
    # Do not leave a transverse mullion through the walking line.
    box(blue,5.105,8.163,8.375,8.51,9.207,9.442)
    box(blue,8.044,8.155,5.128,8.492,9.121,9.441)
    box(wood,7.677,8.12,8.321,8.382,7.33,8.978)
    box(pale,7.699,8.089,8.308,8.322,7.395,8.916)
    # Narrow teak battens and two shaded light boxes. The void between
    # ceiling and transom lets the player see daylight around the corner.
    for j in range(16):
        y=4.797+.226*j
        start=5.233+max(0,5.44-y)**2
        box(wood,start,8.032,y,y+.123,9.384,9.435)
    for y in (5.67,7.482):
        box(steel,5.684,7.696,y-.083,y+.083,9.263,9.396)
        box(finish("ffdf9e",-5,1.72),5.739,7.641,y-.071,y+.071,9.248,9.265)
    # Wait for the ferry facing the old town. The bench does not extend
    # into the corner planter or across the opening onto the roof.
    for x in (6.206,7.656):
        for y in (4.779,5.132):
            box(blue,x-.036,x+.036,y-.032,y+.032,U,7.133)
        box(steel,x-.042,x+.042,4.698,5.208,7.071,7.139)
        beam(steel,(x,4.727),(x+.062,4.727),.044,7.095,7.618)
    for j in range(5):
        y=4.741+.093*j
        edge(wood,6.091,7.851,y,y+.084,7.131,7.184,.012)
    for j in range(3):
        h=7.293+.112*j
        box(teak,6.107,7.86,4.723,4.786,h,h+.093)
    # A dark sill doubles as the planter trough. Preserve the long view
    # to the banyan over the shorter leaves nearest the bridge.
    box(blue,5.213,5.786,5.672,8.203,U,7.193)
    box(teak,5.192,5.809,5.643,8.224,7.186,7.273)
    box("43372a",5.246,5.747,5.705,8.181,7.272,7.281)
    for y,scale in ((5.913,.641),(6.473,.819),(7.083,.423),(7.79,.347)):
        foliage(5.486,y,7.279,scale)
    tube(brass,(5.291,5.587,7.966),(5.291,8.296,7.966),.032,10)
    for y in (5.635,7.474,8.19):
        tube(brass,(5.163,y,7.966),(5.303,y,7.966),.024)
    # The enamel pier name is readable from the external stairs. Strokes
    # are flat painted faces with overlapping joins from the same glyph set.
    signpost=Front(7.894,8.288)
    for j,ch in enumerate("江湾渡口"):
        for stroke in glyph[ch].split():
            line=[(7.767+int(x)*.028,8.299,8.528-j*.289-int(z)*.027)
                  for x,z in zip(stroke[::2],stroke[1::2])]
            for a,b in zip(line,line[1:]):
                if a==b:continue
                dx,_,dz=norm(sub(b,a))
                u=mul((dz,0,-dx),.0104)
                v=mul((dx,0,dz),.006)
                p,q=sub(a,v),add(b,v)
                face(blue,[add(p,u),add(q,u),sub(q,u),sub(p,u)])
    # A brass roundel with two waves and a little ferry silhouette.
    tube(patina,(7.894,8.302,8.738),(7.894,8.291,8.738),.132,24)
    tube(blue,(7.894,8.292,8.738),(7.894,8.282,8.738),.116,24)
    for z,w,h in ((8.679,.067,.012),(8.715,.079,.021),(8.751,.047,.033),(8.794,.014,.011)):
        signpost.B(cream,-w,w,.005,.014,z,z+h)
    # Inset bands frame the landing at the stair head. The walking surface
    # remains one level. Terminate both edges before the stair void.
    for a,b in [((5.319,-3.226),(5.319,4.191)),((5.369,4.226),(8.394,4.226)),
                ((8.417,4.249),(8.417,5.176)),((8.42,5.216),(9.474,3.092)),
                ((9.51,3.071),(12.034,3.071)),((12.061,3.089),(12.271,3.431)),
                ((12.292,3.461),(12.292,10.599)),((12.272,10.646),(7.878,10.646))]:
        beam(granite,a,b,.123,U-.012,U+.005)
    for y in (4.112,8.289):
        box(blue,5.299,8.31,y,y+.04,U-.012,U+.004)
    for x in (5.161,7.653):
        box(patina,x-.028,x+.031,8.56,10.709,U-.011,U+.004)
