"""Canvas and awning workshop at the head of the freight ramp.

All heights are relative to the high street. The passage out to the
service counter is carried on steel brackets above the lower quay.
"""
from math import sin, cos, pi
from mathutils.bvhtree import BVHTree

# The wall of the back room is set east of the canopy. West of it,
# three different depths serve the door, bench and shuttered store.
BACK = 30.16
EDGE = 27.04
END = 18.47


def workshop(g,worktop):
    assert g.ZONE == 'Freight'

    def panel(m,x,u,y,v,z,h,solid=False):
        g.box(m,x,u,y,v,z,h,solid)
    def bar(m,p,q,r=.019,n=6):
        g.bar(m,p,q,r,n)
    def plane(m,pts):
        g.put('Freight_'+m,pts,[tuple(range(len(pts)))])
    def skin(m,pts):
        # Counter cloth, roof returns and thin curtains need both faces.
        plane(m,pts)
        plane(m,list(reversed(pts)))

    # The salt-stained masonry carries the floor, but no wall across
    # the opening from the bench. Keep the lower street continuous.
    panel('Salt',28.71,BACK,14.15,21,g.LOW-.4,-.12,True)
    panel('Sill',28.71,BACK,14.15,21,-.128,0,True)
    deck=[(EDGE,15.26),(28.71,15.26),(28.71,END),(27.61,END),(EDGE,17.90)]
    g.loft('Lintel',deck,-.146,0,True)
    # A cement nosing and a reclaimed pipe rail follow the chamfer.
    rim=[deck[0],deck[4],deck[3],deck[2]]
    for i,(p,q) in enumerate(zip(rim,rim[1:])):
        g.edge('Sill',p,q,.113,-.166,.049)
        g.edge(None,p,q,.099,-.085,1.08,True)
        for z,r in ((.18,.019),(.846,.023),(1.057,.036)):
            bar('Oak' if z>1 else 'Iron',(*p,z),(*q,z),r,8)
        n=(12,4,6)[i]
        for j in range(n):
            x=p[0]+(q[0]-p[0])*j/n
            y=p[1]+(q[1]-p[1])*j/n
            post=j%6==0
            bar('Iron',(x,y,.041),(x,y,1.059 if post else .853),.032 if post else .014)
            if post:bar('Rust',(x,y,.029),(x,y,.138),.058)
    for y in (15.61,16.98,18.255):
        x=27.548 if y>18 else 27.09
        panel('Iron',x,28.639,y-.047,y+.047,-.272,-.141)
        bar('Iron',(28.562,y,-.872),(x+.172,y,-.21),.052)
        panel('Rust',28.455,28.679,y-.106,y+.106,-.966,-.172)
    # A boarded threshold is set back from the facade. It leads to the
    # cutting room. Only the public side of the door is open in this build.
    panel('Brick',28.667,BACK,13.33,14.231,0,3.04,True)
    panel('Oak',29.397,BACK,14.223,15.23,0,2.895,True)
    panel('Coal',29.372,29.416,14.235,15.133,.074,2.721)
    panel('Sill',29.182,29.407,14.228,15.169,.002,.066)
    for j in range(2):
        a=14.245+j*.436
        panel('Oak',29.329,29.381,a,a+.422,.081,2.239)
        panel('Red',29.303,29.355,a+.046,a+.368,.168,.781)
        panel('Dust' if j==1 else 'Window',29.306,29.342,a+.037,a+.383,.92,2.122)
        for z in (.847,1.817):
            panel('Ink',29.272,29.337,a,a+.424,z,z+.052)
        u=a+(.366 if j==0 else .063)
        bar('Brass',(29.242,u,.883),(29.242,u,1.115),.023)
        for z in (.892,1.105):
            bar('Brass',(29.236,u,z),(29.327,u,z),.024)
    for j in range(6):
        a=14.248+j*.167
        panel('Edge',29.315,29.381,a,a+.026,2.245,2.677)
    panel('Salt',28.688,BACK,15.127,15.32,0,3.112,True)
    panel('Lintel',28.62,BACK,13.379,18.507,2.723,3.046)
    # Loom rolls lie along the cutting table, some uncased and some
    # already packed. A high window lights the wall rack behind them.
    panel('Salt',30.105,BACK,15.303,18.307,0,2.825)
    panel('Iron',30.06,30.117,15.388,18.21,1.958,2.612)
    for j in range(5):
        a=15.438+j*.546
        panel('Dust' if j%3 else 'Window',30.043,30.088,a,a+.496,2.016,2.561)
    for z in (.938,1.402,1.837):
        panel('Oak',29.689,30.141,15.319,18.31,z,z+.051)
    for y in (15.461,16.736,18.173):
        panel('Ink',29.761,29.83,y-.029,y+.029,.457,1.943)
    # Coarse canvas comes in folded lengths. Keep a curved, doubled
    # hem facing the customer and let the folds sag between the ties.
    def cloth(m,x,y,z,width,depth,h,skew):
        profile=[(depth,0),(.037,0),(.012,.042),(.001,.23),(0,.57),
                 (.006,.845),(.02,.986),(.06,1),(depth,.912)]
        pts=[]
        for j in range(7):
            t=j/6
            curl=.007*sin(2*pi*t+z)+.006*cos(t*4*pi+x)
            for dx,lift in profile:
                pts.append((x+dx+t*skew+curl,y+width*t+.033*dx,
                            z+h*lift+curl*.21+.004*sin(7*t+dx*8)))
        n=len(profile)
        faces=[]
        for j in range(6):
            for i in range(n):
                a=j*n+i
                b=j*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
        # Only reverse the profile at the near edge. The outer bend
        # of the folded fabric is seen from the west.
        faces.extend([tuple(reversed(range(n))),tuple(range(n*6,n*7))])
        g.put('Freight_'+m,pts,faces)
        for j in range(6):
            a,b=pts[n*j+3],pts[n*(j+1)+3]
            plane('Seam',[(u-.002,v,w+.008) for u,v,w in (a,b)]+
                         [(u-.002,v,w+.002) for u,v,w in (b,a)])
    # Roll widths vary. Two partial bolts are stored above a pair of
    # full ones. The fibreboard cores have recessed ends.
    def bolt(m,x,y,z,r):
        count=16
        rings=[(30.094,r),(x+.016,r),(x,r*.97),(x-.004,r*.8),
               (x-.006,r*.48),(x-.01,.032),(x-.011,.021),(x+.068,.021)]
        pts=[]
        for u,rad in rings:
            for j in range(count):
                t=2*pi*j/count
                k=rad*(1+.023*sin(t*3+z*13)+.017*cos(t*4+y*2))
                pts.append((u,y+k*cos(t),z+k*sin(t)))
        for j,shade in enumerate((m,m,'Selvedge','Linen','Edge','Twine','Ink')):
            base=j*count
            faces=[(i,i+count,(i+1)%count+count,(i+1)%count) for i in range(count)]
            g.put('Freight_'+shade,pts[base:base+2*count],faces)
        bar('Coal',(x+.056,y,z),(x+.072,y,z),.023,8)
    bolt('Sea',29.714,15.641,1.135,.146)
    bolt('Linen',29.783,15.951,1.134,.145)
    bolt('Indigo',29.675,16.221,1.093,.104)
    bolt('Red',29.717,16.483,1.129,.14)
    bolt('Oak',29.802,17.041,1.105,.116)
    bolt('Straw',29.752,17.324,1.125,.136)
    bolt('Sea',29.676,17.625,1.123,.134)
    bolt('Indigo',29.806,17.916,1.12,.131)
    bolt('Linen',29.701,17.464,1.296,.092)
    bolt('Twine',29.742,17.782,1.295,.096)
    for i,y in enumerate((15.574,16.381,17.571)):
        panel('Paper',29.665,29.691,y,y+.143,.903,.991)
        panel('Red',29.661,29.669,y+.016,y+.066,.923,.94)
    for j in range(3):
        a=15.423+j*.923
        for i in range((3,2,4)[j]):
            x=29.724+.024*((i+j)%3)
            cloth(('Linen','Indigo','Straw','Sea')[(i+j)%4],x,a+.022*i,1.456+i*.084,
                  .761-i*.028,.344,.085,.028*(-1)**j)
    # The counter stops at the wall, outside the guard rail's end.
    panel('Oak',28.759,29.226,15.32,18.322,0,.885,True)
    panel('Iron',28.719,28.78,15.31,18.344,.006,.133)
    for j in range(14):
        a=15.336+j*.212
        panel('Ink' if j%6 else 'Oak',28.726,28.765,a,a+.205,.125,.854)
    # Reuse the depot table grid for contact under tools and folded cloth.
    worktop('Edge',-.056,.616,-5.016,-1.972,.836,.923,10,48)
    panel('Brass',28.636,28.659,15.382,18.182,.851,.867)
    panel('Salt',28.684,BACK,18.306,18.519,0,3.125,True)
    panel('Salt',28.703,BACK,18.518,21,0,3.062,True)
    # A hand-operated cast iron eyelet press. The curved back leaves
    # room to feed the canvas under the die. Hinge, pin and hand lever
    # are on the operator's side of the worktop.
    x,y=28.983,15.808
    # Cast base with four through bolts, a raised step and rounded toe.
    foot=[(-.166,-.071),(-.139,-.114),(.142,-.114),(.182,-.07),
          (.182,.07),(.142,.114),(-.139,.114),(-.166,.071)]
    for m,scale,a,b in [('Foot',1.,.923,.946),('Enamel',.93,.946,.97)]:
        g.loft(m,[(x+u*scale,y+v*scale) for u,v in foot],a,b)
    for dx in (-.105,.112):
        for dy in (-.068,.068):
            bar('Zinc',(x+dx,y+dy,.969),(x+dx,y+dy,.981),.022,10)
            bar('Iron',(x+dx,y+dy,.981),(x+dx,y+dy,.999),.014)
    # Sweep an oval rib along the casting. Carry the spine onto the die
    # holder and set the arm between the two pivot ears.
    spine=[(.082,.963,.073),(.092,1.015,.058),(.126,1.096,.041),
           (.134,1.171,.037),(.114,1.237,.04),(.08,1.271,.041),
           (.025,1.289,.037),(-.071,1.292,.039)]
    points,faces=[],[]
    for i,(u,h,r) in enumerate(spine):
        a=spine[max(0,i-1)]
        b=spine[min(i+1,len(spine)-1)]
        dx,dz=b[0]-a[0],b[1]-a[1]
        length=(dx**2+dz**2)**.5
        for j in range(12):
            t=j*pi/6
            points.append((x+u+dz/length*r*cos(t),y+.78*r*sin(t),h-dx/length*r*cos(t)))
            if i:
                m=12*(i-1)+j
                n=12*(i-1)+(j+1)%12
                faces.append((m,n,n+12,m+12))
    g.put('Freight_Enamel',points,faces)
    def die(m,a,b,r):
        bar(m,(x-.078,y,a),(x-.078,y,b),r,14)
    die('Foot',.961,.991,.068)
    die('Zinc',.991,1.017,.052)
    die('Brass',1.017,1.025,.04)
    die('Foot',1.201,1.34,.051)
    die('Zinc',1.19,1.214,.054)
    die('Brass',1.106,1.365,.023)
    die('Zinc',1.064,1.11,.031)
    die('Foot',1.054,1.066,.024)
    for k in range(5):
        z=1.112+k*.014
        die('Iron',z,z+.006,.032)
    for d in (-.034,.034):
        panel('Enamel',x-.129,x-.031,y+d-.015,y+d+.015,1.308,1.399)
    bar('Zinc',(x-.081,y-.066,1.374),(x-.081,y+.066,1.374),.022,10)
    for v in (-.066,.066):
        bar('Brass',(x-.081,y+v-.008,1.374),(x-.081,y+v+.008,1.374),.017)
    bar('Iron',(x-.085,y,1.365),(x+.184,y,1.574),.016,8)
    bar('Brass',(x+.148,y,1.546),(x+.183,y,1.573),.023,10)
    bar('Oak',(x+.183,y,1.573),(x+.317,y,1.677),.03,12)
    bar('Ink',(x+.312,y,1.673),(x+.328,y,1.685),.022,10)
    for j in range(3):
        cloth(('Indigo','Red','Linen')[j],28.727+.025*j,16.157+.014*j,.926+.058*j,
              .483-j*.012,.432,.059,.022*(-1)**j)
    # A bound repair ticket sits on this order, apart from the stock.
    for y in (16.298,16.311):
        panel('Twine',28.751,29.221,y,y+.009,1.109,1.117)
        bar('Twine',(28.719,y+.006,.924),(28.753,y+.006,1.114),.006,5)
    panel('Paper',28.814,29.019,16.228,16.38,1.101,1.111)
    for j,w in enumerate((.077,.103,.069)):
        panel('Ink',28.933-j*.024,28.938-j*.024,16.243,16.243+w,1.111,1.1125)
    panel('Red',28.84,28.877,16.31,16.351,1.111,1.113)
    # The inlaid rule is flush with the customer's edge of the table.
    panel('Ochre',28.677,28.726,15.447,16.805,.923,.926)
    for i in range(68):
        y=15.459+i*.02
        u=28.719 if i%5==0 else 28.701
        plane('Ink',[(28.683,y,.927),(u,y,.927),(u,y+.003,.927),(28.683,y+.003,.927)])
    for j in range(3):
        y=17.63+j*.19
        bar('Paper',(29.012,y,.925),(29.012,y,1.128),.064,8)
        bar(('Red','Sea','Twine')[j],(29.012,y,.939),(29.012,y,1.11),.079,12)
    # Fabric under repair hangs over the board. It curls around the
    # bullnose. Metal reinforcing rings follow the edge of the cloth.
    def hem(t,j):
        x,z=[(29.22,.932),(28.741,.934),(28.626,.933),(28.599,.881),
             (28.604,.735),(28.571,.461)][j]
        f=sin(3*pi*t)+.44*cos(6*pi*t)
        return x+min(0,2-j)*.012*f,16.904+t*.548,z+(.005*f if j<3 else .006*f*j)
    for j in range(5):
        for k in range(12):
            a,b=k/12,(k+1)/12
            skin('Paper' if k in (1,10) else 'Indigo',
                 [hem(a,j),hem(b,j),hem(b,j+1),hem(a,j+1)])
    for t in (.125,.875):
        x,y,z=hem(t,5)
        bar('Brass',(x-.017,y,z+.055),(x+.014,y,z+.055),.028,10)
        bar('Coal',(x-.019,y,z+.055),(x-.016,y,z+.055),.015,8)
    # The north bay has no door above the 3.36 m drop. It is shaded
    # by a top-hung timber shutter held open on two iron stays.
    panel('Coal',28.642,28.714,18.712,20.763,.817,2.496)
    panel('Sill',28.426,28.78,18.625,20.862,.747,.854)
    for i in range(4):
        a=18.706+i*.509
        panel('Sea',28.564,28.661,a,a+.059,.847,2.473)
    # The outer slats are lapped over a continuous sloping shutter.
    skin('Ink',[(28.617,18.675,2.479),(27.986,18.675,1.982),
                (27.986,20.792,1.982),(28.617,20.792,2.479)])
    for i in range(8):
        x,z=28.61-.08*i,2.49-.063*i
        panel('Oak',x-.079,x+.014,18.681,20.803,z-.061,z)
    for y in (18.786,20.675):
        bar('Iron',(28.672,y,1.116),(28.024,y,1.98),.023)
        bar('Red',(28.612,y,2.479),(27.984,y,1.966),.036)
    bar('Ink',(27.983,18.661,1.974),(27.983,20.84,1.974),.034)
    # Two distinct roof profiles. The left roof steps above the older
    # loading office. A setback drying porch terminates the right one.
    panel('Sill',28.477,32.037,14.187,20.992,2.843,3.081)
    # Cut a deep reveal in the end wall. The open middle pair looks
    # past a tied curtain to the bolt rack in the loft. The other four
    # openings keep their transoms and paired shutters.
    panel('Brick',29.934,32.027,14.188,18.472,3.063,5.514)
    for y,v in ((14.188,14.47),(18.164,18.472)):
        panel('Brick',28.777,29.934,y,v,3.063,5.514)
    for h,k in ((3.063,3.497),(5.181,5.514)):
        panel('Brick',28.777,29.934,14.47,18.164,h,k)
    panel('Ink',29.915,29.977,14.469,18.166,3.381,5.222)
    panel('Sill',28.458,29.941,14.373,18.289,3.424,3.551)
    panel('Oak',29.426,29.937,15.617,17.034,3.753,3.826)
    for i in range(3):
        y=15.993+.281*i
        bar(('Paper','Straw','Dust')[i],(29.498,y,3.82),(29.498,y,4.216-.086*i),.121,8)
    for j in range(6):
        a=14.533+j*.599
        panel('Window' if j%3 else 'Dust',28.713,28.743,a,a+.551,4.68,5.137)
        panel('Oak',28.61,28.802,a-.049,a+.024,3.544,5.178)
        if j in (2,3):
            # Two hinged leaves stand at different angles in the opening.
            side=1 if j==2 else -1
            u=a if side>0 else a+.552
            v=u+side*(.331 if side>0 else .162)
            x=28.238 if side>0 else 28.16
            for h,k in ((3.572,3.649),(4.567,4.641)):
                g.edge('Oak',(28.682,u),(x,v),.058,h,k)
            panel('Edge',x-.034,x+.034,v-.032,v+.032,3.583,4.641)
            skin('Window',[(28.685,u,3.637),(x,v,3.637),(x,v,4.589),(28.685,u,4.589)])
        else:
            panel('Dust' if j==1 else 'Window',28.742,28.779,a,a+.565,3.544,4.653)
            for i in range(8):
                h=3.57+i*.134
                skin('Red' if j!=4 else 'Rust',
                     [(28.713,a+.012,h+.131),(28.522,a+.012,h),
                      (28.522,a+.555,h),(28.713,a+.555,h+.131)])
                panel('Red',28.51,28.539,a+.012,a+.555,h-.008,h+.022)
    bar('Ink',(28.932,15.51,4.718),(28.932,17.173,4.718),.021)
    for i in range(10):
        def fall(k,h):
            dx=sin(k*1.837)*.058
            return (28.924+dx,16.739+.039*k-.177*(h-4.11)**2, h+.023*cos(k))
        skin('Linen',[fall(i,3.563),fall(i,4.724),fall(i+1,4.724),fall(i+1,3.563)])
    panel('Oak',28.558,28.786,18.108,18.175,3.518,5.182)
    for h in (4.634,5.136):
        panel('Edge',28.535,28.806,14.459,18.211,h,h+.064)
    # A belly rail set beyond the opened casements.
    for y in (14.418,18.263):
        bar('Iron',(28.78,y,3.899),(28.057,y,3.899),.024)
        bar('Iron',(28.716,y,3.423),(28.057,y,3.899),.019)
    bar('Iron',(28.057,14.418,3.899),(28.057,18.263,3.899),.027,8)
    # Wash at the lintel, then ventilation slots under the ridge.
    panel('Sill',28.486,28.793,14.153,18.529,5.253,5.381)
    ridge=[(14.19,5.454),(15.662,6.963),(18.472,5.454)]
    front=[(28.777,y,z) for y,z in ridge]
    back=[(32.027,y,z) for y,z in ridge]
    plane('Brick',front)
    plane('Brick',back[::-1])
    for j in range(5):
        a=15.236+j*.216
        panel('Coal',28.769,28.785,a,a+.126,5.706,6.239-.118*abs(j-2))
        panel('Edge',28.735,28.781,a-.012,a+.143,5.688,5.743)
    for j,((u,h),(v,k)) in enumerate(zip(ridge,ridge[1:])):
        a,b=(u-.19 if not j else u),(v+.233 if j else v)
        l=h+(k-h)*(a-u)/(v-u)
        r=h+(k-h)*(b-u)/(v-u)
        pts=[(28.238,a,l),(32.169,a,l),(32.169,b,r),(28.238,b,r)]
        skin('Slate',pts)
        for x in (28.229,32.165):
            skin('Sill',[(x,a,l+.048),(x,b,r+.048),(x,b,r-.126),(x,a,l-.126)])
        for i in range(14):
            x=28.27+.293*i
            bar('Zinc',(x,a,l+.026),(x,b,r+.026),.025,5)
        for y,z in ((a,l),(b,r)):
            if j==0 or y==b:
                bar('Iron',(28.217,y,z),(32.198,y,z),.061,8)
    # A recessed open drying porch, not a second strip of glazing.
    panel('Salt',29.807,32.018,18.469,20.988,3.037,5.225)
    panel('Brick',28.737,29.864,20.777,20.987,3.032,5.227)
    panel('Rust',28.362,32.154,18.439,21.087,5.167,5.293)
    for y in (18.582,20.879):
        panel('Oak',28.597,28.716,y-.057,y+.057,3.037,5.246)
    for j in range(11):
        a=18.594+j*.226
        bar('Iron',(28.55,a,3.068),(28.55,a,3.991),.016)
    bar('Oak',(28.55,18.494,3.993),(28.55,20.879,3.993),.046)
    bar('Iron',(28.828,18.419,4.815),(28.828,20.921,4.815),.022)
    for k in range(2):
        y=18.819+.698*k
        def sheet(t,z):
            return (28.781+.055*sin(t*4*pi)+.046*cos(z*2+t),y+.583*t,z-.063*sin(pi*t))
        for i in range(10):
            a,b=i/10,(i+1)/10
            h=3.434+.392*k
            skin('Paper' if k else 'Indigo',[sheet(a,h),sheet(a,4.855),sheet(b,4.855),sheet(b,h)])
    for j in range(8):
        h=5.094-j*.106
        panel('Straw',28.423,28.459,20.142,20.901,h,h+.081)
    # The awning casts real shade over the new route. Allow at least
    # 2.3 metres clear even below the bottom edge of the gutter.
    for y in (13.523,15.251,18.393):
        bar('Iron',(28.719,y,2.327),(27.031,y,2.658),.042)
        bar('Rust',(28.786,y,2.949),(27.031,y,2.658),.048)
        bar('Iron',(27.994,y,2.491),(27.994,y,2.812),.027)
    skin('Indigo',[(26.907,13.426,2.67),(28.762,13.426,3.003),
                   (28.762,18.688,3.003),(26.907,18.688,2.67)])
    for i in range(17):
        a=13.455+i*.325
        bar('Zinc',(26.91,a,2.68),(28.762,a,3.013),.017,5)
    bar('Rust',(26.921,13.393,2.65),(26.921,18.727,2.65),.072,8)
    bar('Rust',(26.921,18.663,2.654),(28.551,18.697,2.267),.051)
    bar('Rust',(28.551,18.697,2.267),(28.551,18.697,-2.916),.051)


def verify(g):
    from mathutils import Vector
    # Check both streets. Use the entire exported architecture, including
    # the tree and eaves, but not airborne leaves, lamps or collision boxes.
    points, faces = [], []
    for key,(vs,fs) in g.parts.items():
        if key == g.SOLID or key.endswith(('_Leaf','_Lamp')):continue
        start=len(points)
        points.extend(vs)
        faces.extend(tuple(start+n for n in face) for face in fs)
    tree=BVHTree.FromPolygons(points,faces)
    for y in (14.647,15.263,15.526,16.137,16.7,17.298,17.89):
        for x in (27.42,27.867,28.175):
            assert tree.ray_cast((x,y,.084),(0,0,1),2.125)[0] is None,(x,y)
            assert tree.ray_cast((x,y,.084),(0,0,-1),.089)[0] is not None,(x,y)
    for y in (16.09,17.142,17.684,18.21,18.67,19.267,19.893,20.621):
        for x in (26.75,27.278,27.919):
            assert tree.ray_cast((x,y,g.LOW+.04),(0,0,1),2.14)[0] is None,(x,y)
    # Ensure that the new deck does not cut the clock off at the bottom
    # of the square. Use the same disk as the fig test and stop just
    # short of the tower itself, well past the new roof.
    for dx in (-.08,0,.08):
        start=Vector((27.277+dx,17.142,g.LOW+1.62))
        for j in range(-10,11):
            for k in range(-10,11):
                if j*j+k*k>100: continue
                v=Vector((g.CX+.118*j,g.CY-5.36,g.RIDGE+.118*k))-start
                assert tree.ray_cast(start,v.normalized(),5.45)[0] is None,(j,k)
    print('Workshop overhead and sightlines',21,24,951,flush=True)
