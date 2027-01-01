"""Street-level joinery, landings and mixed-age flats."""
from geometry import *
from math import ceil
H,M,U=3.36,1.68,6.72
def inject(data,key,where,size=1,spin=0,delta=(0,0,0)):
    a=data[key].copy()
    faces=data[key+"Indices"]
    if key.startswith("Fig_") and size>.9:
        a[:,2]*=.764
        a[:,5]/=.764
        a[:,3:6]/=np.linalg.norm(a[:,3:6],axis=1,keepdims=True)
    co,si=cos(spin),sin(spin)
    rot=np.array([[co,si,0],[-si,co,0],[0,0,1]],dtype="f")
    a[:,:3]=((a[:,:3]+delta)*size)@rot+where
    a[:,3:6]=a[:,3:6]@rot
    p,n,attrs,idx=batch(0)
    offset=len(p)
    p.extend(a[:,:3].tolist());n.extend(a[:,3:6].tolist())
    attrs.extend(a[:,6:].tolist())
    idx.extend((faces+offset).ravel().tolist())
    if key=="Fig_Leaf":idx.extend((faces[:,::-1]+offset).ravel().tolist())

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
        foliage(x,1.54+random.random()*.44,H+.163,random.uniform(.54,1.07))
    pad(stone,-5.95,-2.96,1.12,5.31,H,H+.14,.41,True)
    pad(finish("554535",8,.84,.75),-5.84,-3.1,1.27,5.15,H+.14,H+.165,.4)
    for x,y in [(-5.41,1.79),(-3.62,1.84),(-5.27,4.61),(-3.52,4.42)]:
        foliage(x,y,H+.16,.78)
    for i in range(5):
        x=-2.81+i*.108
        edge("cc8125",x,x+.101,4.03,6.09,M+.4,M+.466)
    for i in range(3):
        x=-2.728-i*.029
        edge("e19621",x,x+.064,4.03,6.09,M+.54+i*.136,M+.661+i*.136)
    for y in (4.16,5.91):
        tube(ink,(-2.38,y,M),(-2.53,y,M+.409),.036)
        tube(ink,(-2.69,y,M),(-2.53,y,M+.409),.036)
        tube(ink,(-2.4,y,M+.39),(-2.72,y,M+.39),.035)
        tube(ink,(-2.685,y,M+.4),(-2.808,y,M+.94),.032)
        for i in range(3):
            tube(zinc,(-2.712-i*.029,y,M+.6+i*.136),(-2.65-i*.029,y,M+.6+i*.136),.009)
    for i in range(5):
        box("8f897b",-2.817,-2.811,3.09,8.3,M+.26*i,M+.26*i+.006)
        for y in (3.66,4.82,5.98,7.14):
            y+=.5*(i%2)
            box("8f897b",-2.817,-2.811,y,y+.005,M+.26*i,M+.26*(i+1))
    # Flush drain and trapped leaves at the heel of the retaining wall.
    for x,y,Y in ((-2.187,3.05,7.79),(4.83,3.19,7.92)):
        box(ink,x,x+.116,y,Y,M+.002,M+.008)
        for q in np.arange(y,Y-.028,.057):
            box(zinc,x+.003,x+.114,q,q+.022,M+.007,M+.011)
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
        box(ink,-2.828,-2.79,y,y+.23,M+.56,M+.71)
        box(shine,-2.791,-2.788,y+.017,y+.21,M+.58,M+.65)

def foliage(x,y,z,r):
    # Unequal lengths, curled edges and a central fold. Keep the stem inside the soil.
    for i in range(17):
        a=2.4*i+random.uniform(-.18,.18)
        reach=r*random.uniform(.38,.92)
        up=r*random.uniform(.31,.95)*(1.26-reach/r*.57)
        color=random.choice(["375b38","305437","56723b","758743","234231","40683f"])
        leaf=finish(color,-4)
        prev=None
        for k in range(7):
            q=k/6
            d=reach*(.058+q*q*.941)
            height=up*(1.04*sin(q*2.05)-q*q*q*.59)
            w=reach*(.02+.15*sin(pi*(q**1.29))**.8)
            if k==6:w*=.15
            center=(x+cos(a)*d,y+sin(a)*d,z+height)
            bend=.61*cos(q*2.3+i)
            row=[add(center,(-sin(a)*w*v,cos(a)*w*v,w*(v*bend-.33*abs(v)))) for v in (-1,0,1)]
            if prev:
                for j in (0,1):
                    poly=[prev[j],row[j],row[j+1],prev[j+1]]
                    face(leaf,poly);face(leaf,poly[::-1])
            prev=row
def pot(x,y,z,r=.25):
    tube("aa5c3a",(x,y,z),(x,y,z+r*1.23),r*.7,10,r)
    tube("cb7950",(x,y,z+r),(x,y,z+r*1.24),r*1.045,10)
    tube("433731",(x,y,z+r*1.23),(x,y,z+r*1.27),r*.94,10)
    foliage(x,y,z+r*1.24,r*2.6)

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
            b("525d59",u-.372,u+.141,.489,.497,z+.06+.035*j,z+.075+.035*j)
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
        if kind!=1:self.awning(x-.14,w+.28,z+2.86,.77,steel if kind==0 else "885337")
        if kind!=3:self.plant(x+.07,.611,z,.224)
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

def turnhouse():
    zone("Court-home")
    f=Front(0,8.5)
    f.B(limestone,-6.38,3.35,.004,.23,4.34,4.63)
    f.B(stone,-6.38,3.35,.002,.177,6.42,6.705)
    f.B(limestone,-6.45,3.52,.009,.31,12.54,12.88)
    for i in [-5.11,-2.72,.04,2.24]:
        f.window(i,1.74,10.01,2,3,steel,limestone,i==.04)
    f.window(-4.46,2.26,4.91,1.26,4)
    f.window(-1.08,1.83,4.92,1.28)
    f.air(-2.74,5.06);f.stack(-5.96,3.43,9.17)
    f.B(limestone,.11,3.37,.008,.83,4.38,4.62)
    f.B(limestone,.11,3.37,.008,.85,6.36,6.5)
    f.window(1.77,2.96,4.67,1.68,5)
    f.B(stone,.31,3.18,.678,.744,4.63,5.25)
    for j in range(23):
        for k in range(3):
            u=.38+j*.121
            f.B("675748",u,u+.041,.743,.753,4.73+.151*k,4.786+.151*k)
    for u in (.234,3.22):f.B(steel,u,u+.066,.69,.767,4.53,6.428)
    for u in (.55,1.24,2.07,2.65):f.plant(u,.45,4.62,.252)
    for u in (.64,1.26,2.76):f.plant(u,.67,5.25,.129)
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
    for u in (-1.987,1.013):
        f.B(stone,u,u+.162,.167,.306,1.67,4.34)
    # Deep shopfront against the landing. A separate post signs the public passage.
    f.shop(1.59,1.583,M,1)
    f.B(teak,1.118,1.55,.224,.397,2.016,4.07)
    sign(f,"江湾装订",1.15,.409,3.922,.35,True)
    f.light(-2.23,.103,3.48)
    f.light(1.347,.418,4.057)
    f.B("767665",-2.67,-2.26,.007,.038,2.24,2.96)
    f.B("dbbd83",-2.62,-2.32,.042,.047,2.58,2.89)
    for j in range(8):
        f.B("7f5035",-2.6,-2.42+.077*cos(j),.047,.05,2.604+.031*j,2.612+.031*j)
    for j in (0,1,2):
        f.B(["769a95","d5d3ac","bc7051"][j],-2.652+j*.132,-2.535+j*.132,.05,.057,2.366+.012*j,2.533+.007*j)
    f.B("757069",-6.28,-6.163,.009,.29,3.6,12.59)
    for y in (9.31,11.75,13.85):
        box(steel,-1.84,1.045,y-.052,y+.057,4.102,4.326)
        box(shine,-.75,.072,y-.059,y+.066,4.075,4.107)
        for x in (-1.85,.992):box(limestone,x,x+.058,y-.116,y+.12,.04,4.11)
    back=Front(3.31,14.4,pi)
    apartment(back,9.61,3.37,3,3,False)
    back.shop(.22,1.71,.008,3)
    back.shop(5.64,3.33,.008)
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
        for x in np.linspace(-9.66,5.071,19):
            if y>9 or x< -1.9 or x>1.39:
                box(steel,x-.036,x+.036,y-.073,y+.051,6.676,9.45)
        for a,b in ([(-9.62,-1.89),(1.39,5.04)] if y<9 else [(-9.62,5.04)]):
            for h in (6.69,7.15,8.96,9.365):
                box(steel,a,b,y-.076,y+.067,h,h+.078)
            tube(brass,(a,y+(.123 if y<9 else -.119),7.69),(b,y+(.123 if y<9 else -.119),7.69),.035)
    for x in np.arange(-9.2,5,.287):
        box(wood,x,x+.147,8.58,10.704,9.394,9.427)
    for x in (-8.6,-5.8,-3.15,-.23,2.67,4.37):
        box(shine,x,x+.082,9.27,10.02,9.321,9.395)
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
    apartment(Front(-9.6,18.5,pi),7.4,2.21,4,2)
    for x in (-8.96,-7):
        y=0
        tube("dcc69b",(x,.066,H+.013),(x,9.96,4.214),.017,5)

def finish_street(data):
    random.seed(771)
    turnhouse()
    fig(data)
