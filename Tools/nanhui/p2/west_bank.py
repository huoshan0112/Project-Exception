"""The uphill repair shop, yellow family rooms and disused pumping house."""
from printworks import *
from bank_house import balcony,eaves,glazed,door
from hillside import at,width

tin=finish('596e69',4,.362,1.441)
darkwood=finish('653b24',3,.714,1.872)
ocher=finish('d79d60',0,.641,1.741)
lacquer=finish('914833',3,.293,1.271)
bluestone=finish('575a58',17,.758,1.21)
shale=finish('414643',5,.69,.742)
green=finish('345844',3,.509,1.16)
chalk=finish('dbd1b5',0,.709,1.587)
amber=finish('f6c67b',-5,1.219)


def cut_room(f,x,w,d,z,h,m):
    # A recess with an actual floor and window returns for grazing views.
    b=f.B
    b(m,x,x+w,-d-.079,-d,z,h)
    for a in (x,x+w-.135):
        b(m,a,a+.135,-d,.016,z,h)
    b(darkwood,x,x+w,-d,.032,z,z+.092)
    b(oak,x,x+w,-d,.027,h-.09,h)
    for j in range(4):
        a=x+.351+(w-.702)*j/3
        b(darkwood,a,a+.067,-d,.138,h-.166,h-.08)


def blades(f,x,d,z,w,h,m):
    for u in (x,x+w-.041):
        f.B(m,u,u+.041,d,d+.069,z,z+h)
    for t in (z,z+h-.06,z+h*.586):
        f.B(m,x,x+w,d,d+.073,t,t+.058)
    for j in range(1,int(h/.086)):
        y=z+j*.086
        # angled cross section; the top glints but the lower gap stays dark
        q=[(*f.xy(u,v),k) for u,v,k in ((x+.039,d+.021,y+.056),
            (x+.039,d+.082,y-.016),(x+w-.039,d+.082,y-.016),(x+w-.039,d+.021,y+.056))]
        face(m,q)
        face(soot,q[::-1])


def gable(f,a,w,z,height,depth,mat,over=.279):
    # Two solid fascias in front of real pitches. Tile ridges and gutter
    # lips turn around the end walls.
    l,r,c=a-over,a+w+over,a+w/2
    front=.546
    def p(x,d,h):return (*f.xy(x,d),h)
    tri=[p(a,.044,z),p(a+w,.044,z),p(c,.044,z+height)]
    face(mat,tri)
    for u in (l,r):
        ridge=z+height
        A,B=p(u,front,z),p(u,-depth,z)
        C,D=p(c,-depth,ridge),p(c,front,ridge)
        q=[A,B,C,D]
        face(shale,q if u>c else q[::-1])
        face(darkwood,q[::-1] if u>c else q)
        tube(ash,A,D,.117,8)
        tube(tin,A,B,.072,9)
        n=round(abs(u-c)/.169)
        for k in range(n):
            t=(k+.53)/n
            v=u*(1-t)+c*t
            h=z+t*height+.031
            f.pipe(shale if k%3 else tin,v,front+.061,h,v,-depth,h,.056)
        for j in range(5):
            t=.183+j*.166
            v=u*(1-t)+c*t
            f.B(oak,v-.051,v+.058,.021,front,z+t*height-.216,z+t*height-.071)
    f.pipe(ash,c,front+.034,z+height+.018,c,-depth,z+height+.018,.096)


def boatshed(data):
    # Resident boat-fitter's open repair bench. Feet stay clear of the
    # passage. Daylight enters through the ribbon above the heavy shutters.
    zone('Shipwright')
    f=Front(-18.001,2.633,pi)
    b=f.B
    b(oldred,0,6.767,-3.563,.07,1.552,3.513)
    b(edgecap,-.026,6.796,.039,.184,3.451,3.564)
    cut_room(f,0,6.767,3.403,3.519,6.132,'8c7354')
    b(oldred,.054,6.721,-.221,.066,3.528,3.969)
    b(ash,.036,6.773,-.238,.266,3.911,4.011)
    b(oak,.275,6.482,-1.067,-.041,3.93,4.064)
    for j,x in enumerate((.126,1.557,4.804,6.626)):
        b(chalk,x-.104,x+.103,-.348,.229,3.48,6.039)
        b(ash,x-.127,x+.131,-.325,.271,3.549,3.811)
        b(edgecap,x-.151,x+.151,-.346,.341,5.747,5.96)
        f.pipe(darkwood,x,.173,5.321,x,.863,5.841,.064)
    b(iron,-.093,6.929,.021,.912,5.81,5.947)
    b(darkwood,.036,6.741,.032,.188,5.489,5.622)
    b(glass,.143,6.626,.046,.061,5.617,5.831)
    for j in range(15):
        x=.168+j*.461
        b(green,x,x+.032,.057,.106,5.589,5.826)
    for x in (.269,.866,4.981,5.73):
        blades(f,x,.106,4.011,.564 if x<3 else .717,1.502,green)
    for x in (1.783,4.697):
        casement(f,x,.659 if x<2 else -.639,4.041,1.441,.175,1.177 if x<2 else -1.167,green)
    for y in (4.37,4.833,5.239):
        b(oak,.316,6.489,-3.39,-2.973,y,y+.057)
    for k in range(11):
        u=.521+k*.517
        b(('7b4530','92522e','624733','574938')[k%4],u,u+.446,-3.318,-2.986,4.426,4.716+.066*sin(k))
        b(brass,u+.144,u+.229,-2.991,-2.961,4.571,4.614)
    # Old mahogany oars leaning on the storeroom rail.
    for i in range(5):
        u=2.171+.203*i
        f.pipe(oak,u,-1.391,3.636,u+.118,-1.616,5.556,.027)
        b(wood,u-.061,u+.064,-1.421,-1.361,3.67,4.106)
        b(iron,u-.061,u+.064,-1.423,-1.36,3.791,3.834)
    for i in range(2):
        hanging(f,2.481+i*1.408,-.442,6.028,.668)
    inject(data,'Tools',(*f.xy(2.52,-.327),4.065),1.313,pi-.221)
    # A coiled rope and an enamel kettle on the sill.
    for j in range(4):
        for k in range(14):
            def pt(i):
                a=2*pi*i/14
                return (*f.xy(3.245+.214*cos(a),-.264+.21*sin(a)),4.083+.032*j)
            tube('a87f49',pt(k),pt(k+1),.017,5,None,False)
    inject(data,'Kettle',(*f.xy(4.081,-.262),4.065),1.123,1.18)
    plant(data,'Bush',(*f.xy(1.946,-.189),4.065),.651,-.148,'West')
    # Upper rooms are enclosed with green slats, one returned on hinges.
    b(ocher,0,6.769,.011,.079,6.149,9.711)
    b(ash,-.116,6.832,.034,.347,5.926,6.204)
    b(salt,-.063,6.781,.029,.25,9.57,9.881)
    for j,x in enumerate((1.249,3.418,5.541)):
        f.window(x,1.138,6.862,1.89,2,green,edgecap)
        for off in (-.972,.638):
            blades(f,x+off,.164,6.819,.36,1.966,green)
    balcony(f,.232,4.132,6.362,iron)
    drape(f,2.729,.744,7.248,.532,1.063,finish('b7b5a6',-14,1,.38))
    f.stack(6.581,3.154,6.573)
    eaves(f,-.097,6.931,9.977,.769)
    b(edgecap,-.076,6.906,.025,.238,10.095,10.282)
    f.awning(1.361,3.581,6.107,.949,finish('85513b',4,.23,1.46))
    vines(f,.409,.589,6.761,1.126,8,614)

def pump(data):
    # Deep-set arched steel openings, a squat gable and the tall vent
    # mark the end of the old supply line. No extra storeys on the lane.
    zone('Pumphouse')
    f=Front(-39.72,1.805,pi/2)
    b=f.B
    b(oldred,.015,9.217,.005,.041,2.88,9.396)
    b(bluestone,.014,9.206,.029,.159,1.26,2.97)
    b(edgecap,-.08,9.347,.018,.285,2.943,3.114)
    b(ash,-.106,9.349,.072,.301,8.913,9.535)
    for j,x in enumerate((1.698,4.581,7.464)):
        glazed(data,f,x,3.397,1.135)
        blades(f,x-.77,.23,6.422,.771,1.827,tin)
        blades(f,x+.019,.23,6.422,.755,1.827,tin)
        b(soot,x-.771,x+.771,.123,.217,6.398,8.266)
        b(salt,x-.862,x+.873,.084,.32,6.266,6.433)
    for i in range(4):
        x=.256+i*2.892
        b(oldred,x-.157,x+.157,.032,.225,2.96,9.174)
        for z in (3.029,6.095,8.742):b(ash,x-.206,x+.208,.044,.333,z,z+.191)
    b(iron,-.072,9.358,.015,.44,6.141,6.214)
    gable(f,-.074,9.341,9.411,2.116,3.124,oldred)
    # Ceramic louvre in the centre of the gable.
    f.B(soot,3.541,5.595,.039,.138,9.593,10.534)
    for j in range(6):
        z=9.67+.145*j
        f.B(ash,3.522,5.613,.102,.211,z,z+.066)
    f.stack(8.741,2.936,6.233)
    lamp(f,6.022,.243,4.267)
    lamp(f,3.129,.242,4.267)
    # A cast riveted manifold and a handwheel seen through the railing.
    for z,r in ((3.096,.081),(3.319,.045)):
        f.pipe(tin,.104,.401,z,8.778,.401,z,r)
        for x in (.677,3.272,4.616,8.631):
            f.pipe(iron,x,.401,z,x+.099,.401,z,r+.036)
    f.pipe(tin,7.711,.401,3.105,7.711,.401,4.002,.094)
    f.pipe(iron,7.711,.249,3.673,7.711,.631,3.673,.063)
    for j in range(17):
        def pt(k):
            a=k*pi*2/17
            return (*f.xy(7.711+.209*cos(a),.623),3.673+.209*sin(a))
        tube(lacquer,pt(j),pt(j+1),.023,7,None,False)
        if j%4==0:tube(lacquer,pt(j),(*f.xy(7.711,.623),3.673),.014,5,None,False)
    # An octagonal vent is easy to identify above the blind corner.
    p=(-41.677,8.161)
    tube(oldred,(*p,9.371),(*p,13.364),.677,10,.48)
    for i,h in enumerate((10.339,11.219,12.334,13.292,13.466)):
        tube(bluestone,(*p,h),(*p,h+.139),.743-i*.038,10)
    # A corner stair window with thin glass bricks and a box gutter.
    f=Front(-35.257,1.24,pi)
    f.B(edgecap,-.195,7.316,.012,.374,11.662,12.144)
    f.B(salt,-.234,7.372,.084,.509,12.073,12.233)
    f.B(pebble,-.096,7.274,.063,.296,4.761,5.147)
    f.B(soot,2.439,4.943,.037,.144,5.066,11.742)
    f.B(milkglass,2.523,4.858,.145,.237,5.119,11.673)
    for u in (2.416,4.816):
        f.B(edgecap,u,u+.168,.031,.31,5.124,11.72)
    for x in (1.169,6.067):
        f.window(x,1.751,5.683,2.003,3,iron,ash)
        f.window(x,1.512,8.813,2.112,2,tin,salt)
    f.stack(.229,4.049,7.731)
    f.B(ash,-.09,7.278,.077,.414,7.973,8.226)
    balcony(f,.154,2.256,8.431)
    blind(f,.252,1.916,10.946,1.282,.834)
    for x in (.433,1.134,1.556):
        f.plant(x,.488,8.432,.167)
    f.B(pebble,-.129,4.49,.516,.604,3.981,4.711)
    for i in range(14):
        x=.074+i*.279
        f.B(soot,x,x+.183,.596,.614,4.31,4.567)
    vines(f,.177,.663,4.844,1.267,16,158)


def stairhouse(data):
    zone("LowerHome")
    f=Front(-26.217,16.764,pi)
    # Recess beside the back door. Through one leaf, players see the
    # household desk and a pool of light, even when the door is locked.
    cut_room(f,2.176,2.65,1.955,1.666,3.659,salt)
    f.B(darkwood,2.291,4.721,-1.014,-.484,1.723,1.961)
    f.B(ash,2.188,4.839,-.176,.228,1.728,1.883)
    f.B(iron,2.312,4.701,-.061,.064,3.195,3.232)
    f.B(glass,2.337,4.684,-.065,-.038,3.232,3.469)
    for u in (2.34,2.903,3.477,4.077,4.677):
        f.B(iron,u-.022,u+.022,-.086,.061,1.878,3.483)
    f.B(glass,2.328,3.482,-.071,-.061,1.874,3.191)
    casement(f,4.601,-.494,1.9,1.267,.024,-.759)
    curtain(f,2.336,1.938,-.163,.633,1.556,finish('deb78b',-14,1,.41))
    curtain(f,4.274,1.957,-.221,.301,1.515,finish('deb78b',-14,1,.41))
    inject(data,'Alarm',(*f.xy(3.758,-.704),1.963),1.073,pi-.132)
    for j in range(6):
        u=3.201+j*.057
        f.B(('637869','8e664b','836344','9c773a')[j%4],u,u+.053,-.845,-.572,1.957,2.201+.053*cos(j))
    hanging(f,3.424,-.653,3.581,.621)
    plant(data,'Bush',(*f.xy(2.516,.013),1.884),.641,2.3,'West')
    # Shoulder-width stack against the blank return and screens to
    # the upstairs wash area. Bring the side of the stairs to ground.
    f=Front(-25.948,10.827)
    f.B(ash,3.807,4.783,.025,.186,6.165,10.511)
    f.B(milkglass,3.931,4.598,.179,.236,6.493,9.917)
    for z in (6.377,7.65,8.692,9.913):
        f.B(edgecap,3.859,4.728,.019,.284,z,z+.089)
    side=Front(-26.355,6.591,pi/2)
    for j in range(4):
        u=.284+j*.229
        side.pipe(tin,u,.461,4.413,u,.461,4.804,.021)
        side.pipe(oak,u,.435,4.408,u,.617,4.408,.054)
    side.B(iron,2.992,4.082,.114,.382,4.316,4.404)
    for u in (3.118,3.306,3.684,3.885):
        side.plant(u,.242,4.405,.079)
    # Private lattice above the court, compact service shelf by the tank.
    f=Front(-25.945,14.518,-pi/2)
    f.B(tin,1.144,3.359,.187,.734,8.138,8.24)
    f.stack(3.351,4.736,5.478)
    for j in range(5):
        x=1.298+j*.423
        f.plant(x,.45,8.241,.136)
    vines(f,1.198,.761,8.442,.812,13,253)


def dress(data):
    boatshed(data)
    pump(data)
    stairhouse(data)
