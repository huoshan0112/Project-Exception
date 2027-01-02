"""Street-level joinery, landings and mixed-age flats."""
from geometry import *
from math import ceil
H,M,U=3.36,1.68,6.72
def inject(data,key,where,size=1,spin=0,delta=(0,0,0)):
    a=data[key].copy()
    faces=data[key+("Short" if key.startswith("Fig_") and size<.9 else "Indices")]
    if key.startswith("Fig_") and size<.9:
        a=a[:faces.max()+1]
    if key.startswith("Fig_") and size>.9:
        a[:,2]*=.764
        a[:,5]/=.764
        a[:,3:6]/=np.linalg.norm(a[:,3:6],axis=1,keepdims=True)
    co,si=cos(spin),sin(spin)
    rot=np.array([[co,si,0],[-si,co,0],[0,0,1]],dtype="f")
    a[:,:3]=((a[:,:3]+delta)*size)@rot+where
    a[:,3:6]=a[:,3:6]@rot
    p,n,attrs,idx=leaf_batch(where[1]) if key=="Fig_Leaf" else batch(0)
    offset=len(p)
    p.extend(a[:,:3].tolist());n.extend(a[:,3:6].tolist())
    attrs.extend(a[:,6:].tolist())
    idx.extend((faces+offset).ravel().tolist())

def fig(data):
    zone("Fig")
    inject(data,"Fig_Bark",(-5.04,4.14,H+.07),.951,-.17)
    inject(data,"Fig_Leaf",(-5.04,4.14,H+.07),.951,-.17)
    # Pendant roots meet the soil on the retaining side, clear of both walking lines.
    for j in range(14):
        t=j/13
        x=-4.407+t*.451+.049*sin(j)
        y=3.172+t*.856
        start=(x-.43,y+.127,H+2.776+.202*cos(j))
        fork=(x-.199,y-.113,H+1.658+.2*sin(j))
        base=(x+.073,y,H+.156)
        tube(bark,start,fork,.029,6,.022)
        tube(bark,fork,base,.022,6,.046)
    zone("Landing")
    for x in [-5.29,-4.77,-4.41,-3.88,-3.5]:
        foliage(x,1.54+random.random()*.44,H+.163,random.uniform(.41,.796))
    pad(stone,-5.95,-2.96,1.12,5.31,H,H+.14,.41,True)
    pad(finish("66513b",8,.84,.75),-5.84,-3.1,1.27,5.15,H+.14,H+.165,.4)
    # The basin faces the street on the uphill side. Roots emerging above
    # the soil taper into the leaf litter behind a worn granite lip.
    for a,b in ((-5.485,-4.766),(-4.762,-4.077),(-4.073,-3.429)):
        edge(finish("99917f",2,.73,.86),a,b,1.117,1.283,H+.105,H+.21,.008)
    rng=random.Random(1613)
    for k in range(6):
        p=(-4.928,4.031,H+.654)
        for j in range(1,10):
            q=j/9
            end=(-4.928+(.616+.281*k)*q+.11*sin(9*q+k),
                 4.031-(2.384-.092*k)*q+.106*sin(14*q+k),
                 H+.136+.518*(1-q)**4+.066*sin(4*q)**2)
            tube(bark,p,end,.146-.012*(j-1),7,.146-.012*j,False)
            p=end
    for _ in range(105):
        x=rng.uniform(-5.56,-3.282)
        y=1.303+rng.uniform(0,1.691)
        z=H+.167+rng.uniform(.002,.012)
        a=rng.uniform(0,2*pi)
        s=(.074*cos(a),.074*sin(a),0)
        t=(-.031*sin(a),.031*cos(a),0)
        c=(x,y,z)
        face(rng.choice(("75461e","815330","9a6c3b","635a2b","534525")),
             [sub(c,t),add(c,s),add(c,t),sub(c,s)])
    # Young ornamental taro breaks up the parallel blades near the viewer.
    for j in range(17):
        a=j*2.399
        u=(cos(a),sin(a),0)
        v=(-sin(a),cos(a),0)
        base=(-3.715-.486*(j%3),1.742+.051*j,H+.163)
        height=.344+.371*rng.random()
        joint=add(add(base,(0,0,height)),mul(u,.207))
        tube("656234",base,joint,.013,6,.007,False)
        span=.237+.242*rng.random()
        blade=finish(rng.choice(("5b7832","497329","42713a","425a25")),-4)
        for i in range(9):
            q=i/8
            mid=add(add(joint,mul(u,span*(q-.106))),(0,0,span*(.676*q-1.183*q*q)))
            w=span*(.058+.353*sin((.141+q*.856)*pi)**.675)*(1-.19*q)
            row=[add(add(mid,mul(v,w*d)),(0,0,w*(.287*cos(6*q+j*.1)-.16)*abs(d))) for d in (-1,0,1)]
            if i:
                for d in (0,1):
                    face(blade,[prev[d],row[d],row[d+1],prev[d+1]],
                        uv=[(d*.5,q-.125),(d*.5,q),(d*.5+.5,q),(d*.5+.5,q-.125)])
            prev=row
    for x,y in [(-5.41,1.79),(-3.62,1.84),(-5.27,4.61),(-3.52,4.42)]:
        foliage(x,y,H+.16,.78)
    for i in range(11):
        a=2.4*i
        foliage(-4.52+1.08*cos(a),3.261+1.381*sin(a),H+.165,.46+.23*sin(i*2.2))
    foliage(-3.82,2.312,H+.165,1.105,("632723","872731","89432b","59262f","8a3341"))
    foliage(-3.51,3.48,H+.165,1.056)
    # Two rolled arm rests and wraparound end plates.
    for y in (4.097,6.026):
        path=[(-2.737,y,M+.61),(-2.69,y,M+.681),(-2.42,y,M+.681)]
        path.extend([(-2.42+.086*sin(i*pi/14),y,M+.595+.086*cos(i*pi/14)) for i in range(1,8)])
        path.append((-2.334,y,M+.43))
        for p,q in zip(path,path[1:]):tube(ink,p,q,.022,9)
        box(steel,-2.788,-2.295,y-.023,y+.023,M+.345,M+.401)
    for i in range(5):
        x=-2.81+i*.108
        edge(finish("ce9029",3,.24,1.46),x,x+.101,4.03,6.09,M+.4,M+.466)
    for i in range(3):
        x=-2.728-i*.029
        edge(finish("efaf35",3,.29,1.71),x,x+.064,4.03,6.09,M+.54+i*.136,M+.661+i*.136)
    for y in (4.16,5.91):
        tube(ink,(-2.38,y,M),(-2.53,y,M+.409),.036)
        tube(ink,(-2.69,y,M),(-2.53,y,M+.409),.036)
        tube(ink,(-2.4,y,M+.39),(-2.72,y,M+.39),.035)
        tube(ink,(-2.685,y,M+.4),(-2.808,y,M+.94),.032)
        for i in range(3):
            tube(zinc,(-2.712-i*.029,y,M+.6+i*.136),(-2.65-i*.029,y,M+.6+i*.136),.009)
    # Offset stone courses follow the flight up to the coping. Keep masonry
    # behind the bench legs. The main wall behind supplies recessed joints.
    for i in range(7):
        z=M+.258*i
        joints=[.065]+[.59+.48*(i%2)+1.04*j for j in range(7)]+[8.439]
        for j,(a,b) in enumerate(zip(joints,joints[1:])):
            if H-.56*b>z+.26:continue
            tone=("958c7d","a69e8c","968e81","a29c8c","999389")[(7*i+j)%5]
            edge(finish(tone,2,.86,1.06),-2.823,-2.8+.003*sin(7*j+i),a+.004,b-.004,z+.003,z+.255,.004)
    # Flush drain and trapped leaves at the heel of the retaining wall.
    for x,y,Y in ((-2.187,3.05,7.79),(4.83,3.19,7.92)):
        box(finish("828b84",-10),x,x+.116,y,Y,M+.003,M+.01)
        for u in (x-.005,x+.114):box(steel,u,u+.009,y,Y,M+.002,M+.012)
    for j in range(52):
        y=random.uniform(3.15,7.57)
        x=-2.23+random.random()**3*1.927
        a=j*.846
        h=M+.013+j*.000039
        v=(x,y,h)
        t=(x+.105*cos(a),y+.105*sin(a),h+.003)
        b=(x+.04*cos(a),y+.04*sin(a),h+.008)
        s=(-sin(a)*.021,cos(a)*.021,0)
        face(random.choice(["92612d","936a39","635e2d","80803a"]),[v,sub(b,s),t,add(b,s)])
    for y in (3.35,6.84):
        box(ink,-2.828,-2.777,y,y+.23,M+.56,M+.71)
        box(shine,-2.778,-2.774,y+.017,y+.21,M+.58,M+.65)

def foliage(x,y,z,r,palette=None):
    # A clump has upright, folded new leaves and broad older blades cupping outward.
    rng=random.Random(round(x*246+y*1841+z*78))
    cordyline=palette is not None
    if palette is None:palette=("264629","32502a","335823","4b672a","1b4c31","6c853d")
    for i in range(13):
        tier=i/12
        a=2.399*i+rng.uniform(-.36,.36)
        d=(cos(a),sin(a),0)
        side=(-sin(a),cos(a),0)
        reach=r*rng.uniform(.68,1)*(.842-.67*tier)
        rise=r*rng.uniform(.77,1.16)*(.48+.74*tier)
        width=r*rng.uniform(.066,.113 if cordyline else .149)*(1-.49*tier)
        pitch=rng.uniform(.36,.69)*(1-tier**1.4)
        twist=rng.uniform(-.53,.53)
        curve=rng.uniform(-.19,.19)
        stem=rng.uniform(.22,.46)
        leaf=finish(rng.choice(palette),-4)
        root=add((x,y,z),mul(d,r*.061))
        base=add(add(root,mul(d,reach*.278)),(0,0,rise*stem))
        tube("5a6633" if not cordyline else "722f39",root,base,.007*r,5,.004*r,False)
        def point(q,v):
            along=reach*(.54*q+.26*q*q)
            sweep=reach*curve*q*q
            up=rise*((1-stem)*q+.824*q*(1-q)-pitch*q**2.4)
            w=width*(.009+sin(pi*q**.812)**.772)
            curl=(twist*(2*q-.88)+.19*sin(4.85*q+i))*v
            fold=-.38*v*v+.095*sin(10*q+i)*abs(v)
            c=add(base,add(mul(d,along),mul(side,sweep+v*w)))
            return add(c,(0,0,up+w*(curl+fold)))
        prev=None
        steps=10 if r>.72 else 6
        for k in range(steps+1):
            q=k/steps
            row=[];ns=[]
            for v in (-1,0,1):
                row.append(point(q,v))
                along=sub(point(min(1,q+.027),v),point(max(0,q-.027),v))
                across=sub(point(q,v+.01),point(q,v-.01))
                ns.append(norm(cross(along,across)))
            if prev:
                for j in (0,1):
                    poly=[prev[j],row[j],row[j+1],prev[j+1]]
                    normals=[last[j],ns[j],ns[j+1],last[j+1]]
                    uv=[(.5*j,q-1/steps),(.5*j,q),(.5*(j+1),q),(.5*(j+1),q-1/steps)]
                    face(leaf,poly,uv=uv,normals=normals)
            prev,last=row,ns

def pot(x,y,z,r=.25):
    clay=finish(["a65839","825037","77735b","53615d"][abs(int(x*13+y*5))%4],0,.43,.61)
    tube(clay,(x,y,z),(x,y,z+r*.13),r*.69,16,r*.72)
    tube(clay,(x,y,z+r*.13),(x,y,z+r*1.03),r*.72,16,r)
    tube(clay,(x,y,z+r),(x,y,z+r*1.24),r*1.045,16,r*1.01,False)
    tube(clay,(x,y,z+r*1.21),(x,y,z+r*1.26),r*1.036,16,r*.97)
    tube("392b24",(x,y,z+r*1.251),(x,y,z+r*1.271),r*.884,16)
    foliage(x,y,z+r*1.26,r*2.43)

class Front:
    """Front in local horizontal coordinates. Positive depth points into the street."""
    def __init__(self,x,y,angle=0):
        self.x,self.y=x,y
        self.a,self.b=round(cos(angle),7),round(sin(angle),7)
    def xy(self,u,d):
        return self.x+u*self.a+d*self.b,self.y+u*self.b-d*self.a
    def B(self,m,x,X,d,D,z,Z,solid=False):
        a,b=self.xy(x,d);c,e=self.xy(X,D)
        box(m,min(a,c),max(a,c),min(b,e),max(b,e),z,Z,solid)
    def pipe(self,m,u,d,z,v,e,Z,r=.023):
        tube(m,(*self.xy(u,d),z),(*self.xy(v,e),Z),r,7)
    def plant(self,u,d,z,r=.2):pot(*self.xy(u,d),z,r)
    def window(self,x,w,z,h,div=3,metal=steel,rim=limestone,balcony=False):
        b=self.B
        l=x-w/2;r=x+w/2
        b(rim,l-.093,r+.093,.008,.121,z-.084,z+h+.1)
        b(metal,l,r,.116,.145,z,z+h)
        for i in range(div):
            s=l+w*i/div
            t=l+w*(i+1)/div
            tone=random.choice(["294141","26404a","424e4e","385459","364344","293f47"])
            b(tone,s+.034,t-.034,.143,.154,z+.058,z+h-.055)
            if i==0 or (i==div-1 and random.random()>.52):
                b(random.choice(["887560","5d7874","a6a89c"]),s+.05,t-.086,.154,.157,z+.07,z+h-.34)
                for j in range(4):
                    b("776d60",s+.067+.066*j,s+.088+.066*j,.157,.162,z+.07,z+h-.34)
            b(glass,s+.015,t-.015,.17,.179,z+.036,z+h-.036)
            b(metal,s-.02,s+.029,.171,.209,z,z+h)
        b(metal,r-.033,r+.035,.172,.209,z,z+h)
        for v in [z,z+h-.31,z+h-.047]:b(metal,l,r,.174,.205,v,v+.042)
        b(rim,l-.14,r+.14,.004,.291,z-.128,z-.043)
        if balcony:
            b(rim,l-.32,r+.32,.001,.912,z-.48,z-.34)
            self.pipe(metal,l-.28,.85,z+.618,r+.28,.85,z+.618,.034)
            for u in (l-.28,r+.28):
                self.pipe(metal,u,0,z+.618,u,.85,z+.618)
            for j in range(1+int((w+.56)/.143)):
                u=l-.28+j*.143
                b(metal,u,u+.025,.827,.86,z-.34,z+.62)
            b(metal,l-.3,r+.3,.813,.887,z-.26,z-.201)
            self.plant(l+.06,.55,z-.34,.19)
            self.plant(l+.48,.61,z-.34,.172)
    def air(self,u,z):
        b=self.B
        for dx in (-.28,.28):
            b(ink,u+dx,u+dx+.037,.02,.535,z-.055,z)
            self.pipe(ink,u+dx,.037,z-.33,u+dx,.433,z,.018)
        b("d7d7c8",u-.42,u+.42,.085,.474,z,z+.55)
        b("bbc1b7",u-.389,u+.145,.471,.487,z+.04,z+.51)
        for j in range(12):
            b("525d59",u-.372,u+.141,.491,.509,z+.063+.035*j,z+.077+.035*j)
        b("316c71",u+.236,u+.39,.474,.481,z+.34,z+.41)
        self.pipe("ccbb96",u+.42,.2,z+.19,u+.61,.068,z+.08,.034)
        self.pipe("ccbb96",u+.61,.068,z+.08,u+.66,.033,z-.68,.03)
    def stack(self,x,z,h):
        self.pipe("909688",x,.132,z,x,.132,z+h,.061)
        self.pipe("909688",x,.132,z+h,x,0,z+h+.185,.061)
        for i in range(1,int(h/1.94)+1):
            self.B(ink,x-.074,x+.074,.002,.207,z+1.85*i,z+1.85*i+.042)
    def light(self,x,d,z):
        self.B(brass,x-.142,x+.142,d,d+.163,z,z+.46)
        self.B(shine,x-.124,x+.124,d+.153,d+.174,z+.051,z+.406)
        for t in (.048,.394):self.B(ink,x-.148,x+.148,d,d+.189,z+t,z+t+.028)
    def awning(self,x,w,z,r=.73,mat=jade):
        b=self.B
        top=[(*self.xy(u,d),z+h) for u,d,h in ((x,r,-.286),(x+w,r,-.286),(x+w,.009,.044),(x,.009,.044))]
        face(mat,top);face(mat,top[::-1])
        for j in range(13):
            u=x+j*w/13
            self.pipe(mat,u,.01,z+.04,u,r,z-.29,.011)
        b(mat,x,x+w,r-.016,r+.03,z-.477,z-.285)
        b(cream,x,x+w,r+.03,r+.036,z-.449,z-.425)
        for u in (x+.14,x+w-.14):self.pipe(zinc,u,.09,z-.86,u,r-.025,z-.283)
    def shop(self,x,w,z,kind=0):
        b=self.B
        darkwood=teak if kind in (0,1) else steel
        b("292f27",x,x+w,.003,.023,z+.08,z+2.56)
        b(wood,x,x+w,.021,.041,z+.163,z+.69)
        for i in range(6):
            u=x+w*(i+.5)/6
            b(darkwood,u-.022,u+.024,.013,.31,z+.09,z+2.55)
        for h in [.12,.74,2.19,2.54]:b(darkwood,x,x+w,.025,.32,z+h,z+h+.056)
        if kind==2:
            for j in range(18):
                h=z+.762+j*.093
                b("75817c",x+.062,x+w-.06,.318,.35,h,h+.089)
                b("919691",x+.062,x+w-.06,.342,.367,h+.061,h+.086)
        if kind==3:
            for j in range(9):
                u=x+.28+(w-.56)*j/8
                self.pipe(["8b5454","acc4b4","c79968","788699"][j%4],u,.158,z+.787,u,.158,z+1.88+.12*cos(j),.108)
        for j in range(3 if kind in (0,1) else 0):
            h=z+.82+.41*j
            b(wood,x+.16,x+w*.639,.024,.213,h,h+.051)
            for i in range(int(w*4)):
                u=x+.19+i*.133
                b(random.choice(["d5c4a2","bf764d","598484","6b6956","ddae76"]),
                  u,u+random.uniform(.066,.124),.043,.119,h+.052,h+random.uniform(.18,.383))
        for u in [x+w*.3,x+w*.74]:
            self.pipe(ink,u,.26,z+2.62,u,.26,z+2.19,.014)
            b(shine,u-.13,u+.13,.181,.301,z+2.07,z+2.18)
        b(glass,x+.07,x+w-.096,.256,.275,z+.769,z+2.529)
        b(wood,x-.067,x+w+.07,.012,.46,z+.706,z+.793)
        b(darkwood,x-.064,x+.079,.021,.412,z,z+2.63)
        b(darkwood,x+w-.079,x+w+.047,.021,.412,z,z+2.63)
        b(stone,x-.12,x+w+.126,.019,.51,z,z+.11,True)
        b(None,x,x+w,.012,.377,z,z+2.59,True)
        if kind!=1:self.awning(x-.14,w+.28,z+2.86,.77,steel if kind==0 or (kind==3 and self.a==0) else "885337")
        if kind not in (2,3):self.plant(x+.07,.611,z,.224)
        if kind in (0,1):self.plant(x+w-.04,.67,z,.19)

# Original sign strokes in a 10 x 10 em, top to bottom.
glyph={
"江":"1122 1425 0826 4181 6169 3999",
"湾":"1122 1425 0826 5061 3191 5234 5351 7174 8294 358584 4847878929",
"装":"0112 0312 2024 4191 6063 4383 4555 0595 553728 373936 7997 556979",
"订":"1122 04242946 4191 717959",
"岭":"010818 2028 4047 7034 7093 5464 459576 5879",
"南":"0191 5055 131939 13939979 3445 7465 3585 3787 5559",
"冰":"1122 0925 505935 244453 5799 9365 5677",
"室":"4051 03129293 2474 433767 6476 2686 5659 0999",
"修":"3004 2229 3438 6034 519164 447492 526557 8759",
"表":"2181 2383 0595 5055 5518 363955 5689 8767",
"渡":"1122 1425 0826 5061 3191 313629 4494 53567673 468649 4699",
"口":"1119 11818818",
"站":"2031 0141 1227 4237 0847 6065 6393 5559898555",
"报":"202919 0141 0534 4149 41818373 458569 5599",
"刊":"0141 2129 0444 6266 909979",
"亭":"4051 0191 2272732322 06059596 2787 575939",
"北":"0313 3039 0938 60699997 9365",
"路":"0103434101 2328 2434 0518 0948 7154 61918365 5495 5659898656"
}
def sign(f,words,u,d,z,size,vertical=False,color="ffedb8"):
    for j,ch in enumerate(words):
        for stroke in glyph[ch].split():
            path=[(u+size*((0 if vertical else j)+.08+int(a)*.086),d,z-size*((j if vertical else 0)+.08+int(b)*.086)) for a,b in zip(stroke[::2],stroke[1::2])]
            for a,b in zip(path,path[1:]):
                if a!=b:f.pipe(finish(color,-5,1.25),*a,*b,size*.036)
def apartment(f,width,bottom,count,span,balcony=True):
    for i in range(count):
        z=bottom+i*3.04
        f.B(limestone,0,width,.004,.155,z-.085,z+.092)
        for j in range(span):
            f.window((j+.5)*width/span,min(2.05,width/span-.75),z+.77,1.86,
                     3,steel if i%2 else "535a55",stone,balcony and (j+i)%3==0)
        if width>5:f.air(width/span,z+1.08)
    f.stack(width-.16,bottom-.36,count*3+.42)
    f.B(limestone,-.11,width+.11,.005,.344,bottom+count*3.04-.082,bottom+count*3.04+.1)

def condenser(f,x,z):
    case=finish("c4c4af",0,.182,1.42)
    for u in (x-.292,x+.291):
        f.B(steel,u,u+.044,.01,.542,z-.069,z)
        f.pipe(steel,u,.031,z-.36,u,.467,z-.025,.022)
    f.B(case,x-.437,x+.431,.074,.442,z,z+.563)
    f.B("b1b29f",x+.14,x+.416,.431,.459,z+.018,z+.54)
    f.B(teak,x+.204,x+.367,.457,.468,z+.342,z+.405)
    f.B("767e77",x+.233,x+.347,.452,.464,z+.111,z+.284)
    for t in (.06,.505):
        f.pipe("777c72",x+.166,.456,z+t,x+.166,.471,z+t,.011)
    f.pipe("c6c5ad",x+.427,.159,z+.16,x+.68,.114,z+.042,.044)
    f.pipe("c6c5ad",x+.68,.114,z+.042,x+.696,.097,z-.441,.045)
    f.pipe("a98560",x+.696,.097,z-.431,x+.869,.012,z-.448,.037)
    def disc(m,r,d,D):
        tube(m,(*f.xy(x-.135,d),z+.28),(*f.xy(x-.135,D),z+.28),r,32)
    disc("a7ac9e",.252,.439,.466)
    disc("465551",.231,.46,.488)
    disc("838c7d",.057,.486,.501)
    def radial(r,a,d):
        return (*f.xy(x-.135+r*cos(a),d),z+.28+r*sin(a))
    for j in range(5):
        a=j*2*pi/5
        p=[radial(.052,a,.489),radial(.194,a+.042,.491),
           radial(.213,a+.625,.491),radial(.12,a+.655,.491),radial(.052,a+.34,.491)]
        face("67756c",p);face("67756c",p[::-1])
    for j in range(8):
        a=j*pi/4
        tube("92998a",radial(.045,a,.503),radial(.236,a,.503),.006,5)
    for i in (.095,.154,.207):
        for j in range(24):
            tube("889487",radial(i,j*pi/12,.508),radial(i,(j+1)*pi/12,.508),.006,5,caps=False)

def turnhouse():
    zone("Court-home")
    f=Front(0,8.5)
    f.B(limestone,-6.38,3.35,.004,.23,4.34,4.63)
    f.B(stone,-6.38,3.35,.002,.177,6.42,6.705)
    f.B(limestone,-6.45,3.52,.009,.31,12.54,12.88)
    for i in [-5.11,-2.72,.04,2.24]:
        f.window(i,1.74,10.01,2,3,steel,limestone,i==.04)
    # The condenser is visible across the square and at arm's length from the
    # upper window. Use a recessed fan guard instead of 12 distant slits.
    condenser(f,-2.74,5.06)
    f.stack(-5.96,3.43,9.17)
    # Habitable rooms in front of the passage. Only its last bay crosses the river gap.
    f.B(brick,-6.33,-1.91,.143,.42,6.66,9.55)
    f.B(brick,1.392,3.32,.143,.42,6.66,9.55)
    upper=Front(0,8.08)
    for j,x in enumerate((-5.1,-2.84,2.379)):
        upper.window(x,1.63,7.03,1.927,3,steel,stone,j==2)
    upper.B(limestone,-6.48,3.45,.001,.36,9.38,9.56)
    upper.B(steel,-6.3,3.33,.008,.271,6.632,6.742)
    upper.stack(-3.933,6.59,2.79)
    upper.air(-4.138,7.19)
    f.B(limestone,-6.27,3.36,.302,.595,6.431,6.649)
    for j in range(3):
        f.plant(2.89-j*.52,.405,6.65,.164)
    # The roughcast surround returns under the bearing course and down to the landing.
    surround=finish("b4a690",2,.89,1.27)
    f.B(surround,-2.804,1.102,.241,.477,4.084,4.555)
    f.B(dark,-2.792,1.106,.33,.505,4.538,4.578)
    f.B(limestone,-2.838,1.124,.305,.55,4.577,4.628)
    for a,b in ((-2.806,-1.796),(1.007,1.102)):
        f.B(surround,a,b,.016,.417,1.291,4.096)
        f.B(dark,a-.015,b+.014,.187,.428,1.472,1.952)
        for h in (1.95,3.087,4.031):
            f.B("85796a",a,b,.408,.421,h,h+.009)
    for u in (-1.808,1.009):
        f.B(stone,u-.019,u+.027,-.553,.406,1.373,4.085)
    for a in (-2.178,.635):
        f.B(ink,a,a+.073,.463,.489,4.151,4.216)
    f.B(brass,-1.74,.953,.019,.388,4.069,4.111)
    f.B(shine,-1.359,.564,.092,.121,4.058,4.072)
    f.B(teak,-2.563,-2.066,.416,.461,2.182,3.013)
    f=Front(0,8.04)
    # Deep shopfront against the landing. A separate post signs the public passage.
    f.light(-2.302,-.043,3.382)
    f.B("767665",-2.67,-2.26,.007,.038,2.24,2.96)
    f.B("dbbd83",-2.62,-2.32,.042,.047,2.58,2.89)
    for j in range(8):
        f.B("7f5035",-2.6,-2.42+.077*cos(j),.047,.05,2.604+.031*j,2.612+.031*j)
    for j in (0,1,2):
        f.B(["769a95","d5d3ac","bc7051"][j],-2.652+j*.132,-2.535+j*.132,.05,.057,2.366+.012*j,2.533+.007*j)
    f=Front(0,8.5)
    f.B("757069",-6.28,-6.163,.009,.29,3.6,12.59)
    for y in (9.31,11.75,13.85):
        box(steel,-1.84,1.045,y-.052,y+.057,4.102,4.326)
        box(shine,-.75,.072,y-.059,y+.066,4.075,4.107)
        for x in (-1.85,.992):box(limestone,x,x+.058,y-.116,y+.12,.04,4.11)
    back=Front(3.31,14.4,pi)
    apartment(back,9.61,3.37,3,3,False)
    back.shop(.22,1.71,.008,3)
    side=Front(3.31,8.5,pi/2)
    side.window(3.96,1.96,4.23,1.73)
    side.stack(5.42,.07,11.92)
    side.window(3.87,2.18,9.86,1.88)
    west=Front(-6.33,14.4,-pi/2)
    west.window(1.72,1.8,4.68,1.67)
    west.window(1.96,1.8,9.92,1.83)
    # Painted industrial mullions and service lights. The west door stops at the P2 boundary.
    zone("Bridge")
    for y in (8.5,10.77):
        for x in np.linspace(-9.66,7.694,22):
            if y>9 or x< -1.9 or x>1.39:
                box(steel,x-.036,x+.036,y-.073,y+.051,6.676,9.45)
        for a,b in ([(-9.62,-1.89),(1.39,7.69)] if y<9 else [(-9.62,7.69)]):
            for h in (6.69,7.15,8.96,9.365):
                box(steel,a,b,y-.076,y+.067,h,h+.078)
            tube(brass,(a,y+(.123 if y<9 else -.119),7.69),(b,y+(.123 if y<9 else -.119),7.69),.035)
    for x in np.arange(-9.2,7.51,.287):
        box(wood,x,x+.147,8.58,10.704,9.394,9.427)
    for x in (-8.6,-5.8,-3.15,-.23,2.67,4.37,5.96,7.207):
        box(shine,x,x+.082,9.27,10.02,9.321,9.395)
    # Bronze floor apron and rebated opening lights read from the landing below.
    for l,r in [(-9.571,-6.401),(3.344,7.693)]:
        box(stone,l,r,8.287,8.525,6.389,6.691)
        box(brass,l,r,8.241,8.313,6.382,6.433)
        box(steel,l,r,8.323,8.492,8.56,8.607)
        box(shine,l,r,8.578,8.617,9.226,9.263)
    f=Front(-9.6,8.19,pi/2)
    f.window(1.47,1.93,6.91,2.12,2)
    f.B("884e42",-.053,2.84,.153,.23,9.39,9.71)
    zone("Lane")
    tailor=Front(-9.6,0,pi/2)
    tailor.shop(.28,2.92,3.637,3)
    # Ribbed fabrics, the treadle table, handwheel and belt at the alterations window.
    tailor.B(wood,.51,1.93,.288,.852,4.361,4.453)
    for u in (.631,1.816):
        for d in (.378,.784):
            tailor.pipe(ink,u,d,3.36+.084*u,u,d,4.369,.032)
        tailor.pipe(ink,u,.379,3.551+.084*u,u,.774,3.551+.084*u)
    tailor.B(None,.574,1.876,.26,.834,3.47,4.6,True)
    tailor.B(ink,.816,1.584,.421,.733,4.454,4.487)
    tailor.pipe(ink,1.399,.566,4.451,1.399,.566,4.839,.097)
    tailor.pipe(brass,1.399,.566,4.506,1.399,.566,4.531,.102)
    tailor.pipe(brass,1.243,.566,4.79,1.278,.566,4.79,.085)
    tailor.pipe(zinc,1.399,.566,4.788,1.584,.566,4.788,.024)
    tailor.pipe(ink,.936,.566,4.79,1.408,.566,4.79,.081)
    tailor.pipe(ink,.936,.566,4.66,.936,.566,4.837,.067)
    tailor.pipe(zinc,.936,.566,4.48,.936,.566,4.66,.009)
    tailor.pipe(brass,1.31,.565,4.868,1.31,.565,4.956,.029)
    for i in range(20):
        a=i*pi/10
        r=.154
        tailor.pipe(ink,1.545,.566+r*cos(a),4.76+r*sin(a),1.545,.566+r*cos(a+pi/10),4.76+r*sin(a+pi/10),.016)
        if i%4==0:tailor.pipe(ink,1.545,.566,4.76,1.545,.566+r*cos(a),4.76+r*sin(a),.011)
    for j in range(5):
        u=2.106+.193*j
        tailor.pipe(["9e6554","89844d","849795","d6bf89","65899c"][j],
                    u,.549,3.39+.084*u,u,.41,4.785+.168*cos(j),.092)
    tailor.light(.11,.183,5.686)
    tailor.stack(3.708,3.694,8.166)
    tailor.shop(4.26,3.03,3.975,2)
    tailor.B(finish("36594e",-8),-.004,.168,.001,.122,H+.008,H+3.471)
    tailor.B(finish("36594e",-8),3.313,3.627,.001,.127,H+.264,H+3.465)
    # Threshold follows the rise. Stone packing closes the gaps under both shopfronts.
    for a,b,h in ((.187,3.322,3.637),(4.146,7.406,3.975)):
        tailor.B(stone,a,b,.008,.485,H-.015,h+.02,True)
    for k in range(4):
        a=2.128+.207*k
        for j in range(3):
            z=4.663+j*.03
            tailor.B("c8b188",a,a+.103,.533,.601,z,z+.01)
    # Cleats, cloth shelf and an enamel lamp over the sewing machine.
    tailor.pipe(ink,1.082,.499,6.414,1.082,.499,5.72,.011)
    tube(steel,(-9.101,1.082,5.634),(-9.101,1.082,5.776),.214,18,.038)
    tube(shine,(-9.101,1.082,5.586),(-9.101,1.082,5.635),.076,12,.143)
    for j in range(4):
        x=1.177+.164*j
        tailor.pipe(["afd4d1","8e602b","b64138","49516d"][j],x,.757,4.456,x,.757,4.526,.027)
    for j in range(5):
        a=.184+j*1.408
        tailor.pipe(zinc,a,.083,6.658,a+.034,.492,6.533)
    tailor.pipe(steel,.125,.47,6.536,7.56,.47,6.536,.048)
    for a in (4.93,7.667):
        tailor.plant(a,.573,H+a*.084,.276)
    for j in range(3):
        y=.89+3.151*j
        x=-7.904+.22*sin(j)
        z=H+y*.084+.008
        # Access covers pitched with the paving.
        for w,m,t in ((.249,steel,.001),(.214,zinc,.005),(.191,ink,.008)):
            face(m,[(x+u*w,y+v*w,z+t+v*w*.084) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
        for k in range(7):
            d=.046*k-.137
            tube("615c53",(x+d,y-.16,z-.005),(x+d,y+.16,z+.026),.008,5)
    apartment(tailor,8.12,6.859,2,3)
    for x,z in ((.26,3.42),(4.56,3.768),(6.92,3.979)):
        tailor.B(stone,x,x+1.12,.002,.363,z-.049,z+.148)
    # Shop at the bend reaches all the way to the corner facing the fig.
    t=Front(-14.89,.06)
    t.shop(.23,4.75,H+.035)
    apartment(t,5.29,6.93,2,2)
    g=Front(-9.6,8.17,pi/2)
    apartment(g,10.31,8.24,2,3,False)
    g.window(5.14,1.8,4.59,1.95)
    g.window(1.68,2.36,4.846,1.617,3,teak,stone)
    g.light(.28,.135,6.15)
    g.window(8.39,1.94,2.36,1.93)
    g.stack(6.74,2.61,5.36)
    for j in range(9):
        g.B("c88e83",.02+j*1.12,.15+j*1.12,.002,.13,8.31,14.31)
    from living import corner_house
    corner_house()
    for x in (-8.96,-7):
        y=0
        tube("dcc69b",(x,.066,H+.013),(x,9.96,4.214),.017,5)

def finish_street(data):
    random.seed(771)
    turnhouse()
    fig(data)
