"""River, east-bank hills, landings and the morning ferry."""
from geometry import *
from street import Front,apartment,pot,inject

def opposite_bank():
    from horizon import ridge,crown
    ridge()
    rng=random.Random(73)
    # The lane opens a view upstream, past the ends of the old tree belt.
    # Wrap a second low headland around the back of that bend.
    for i in range(50):
        y=-221+i*5
        x=-227+7*sin(i*.235)
        h=14+3*sin(i*.396)+2.3*cos(i*.764)
        box("445c4d",x-26,x,y,y+5.13,-1.56,h)
        crown(rng,x-1,y+2,h,6.23,("395031","415d33","384c2a")[i%3])
    rng=random.Random(73)
    for x in [-263,237]:
        box("66818b",x,x+24,-66,238,-2,8)
        # A narrow tree belt, hillside and window bands keep the side view of the
        # river continuous. Only the bank-facing surface needs those distant bands.
        facing=x+24 if x<0 else x
        s=1 if x<0 else -1
        box("394f43",min(facing,facing+s*8.7),max(facing,facing+s*8.7),-62,243,-1.23,6.33)
        for j in range(26):
            y=11*j-58
            h=rng.uniform(17,44)+6*sin(j*.54)
            box(finish(("7a8a84","867f73","728895","566973")[j%4],-12),x,x+24,y,y+9,8,h)
            if j%3==1:box("909c9d",x+2,x+17,y+2,y+7,h,h+1.9)
            for k in range(3):
                a=facing+s*rng.uniform(4,7)
                tube("40503a",(a,y+k*3.87,-1.16),(a,y+k*3.87,8.92),.64,6)
                crown(rng,a,y+k*3.87,rng.uniform(6.9,11.7),4.63,("41573a","384f29","365136")[k])
            a=x-13*s
            f=[(a,v,h) for v,h in ((y,-1),(y+11,-1),(y+11,29+19*sin((j+1)*.49)),(y,29+19*sin(j*.49)))]
            face("577673",f if s==1 else f[::-1])

def ferry(cx,y,s,roof=True):
    zone("Launch")
    def P(a,b,c):return cx+a*s,y+b*s,-1.02+c*s
    def B(m,x,X,d,D,z,Z):
        box(m,cx+x*s,cx+X*s,y+d*s,y+D*s,-1.02+z*s,-1.02+Z*s)
    def pipe(m,a,b,r=.031):
        tube(m,P(*a),P(*b),r*s,7,caps=False)
    def deck(m,x,X,w,z,Z,r):
        pad(m,cx+x*s,cx+X*s,y-w*s,y+w*s,-1.02+z*s,-1.02+Z*s,r*s)
    # A flared bow, low rubber rubbing rail and rising sheer. Stations
    # describe the waterline, not a stack of superimposed deck slabs.
    blue="254758" if roof else "346358"
    rubber="252f30"
    stations=[(-9.06,1.63),(-8.92,2.07),(-8.49,2.31),(-7.5,2.43),(-5,2.45),
              (3.74,2.45),(5.62,2.39),(6.82,2.21),(7.83,1.87),
              (8.68,1.38),(9.26,.788),(9.66,.25),(9.71,0)]
    for h,w,m in ((-.34,.84,blue),(.21,.946,blue),(.68,1,blue),(.72,1.046,rubber),
                  (.89,1.046,rubber),(.9,1.01,cream),(1.161,1.03,cream),
                  (1.253,1.039,"b45432"),(1.307,1.039,cream)):
        def point(x,b):
            bow=max(0,(x-4)/5.71)**2
            return P(x+bow*.54*(h-1.),b*w,h+bow*.573+.16*max(0,-(x+7)/2))
        row=[point(x,-b) for x,b in stations]+[point(x,b) for x,b in stations[-2::-1]]
        if h>0:
            for i in range(len(row)):
                face(m,[last[i-1],last[i],row[i],row[i-1]])
        last=row
    # Keep the slightly non-planar top triangulated from inside the hull.
    for i in range(len(row)):
        face("aeb3a9",[P(0,0,1.31),row[i-1],row[i]])
    deck(cream,-7.93,6.74,2.107,1.28,1.759,.391)
    deck("213f4b",-7.7,6.53,2.021,1.758,2.836,.433)
    deck(cream,-8.28,7.26,2.328,2.82,3.027,.526)
    deck(blue,-8.32,7.305,2.357,3.022,3.096,.531)
    for i in range(12):
        x=-7.25+i*1.093
        B(("345360","284953","334f56","213f49")[i%4],x,x+.989,-2.035,-2.017,1.78,2.752)
        B(cream,x-.075,x+.023,-2.095,-1.98,1.74,2.837)
    for x in (-7.344,-.681,5.701):
        B(cream,x,x+.46,-2.104,-1.989,1.318,2.846)
    for x in (-7.08,-4.08,-1.23,1.89,4.91):
        pipe(ink,(x,-2.592,.491),(x+.112,-2.516,1.291),.121)
        pipe("908b77",(x+.112,-2.516,1.291),(x+.25,-2.109,1.937),.024)
    for i in range(9):
        x=-7.72+i*1.055
        pipe(cream,(x,-2.161,3.088),(x,-2.161,3.916),.035)
    for z in (3.413,3.929):
        pipe(cream,(-7.814,-2.161,z),(.941,-2.161,z),.039)
    deck(cream,.51,6.489,1.923,3.073,3.59,.4)
    deck("233f50",.678,6.51,1.896,3.588,4.532,.544)
    for x in (1.128,2.047,3.489,4.892,5.933):
        pipe(cream,(x,-1.926,3.57),(x+.137,-1.926,4.512),.069)
    deck(cream,.27,6.931,2.069,4.484,4.679,.459)
    if roof:
        deck("265665",-7.395,.431,2.113,4.206,4.343,.267)
        for x in (-7.012,-4.729,-2.468,-.116):
            pipe(cream,(x,-1.95,3.071),(x,-1.95,4.228),.048)
    for m,z,Z in ((cream,3.086,4.16),("ba4829",4.16,4.746),(rubber,4.746,4.934)):
        tube(m,P(-1.95,0,z),P(-1.95,0,Z),s*.536,12)
    pipe(cream,(3.62,0,4.592),(3.388,0,6.284),.07)
    pipe(cream,(2.792,0,5.714),(4.137,0,5.714),.047)
    pipe(ink,(4.761,0,4.63),(4.817,0,5.743),.025)
    for x in (-6.183,-2.64):
        for j in range(16):
            a,b=j*pi/8,(j+1)*pi/8
            pipe("da5c31" if j%4 else cream,(x+.278*cos(a),-2.211,3.595+.278*sin(a)),
                 (x+.278*cos(b),-2.211,3.595+.278*sin(b)),.071)

def shore(data):
    opposite_bank()
    ferry(3.5,59,1.16)
    ferry(-54,105,.826,False)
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
    import jetty
    jetty.wall()
    jetty.gangway()

    # The left edge of the ferry slips out of the frame behind the porters' rooms.
    import waterside
    waterside.wing()
    # Newspaper kiosk and folded sunshade narrow the view from above the stairs.
    # The quay opens past the kiosk, never by toggling visibility.
    zone("QuayPaper")
    import newsstand
    newsstand.open_counter()
    pot(3.87,17.078,.007,.346)
    zone("QuayWest")
    # The lower portal and rooms above it share the hillside shell.
    g=Front(-17.12,14.53,pi/2)
    apartment(g,9.22,3.01,3,3)
    g.shop(.34,3.87,.016,0)
    # An occupied corner screens the end of the lower alley without closing its return.
    from living import waterfront_bay
    waterfront_bay()
    lane=Front(-2.19,14.42,pi/2)
    lane.stack(.19,.22,8.03)
    # Independent riverfront fig. Keep roots outside public stair and walking line.
    for key in ("Fig_Bark","Fig_Leaf"):
        inject(data,key,(-11.56,21.53,.1),.885,2.21)
    clip(-12.25,-10.93,20.82,22.25,0,5)
    pad(stone,-13.44,-9.84,20.41,22.86,0,.235,.29,True)
    for x in (-14.36,-9.24):
        pot(x,22.15,0,.38)
