"""River, east-bank hills, landings and the morning ferry."""
from geometry import *
from street import Front,apartment,pot,inject

def opposite_bank():
    zone("FarHills")
    rng=random.Random(73)
    # Faceted distant ridgeline on the opposite bank, separate from the towers.
    for y,m in [(259,"547575"),(332,"687e83")]:
        outline=[]
        for i in range(125):
            x=-475+i*8
            h=18+17*sin(i*.207)+5*sin(i*.5)+rng.random()*4+(y-240)*.33
            if i:
                p=outline[-1]
                face(m,[(x-8,y,-1),(x,y,-1),(x,y,h),p])
            outline.append((x,y,h))
    box("526664",-335,335,153,248,-1.6,2.4)
    for i in range(90):
        x=-268+i*6
        h=rng.uniform(3.1,7.4)
        pad(rng.choice(["426457","2a5041","53725a"]),x,x+7.57,153.1,158,2,h,1.41)
    zone("FarOffices")
    for i in range(54):
        x=-325+12.4*i+rng.uniform(-2,2)
        y=rng.uniform(169,211)
        h=rng.uniform(7,26)+17*(1+sin(i*.642))**2*.54
        w=rng.uniform(6,11)
        tone=rng.choice(["9da8ab","859d9e","78949f","82939b","677d89","8e9996"])
        box(tone,x,x+w,y,y+8,2,h)
        if i%4:box("96a3a7",x+1,x+w-1,y+1,y+5,h,h+1.82)
        step=1.75 if i%3 else 2.23
        for z in np.arange(4,h-.36,step):
            box("536b7d",x+.23,x+w-.23,y-.071,y+.057,z,z+.833)
        for q in range(0,5 if i%2 else 2):
            u=x+.33+q*(w-.8)/(4 if i%2 else 1)
            box("b0b8ae",u,u+.26,y-.144,y,3,h)
        if i%5==1:tube("718190",(x+w*.5,y+1,h),(x+w*.5,y+1,h+6),.087,5)
    for x in [-263,237]:
        box("66818b",x,x+24,-66,238,-2,8)
        for j in range(20):
            y=11*j
            box("91a1a5",x,x+13,y,y+9,8,rng.uniform(12,55))
    # Raised roadway follows rather than blocks the waterline.
    box("858b89",-175,176,136,142,6.9,7.65)
    for x in range(-174,175,18):box("808784",x,x+1.47,138,139.34,-1.18,7.01)

def ferry(cx,y,s):
    zone("Launch")
    def B(m,x,X,d,D,z,Z):
        box(m,cx+x*s,cx+X*s,y+d*s,y+D*s,-1.02+z*s,-1.02+Z*s)
    blue="1a475e"
    for h,Z,w,l,m in ((-.25,.56,2.39,9.28,blue),(.56,.74,2.47,9.36,"283639"),
                         (.74,1.17,2.403,9.19,cream),(1.17,1.25,2.46,9.32,orange),
                         (1.25,2.26,2.06,7.72,"234355"),(2.26,2.53,2.39,8.16,cream),
                         (2.53,3.69,1.73,5.1,steel),(3.69,3.88,2,5.42,cream)):
        hull=[(-l,-.76*w),(-l+.7,-w),(l-2,-w),(l,-.48*w),(l+.23,0),
              (l,.48*w),(l-2,w),(-l+.7,w),(-l,.76*w)]
        prism(m,[(cx+x*s,y+v*s) for x,v in hull],-1.02+s*h,-1.02+s*Z)
    for i in range(-6,8):
        x=i*1.04
        B(cream,x,x+.096,-2.096,-1.92,1.24,2.35)
        if -4<=i<=4:B("bec9c0",x,x+.08,-1.78,-1.57,2.53,3.7)
    B(cream,.55,.699,-.03,.04,3.82,5.591)
    B(cream,.03,1.09,-.09,.112,5.2,5.29)
    B("aa4325",-1,.16,-.52,.6,3.87,4.48)
    for x in (-6.46,-3,2.35,6.58):
        tube("223035",(cx+x*s,y-2.5*s,-1.02+.46*s),(cx+x*s,y-2.5*s,-1.02+1.22*s),.132*s)
    for j in range(23):
        x=cx+random.uniform(-13,7)*s
        d=y-2.5*s-random.uniform(.06,.95)*s
        box("b7d5d7",x,x+random.uniform(.3,2.2),d,d+.068,-1.036,-1.003)

def shore(data):
    opposite_bank()
    ferry(3.5,59,1.16)
    ferry(-54,105,1)
    zone("WharfNorth")
    for x in (-17.56,-12,-6,.6,6.45,12.14,18.37,23.28):
        pad(stone,x-.215,x+.215,25.14,25.724,-.06,1.074,.045,True)
        edge(limestone,x-.242,x+.242,25.11,25.766,1.07,1.164)
        tube(ink,(x,25.42,1.15),(x,25.42,1.219),.127)
        tube(cream,(x,25.42,1.217),(x,25.42,1.434),.107)
        tube(ink,(x,25.42,1.424),(x,25.42,1.48),.128)
    for x in (-16.07,-8.39,2.3,14):
        tube(ink,(x,24.86,.002),(x,24.86,.36),.119,10)
        tube(ink,(x,24.86,.33),(x,24.86,.41),.199,12)
        clip(x-.144,x+.144,24.7,25,0,.39)
    # Floating pontoon and access ramp behind the low quay rail.
    box(dark,9.81,27.83,30.5,34.57,-1.44,-.34)
    edge(stone,9.73,27.92,30.43,34.62,-.34,-.163)
    for x in [10,14,18,22,26]:
        box(steel,x,x+.091,31.75,31.86,-.19,2.332,True)
        box(steel,x,x+.091,34.27,34.39,-.19,2.51)
        tube("374145",(x,31.39,-1.2),(x,31.39,.086),.144)
    box(limestone,9.73,26.87,31.49,34.55,2.31,2.55)
    for x in [15.88,18.07]:
        tube(zinc,(x,25.5,1.02),(x,30.87,.873),.054)
        tube(zinc,(x,25.5,.12),(x,30.87,-.019),.051)
        for i in range(9):
            y=25.53+i*.582
            tube(zinc,(x,y,.1-i*.016),(x,y+.577,1.02-i*.016),.034)
            tube(zinc,(x,y,1.02-i*.016),(x,y+.577,.1-i*.016),.027)

    # The left edge of the ferry slips out of the frame behind the porters' rooms.
    zone("Porters")
    box(finish("cab89e",0,.44,2),23.14,31.76,-2.8,21.368,-.37,8.41,True)
    g=Front(23.14,21.368,-pi/2)
    apartment(g,23.9,3.707,1,6,False)
    for j in range(4):
        g.window(1.68+j*3.46,2.9,.825,2.346,4)
    g.B(limestone,-.16,23.93,.033,.62,3.29,3.72)
    h=Front(31.76,21.368,pi)
    apartment(h,8.62,3.707,1,3,False)
    for u in (1.36,4.13,6.98):h.window(u,2.422,.79,2.12,3)
    h.B(limestone,-.05,8.78,.002,.821,3.29,3.72)
    h.B(orange,-.04,8.72,.616,.841,3.324,3.41)
    # Newspaper kiosk and folded sunshade narrow the view from above the stairs.
    # The quay opens past the kiosk, never by toggling visibility.
    zone("QuayPaper")
    box(steel,.32,3.18,16.63,18.98,0,2.76,True)
    edge(limestone,.179,3.31,16.29,19.22,2.747,2.932)
    edge(jade,.121,3.375,16.23,19.258,2.915,3.024)
    a=Front(.32,18.98,-pi/2)
    a.window(1.18,1.948,.819,1.72,3,wood,teak)
    a.awning(.025,2.32,2.61,.452,steel)
    a.B(wood,.122,2.24,.001,.275,.76,.861)
    g=Front(.32,16.63)
    g.shop(.146,2.577,0,1)
    g.awning(-.025,2.93,2.65,.816,"ad5737")
    g=Front(3.18,18.98,pi)
    g.window(1.43,2.482,.87,1.606,3)
    g.B(wood,.147,2.749,.002,.321,.816,.911)
    for j in range(4):
        y=16.91+.536*j
        for k in range(3):
            box("e2c59e",.085,.258,y,y+.46,.862+.031*k,.89+.031*k)
    pot(3.87,17.078,.007,.346)
    zone("QuayWest")
    box(plaster,-26,-17.12,14.53,23.8,-.1,11.9,True)
    g=Front(-17.12,14.53,pi/2)
    apartment(g,9.22,3.01,3,3)
    for j in range(2):
        g.shop(4.32*j+.34,3.87,.016,j*2)
    # An occupied corner screens the end of the lower alley without closing its return.
    box(finish("b9bab0",5,.49,2.7),-5.86,-2.19,14.416,18.04,-.19,8.37,True)
    front=Front(-2.19,18.04,pi)
    front.shop(.26,3.08,.014,3)
    front.window(1.74,2.41,4.18,1.93,4,steel,stone,True)
    front.B(limestone,-.08,3.76,.004,.27,7.9,8.117)
    lane=Front(-2.19,14.42,pi/2)
    lane.window(2.15,1.91,1.15,1.64,3)
    lane.window(2.15,1.91,4.61,1.95,3)
    lane.stack(.19,.22,8.03)
    # Independent riverfront fig. Keep roots outside public stair and walking line.
    for key in ("Fig_Bark","Fig_Leaf"):
        inject(data,key,(-11.56,21.53,.1),.885,2.21)
    clip(-12.25,-10.93,20.82,22.25,0,5)
    pad(stone,-13.44,-9.84,20.41,22.86,0,.235,.29,True)
    for x in (-14.36,-9.24):
        pot(x,22.15,0,.38)
