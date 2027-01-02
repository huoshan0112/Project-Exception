"""05B. A bookbinder, private rooms in a brick shell, and the rebuilt landing corner."""
from street import *

def shop_structure():
    # The grey walk and production walkthrough need the exact same openings.
    zone("Bindery")
    box(brick,1.05,1.568,8.5,12.465,0,4.34,True)
    box(brick,3.16,3.31,8.5,12.465,0,4.34,True)
    box(brick,1.05,3.31,12.465,14.4,0,4.34,True)
    box(brick,1.568,3.16,10.995,12.465,0,M+.011,True)
    box(wood,1.569,3.159,8.406,12.465,M-.011,M+.025,True)
    box(plaster,1.562,3.167,8.509,12.466,4.22,4.335)
    box(teak,1.633,2.914,9.984,10.495,M,M+.816,True)

def shop_shell(data):
    shop_structure()
    end=Front(1.57,12.463)
    end.B("8a714e",0,1.58,.003,.113,M,4.18)
    end.B(wood,-.044,1.632,.013,.272,M+.18,M+.956)
    paper=("9a4931","99724b","e3ba7f","c0bd93","6f886c","ced1b6","4c6763","436483","eddbbd")
    rng=random.Random(841)
    def shelves(f,u,d,count,z,levels):
        for j in range(levels):
            h=z+.355*j
            f.B(teak,u,u+.456*count,d,d+.282,h,h+.037)
            for k in range(count):
                a=u+k*.456
                f.B(wood,a,a+.029,d,d+.275,h,h+.357)
                if (j+k)%3==1:
                    b=h+.038
                    for q in range(rng.randint(4,7)):
                        t=rng.uniform(.018,.039);dx=rng.uniform(.054,.118)
                        f.B(rng.choice(paper),a+dx,a+dx+.308,d+.02,d+.251,b,b+t)
                        f.B("dbc9ae",a+dx+.014,a+dx+.306,d+.249,d+.258,b+.004,b+t-.003)
                        b+=t+.002
                else:
                    # Cloth-bound ledgers with rounded backs, worn ribs and visible fore-edges.
                    x=a+.044
                    while x<a+.398:
                        w=min(a+.441-x,rng.uniform(.031,.073))
                        top=h+rng.uniform(.246,.34)
                        e=d+rng.uniform(.187,.249)
                        cloth=finish(rng.choice(paper),0,.279,.484)
                        f.B("ccb88b",x+.002,x+w-.002,d+.044,e,h+.041,top-.003)
                        for v in (x,x+w-.003):
                            f.B(cloth,v,v+.003,d+.038,e+.002,h+.038,top)
                        # Three faces on the outward arc. Horizontal bands use the same curvature.
                        def spine(t,offset=0):
                            return f.xy(x+w*t,e+.007*sin(t*pi)+offset)
                        def stripe(m,z,Z,off):
                            for t in (0,1/3,2/3):
                                p,q=spine(t,off),spine(t+1/3,off)
                                face(m,[(*p,z),(*q,z),(*q,Z),(*p,Z)])
                        stripe(cloth,h+.039,top,.001)
                        if rng.random()>.4:
                            stripe("b59461",top-.035,top-.031,.0025)
                            stripe("bc995b",h+.062,h+.066,.0025)
                        else:
                            stripe("dbc591",top-.096,top-.047,.002)
                            for n in range(2):
                                f.B("82634e",x+w*.24,x+w*.748,e+.009,e+.0105,top-.081+n*.014,top-.077+n*.014)
                        x+=w+.003
    shelves(end,.041,.129,3,M+.976,3)
    side=Front(3.16,12.1,-pi/2)
    side.B("65503e",0,3.541,.003,.07,M+.151,M+2.274)
    shelves(side,.06,.07,7,M+.544,4)
    side.B(wood,.02,3.38,.02,.366,M,M+.552,True)
    # Fitted counter, paper, tools and screw press. Leave a full metre in front.
    edge(wood,1.578,2.939,9.911,10.544,M+.815,M+.899)
    for z in (M+.198,M+.46,M+.713):
        for x in (1.704,2.096,2.486):
            edge(wood,x,x+.346,9.95,10,z-.16,z+.041)
            tube(brass,(x+.157,9.951,z-.044),(x+.157,9.906,z-.044),.023)
    for z in (.901,1.123,1.405):edge(ink,1.721,2.096,10.033,10.328,M+z,M+z+.052)
    for x in (1.755,2.045):tube(ink,(x,10.211,M+.936),(x,10.211,M+1.458),.022)
    tube(zinc,(1.907,10.211,M+1.171),(1.907,10.211,M+1.599),.021)
    tube(wood,(1.754,10.211,M+1.574),(2.058,10.211,M+1.574),.018)
    # Cast corner bosses, a visible lead screw, carriage and handle ferrules.
    for x in (1.755,2.045):
        for z in (.943,1.123,1.418):
            tube(steel,(x,10.211,M+z),(x,10.211,M+z+.055),.034,12)
        for y in (10.068,10.287):
            tube(brass,(x,y,M+.953),(x,y,M+.961),.012,6)
    for i in range(12):
        z=M+1.184+i*.0171
        tube("757467",(1.907,10.211,z),(1.907,10.211,z+.006),.024,12)
    tube(steel,(1.907,10.211,M+1.45),(1.907,10.211,M+1.534),.041,16,.031)
    tube(brass,(1.907,10.211,M+1.522),(1.907,10.211,M+1.597),.033,14)
    for x in (1.746,2.046):
        tube(brass,(x,10.211,M+1.574),(x+.026,10.211,M+1.574),.023,12)
    for j in range(7):
        x=1.793+.0027*sin(j*3)
        z=M+.954+j*.0239
        box("decc9b",x,x+.218,10.064,10.314,z,z+.02)
        box(teak,x-.01,x+.223,10.057,10.315,z+.019,z+.024)
    # A wall-mounted swatch rail behind the press.
    wall=Front(1.568,9.747,pi/2)
    wall.B(wood,-.23,1.382,.01,.042,3.585,3.644)
    for j in range(6):
        u=-.144+j*.239
        wall.pipe(brass,u,.044,3.615,u,.139,3.615,.011)
        wall.B("baa884",u-.028,u+.028,.062,.092,3.518,3.629)
        for k in range(3):
            wall.B(finish(paper[(3*j+k)%9],0,.241,.573),u-.092,u+.096,.027*k+.035,.027*k+.051,3.153+.084*k+.025*cos(j),3.553)
        # Folded cloth swatches, brass eyelets and a maker's tab on the
        # outer sheet. Give each group a coherent binding and lining colour.
        z=3.321+.025*cos(j)
        wall.B(finish(paper[(j+4)%9],0,.34,.22),u-.092,u-.066,.105,.109,z+.002,3.55)
        wall.B("e4d5b4",u-.039,u+.084,.105,.111,z+.033,z+.103)
        thread=("633e30","664c31","405257")[j%3]
        for k,w in enumerate((.084,.065,.039)):
            h=z+.084-k*.016
            wall.B(thread,u-.029,u-.029+w,.111,.114,h,h+.006)
        wall.pipe(brass,u,.103,3.523,u,.114,3.523,.014)
        wall.pipe(ink,u,.115,3.523,u,.116,3.523,.006)
    for j in range(6):
        t=M+.899+j*.031
        dx=.014*cos(j)
        box(rng.choice(paper),2.191+dx,2.519+dx,9.99,10.284,t,t+.031)
        box(cream,2.201+dx,2.509+dx,9.986,10.007,t+.004,t+.028)
    for u in (2.236,2.461):
        tube("c8ac74",(u,9.977,M+.908),(u,9.977,M+1.091),.004,5)
        tube("c8ac74",(u,9.977,M+1.091),(u,10.286,M+1.091),.004,5)
    for j in range(3):
        x=2.625+.094*j
        tube(rng.choice(paper),(x,10.117,M+.9),(x,10.117,M+1.01),.039,12)
        tube("dfc385",(x,10.117,M+.933),(x,10.117,M+.988),.0395,12)
        tube("655633",(x,10.117,M+1.009),(x,10.117,M+1.023),.029,12)
    # A single articulated task lamp at the right of the press. Preserve
    # access from the front. Route the cord behind the drawer cabinet.
    y=10.429
    tube(steel,(2.74,y,2.58),(2.74,y,2.617),.091,20,.073)
    tube(brass,(2.74,y,2.617),(2.74,y,2.681),.031,12,.019)
    elbow=(2.832,y,2.984)
    head=(2.552,y-.108,3.242)
    for a,b in [((2.74,y,2.648),elbow),(elbow,head)]:
        tube(steel,a,b,.012,9)
        tube(brass,add(a,(0,.021,0)),add(b,(0,.021,0)),.007,7)
    for p in (elbow,head):
        tube(brass,sub(p,(0,.024,0)),add(p,(0,.044,0)),.026,12)
        tube(ink,sub(p,(0,.031,0)),sub(p,(0,.023,0)),.012,9)
    lip=(2.503,y-.136,3.125)
    tube(jade,lip,head,.111,24,.038)
    tube(brass,sub(lip,(0,0,.006)),add(lip,(0,0,.005)),.113,24)
    tube(finish("ffdc94",-5,1.58),sub(lip,(0,0,.015)),sub(lip,(0,0,.007)),.086,20,.104)
    tube(ink,(2.74,y+.083,2.603),(2.735,10.578,2.598),.004,6)
    tube(ink,(2.735,10.578,2.598),(2.692,10.547,2.141),.004,6)
    # A folded receipt slipped under the twine.
    box("dfca99",2.309,2.506,10.006,10.139,2.765,2.769)
    for j in range(3):
        box("73624f",2.329,2.39+.017*j,10.028+.024*j,10.032+.024*j,2.769,2.77)
    tube("a4482e",(2.475,10.09,2.769),(2.475,10.09,2.771),.014,12)
    for y in (8.96,11.74):
        tube(ink,(2.334,y,3.772),(2.334,y,4.231),.014)
        tube(steel,(2.334,y,3.69),(2.334,y,3.813),.18,20,.064)
        tube(shine,(2.334,y,3.64),(2.334,y,3.691),.077,16,.135)
    for x in (1.58,3.116):
        box(wood,x,x+.053,8.412,8.609,M,4.237)
        for i in range(3):
            u=x+(.071 if x>2 else -.071)*(i+1)
            box(teak,u,u+.031,8.112+i*.042,8.507,M+.01,3.81)
            box(glass,u+.011,u+.02,8.096+i*.042,8.461,M+.741,3.669)
    for j in range(8):
        x=1.568+.2*j
        box(teak,x,x+.031,8.441,8.521,3.741,4.238)
    box(glass,1.59,3.15,8.47,8.493,3.812,4.184)
    for h in (3.76,4.176):
        box(teak,1.53,3.222,8.399,8.55,h,h+.056)
    front=Front(0,8.5)
    front.awning(1.512,1.766,4.223,.647,"5e6e57")
    front.B(teak,1.107,1.544,.114,.343,2.017,4.109)
    for side in (1.118,1.511):
        front.B("b48958",side,side+.017,.34,.356,2.099,4.017)
    for h in (2.09,4.014):
        front.B("b48958",1.117,1.53,.34,.356,h,h+.021)
        for x in (1.164,1.484):
            front.pipe(brass,x,.341,h+.055 if h<3 else h-.041,x,.368,h+.055 if h<3 else h-.041,.015)
    sign(front,"江湾装订",1.14,.367,3.882,.367,True)
    front.light(1.322,.388,4.079)
    # The larger earthenware pot stands beside the downriver jamb.
    front.B(stone,1.58,3.24,.016,.38,M-.022,M+.055)
    # The former 16 mm polished rods flashed at the fork. Use broad, brushed
    # grip inlays set flush into the sill with no tubular reflection.
    for j in range(2):
        y=8.175+j*.095
        box(finish("827e70",4,.52,.48),1.773,3.071,y,y+.046,M+.049,M+.058)

def work_window(f,x,X):
    # Above the passage an inward view to the writing desk, a cracked-open
    # steel casement and an angled shutter break the repeated flush panes.
    from living import vines
    b=f.B
    b(glass,x,X,-.168,-.155,6.032,6.21)
    for u in (x,x+.49,X-.506,X):
        b(steel,u-.022,u+.025,-.146,-.045,4.961,6.219)
    for l,r in ((x+.027,x+.466),(X-.476,X-.022)):
        b(glass,l,r,-.166,-.153,5.013,5.985)
    b(steel,x+.489,X-.51,-.151,-.052,5.115,5.163)
    b(glass,x+.505,X-.53,-.168,-.155,5.011,5.11)
    for a,d,rot in ((x+.508,-.087,-.941),(X-.918,.182,.584)):
        leaf=Front(*f.xy(a,d),rot)
        w=.458
        for h in (5.166,5.927):
            leaf.B(steel,0,w,-.026,.023,h,h+.043)
        for u in (0,w-.035):
            leaf.B(steel,u,u+.035,-.025,.025,5.205,5.929)
        leaf.B(glass,.036,w-.037,-.008,.006,5.211,5.926)
        leaf.pipe(brass,w-.045,.039,5.193,w-.045,.039,5.357,.009)
    # Walnut drawer unit, old radio with a dial, ledgers and task lamp.
    b(teak,x+.18,X-.064,-1.414,-.585,5.102,5.318)
    b(wood,x+.116,X-.023,-1.389,-.549,5.307,5.358)
    b(wood,-1.801,-1.324,-1.071,-.737,5.355,5.647)
    b("663719",-1.788,-1.343,-.744,-.729,5.369,5.628)
    for i in range(6):
        z=5.402+i*.037
        b("bb8858",-1.751,-1.506,-.733,-.715,z,z+.019)
    b("d5bf99",-1.493,-1.362,-.735,-.721,5.52,5.599)
    for u in (-1.453,-1.397):f.pipe(brass,u,-.752,5.437,u,-.695,5.437,.021)
    b(steel,-.843,-.511,-.971,-.687,5.352,5.387)
    f.pipe(brass,-.616,-.771,5.38,-.551,-.904,5.789,.014)
    f.pipe(brass,-.551,-.904,5.789,-.916,-.714,5.859,.014)
    tube(jade,(*f.xy(-.916,-.714),5.717),(*f.xy(-.916,-.714),5.857),.145,18,.061)
    tube(shine,(*f.xy(-.916,-.714),5.689),(*f.xy(-.916,-.714),5.716),.065,14,.127)
    for i in range(4):
        z=5.361+.034*i
        b(("ad8e5e","705746","48726d","9c6636")[i],-1.279+i*.018,-.986,-1.012,-.643,z,z+.028)
    for u in (-1.852,-.399):
        f.pipe(steel,u,.012,4.694,u,.339,4.888,.016)
        b(steel,u-.023,u+.024,.016,.362,4.879,4.929)
    b(teak,-1.957,-.307,.019,.392,4.918,4.984)
    for u,r in ((-1.767,.098),(-.621,.116),(-.427,.087)):
        f.plant(u,.28,4.984,r)
    b("a64e35",-1.609,-1.142,.121,.351,4.986,5.127)
    vines(f,-1.552,.344,5.139,.604,4,121)


def flats(data):
    zone("Lodging")
    # Real openings. The window sits behind the outer brick face, with a second
    # plane of shutters and a lit interior one room-depth behind the frame.
    box(brick,-6.33,3.31,10.064,14.4,4.33,6.65,True)
    box(brick,-6.33,3.31,8.5,10.064,4.33,4.934,True)
    box(plaster,-6.33,3.31,8.5,10.064,6.311,6.65,True)
    for x,X in ((-6.33,-5.621),(-3.381,-2.048),(-.117,.181),(3.12,3.31)):
        box(brick,x,X,8.5,10.064,4.927,6.32,True)
    f=Front(0,8.5)
    for j,(x,X) in enumerate(((-5.622,-3.38),(-2.049,-.116),(.18,3.122))):
        f.B("8a775e",x,X,-1.541,-1.499,4.924,6.321)
        f.B(wood,x+.04,X-.054,-1.494,-1.133,4.931,5.283)
        for k in range(6):
            a=x+.147+k*.063
            f.B("695745",a,a+.051,-1.122,-.904,5.294,5.561+.082*sin(k))
        f.B(stone,x-.053,X+.063,-.294,.139,4.856,4.969)
        f.B(limestone,x-.049,X+.071,-.14,.057,6.244,6.345)
        for h in (4.969,5.987,6.206):f.B(steel,x,X,-.145,-.053,h,h+.042)
        if j!=1:
            f.B(glass,x,X,-.168,-.155,4.988,6.212)
            for u in np.linspace(x,X,5):f.B(steel,u-.025,u+.024,-.147,-.049,4.969,6.24)
        else:
            work_window(f,x,X)
        # Pleated cotton, individually drawn back.
        for side in (0,1):
            count=(6+j*2) if side==0 else 3+j
            for i in range(count):
                u=(x+.017+i*.056) if side==0 else X-.073-i*.056
                d=-.341+.041*sin(i*2.3)
                f.B(["a69470","86a3a1","bfab8d"][j],u,u+.062,d-.052,d,4.986+.024*sin(i),6.186)
        if j==1:
            f.awning(x-.08,X-x+.16,6.48,.52,"536b54")
        if j==0:
            for u in np.arange(x+.08,X,.139):f.pipe(steel,u,.094,4.963,u,.094,6.256,.011)
            f.B(steel,x,X,.09,.12,5.427,5.471)
    # Sunroom over the bookbinder, a solid pierced apron and an open return.
    f.B(limestone,.05,3.457,.024,1.305,4.354,4.564)
    f.B(stone,.07,3.481,.028,1.338,6.377,6.568)
    f.B(steel,.042,3.506,.021,1.393,6.544,6.618)
    f.B(wood,.134,3.394,.034,1.195,6.314,6.37)
    for u in (.172,1.08,1.941,2.66,3.341):
        f.B(steel,u-.031,u+.032,1.154,1.226,4.54,6.384)
    for x in (.172,3.341):
        for d in (.039,.601):
            f.B(steel,x-.033,x+.036,d,d+.047,4.542,6.368)
        for h in (4.594,5.212,6.051,6.284):f.B(steel,x-.033,x+.036,.022,1.181,h,h+.049)
        f.B(glass,x-.004,x+.01,.043,1.153,4.59,6.293)
    for h in (4.594,5.212,6.051,6.284):
        f.B(steel,.169,3.379,1.16,1.211,h,h+.049)
    f.B(glass,1.977,3.31,1.182,1.201,4.64,6.28)
    f.B(glass,.193,1.972,1.183,1.2,6.098,6.267)
    for i in range(5):
        h=4.584+i*.121
        f.B(limestone,.157,1.977,1.119,1.203,h,h+.057)
        if i<4:
            for x in np.arange(.159,1.9,.109):
                f.B(limestone,x,x+.042,1.122,1.209,h+.055,h+.125)
    f.B(limestone,.127,1.997,1.068,1.267,5.122,5.19)
    for u,r in ((.34,.124),(.74,.168),(1.48,.203),(1.874,.101)):f.plant(u,1.147,5.19,r)
    # Creeper and the reading table are placed in the overhanging bay.
    f.B(teak,2.791,3.079,.061,.791,4.563,5.354)
    f.stack(3.268,2.01,2.27)
