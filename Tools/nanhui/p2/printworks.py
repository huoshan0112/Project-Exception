"""Fabrication of the landing: print shop, older lodging and river-facing workshop."""
from street import *
from living import vines,blind,drape
from bank_house import creeper,glazed,hanging

iron=finish('243935',4,.23,1.677)
oxidised=finish('45665b',4,.43,1.804)
oak=finish('71513c',3,.513,1.55)
oldred=finish('d1a293',1,.963,2.174)
salt=finish('cdbda7',0,.717,2.29)
ash=finish('98846f',5,.664,1.74)
pebble=finish('bcb2a4',17,.982,1.992)
edgecap=finish('aea79c',17,.772,1.591)
soot=finish('564c42',5,.478,1.61)
terracotta=finish('a14d32',0,.67,1.229)
milkglass=finish('aac4b9',-15)
gold=finish('96613b',-2)
drop=finish('ffce86',-5,2.92)


def plant(data,key,p,scale,rot,part='Court'):
    # Both clay and the backs of the leaves use the original UV islands.
    import geometry
    current=geometry.sector
    zone('Botanic-'+part)
    inject(data,key,p,scale,rot)
    zone(current)


def lamp(f,u,d,z):
    # Glazed cast brass carriage lamp with a sloped cap and service bracket.
    def v(y,h):return (*f.xy(u,y),h)
    f.B(iron,u-.098,u+.098,d,d+.065,z-.197,z+.162)
    f.pipe(gold,u,d+.024,z+.08,u,d+.207,z+.08,.024)
    p=d+.192
    tube(iron,v(p,z-.263),v(p,z-.207),.048,8,.153)
    tube(gold,v(p,z-.219),v(p,z-.183),.139,8)
    tube(drop,v(p,z-.184),v(p,z+.184),.098,8,.142)
    for j in range(4):
        a=pi*(.25+j*.5)
        f.pipe(iron,u+.108*cos(a),p+.108*sin(a),z-.196,
               u+.154*cos(a),p+.154*sin(a),z+.194,.012)
    tube(iron,v(p,z+.182),v(p,z+.202),.185,8)
    tube(iron,v(p,z+.201),v(p,z+.314),.185,8,.046)
    tube(gold,v(p,z+.306),v(p,z+.371),.034,8,.02)


def casement(f,x,w,z,h,d,angle,frame=iron):
    # Free leaf pivots around its left or right jamb, always clear of foot traffic.
    a=f.xy(x,d)
    b=f.xy(x+w*cos(angle),d+w*sin(angle))
    beam(glass,a,b,.012,z+.047,z+h-.047)
    for t in (0,1):
        u=x+t*w*cos(angle)
        v=d+t*w*sin(angle)
        f.B(frame,u-.021,u+.021,v-.021,v+.021,z,z+h)
    for t in (z,z+h-.053):
        beam(frame,a,b,.046,t,t+.053)
    for t in (z+.117,z+h-.19):
        f.pipe(brass,x,d,t,x,d,t+.088,.017)


def curtain(f,x,z,d,w,h,shade,phase=0):
    # Stitched, gathered curtain with a sagging hem. Does not occupy a
    # second transparent layer. Light entering the room grazes the folds.
    n=round(w/.044)+1
    for j in range(n+1):
        t=j/n
        u=x+t*w
        v=d+.053*cos(8*pi*t+phase)
        foot=z+.041*sin(t*7+.9)+.023*sin(t*26)
        line=[(*f.xy(u,v),z+h),(*f.xy(u+.058*t,v-.034),z+.4*h),
              (*f.xy(u+.089*t,v+.029*sin(6*t)),foot)]
        if j:
            for k in (0,1):
                face(shade,[last[k],last[k+1],line[k+1],line[k]])
        last=line


def upper_shop():
    # Workshop transoms on the right. A recessed stair in channel glass
    # separates this brick addition from the residential half.
    zone('Printworks')
    f=Front(0,8.5)
    b=f.B
    b(oldred,-6.328,3.303,.021,.346,9.463,12.598)
    b(ash,-6.361,3.39,.061,.463,9.423,9.628)
    b(ash,-6.369,3.393,.089,.453,12.447,12.681)
    b(salt,-6.421,3.426,.147,.517,12.623,12.727)
    for x,X,n in ((-6.117,-2.719,5),(-1.299,3.104,7)):
        b(soot,x-.061,X+.066,.32,.361,10.018,11.928)
        b('3b3930',x,X,.348,.367,10.119,11.877)
        for j in range(n):
            u=x+(X-x)*j/n
            v=x+(X-x)*(j+1)/n
            b(('545047','354346','324044','564f42')[j%4],u+.025,v-.029,.364,.378,10.153,11.788)
            if j%3==0:
                curtain(f,u+.087,10.138,.458,v-u-.178,1.55,'826b54')
            b(iron,u-.018,u+.026,.359,.526,10.083,11.872)
            if j in (1,5):
                casement(f,u+.061,v-u-.091,10.207,1.209,.517,.48,oxidised)
            else:b(glass,u+.013,v-.021,.489,.496,10.121,11.426)
        for z in (10.079,11.384,11.823):
            b(iron,x-.021,X+.021,.359,.523,z,z+.066)
        b(glass,x,X,.461,.476,11.428,11.836)
        b(ash,x-.109,X+.109,.281,.685,9.962,10.094)
        b(iron,X-.039,X+.013,.379,.512,10.098,11.879)
    b(milkglass,-2.636,-1.451,.327,.42,9.629,12.505)
    for x in (-2.691,-1.468):
        b(edgecap,x,x+.074,.281,.536,9.413,12.637)
    for j in range(5):
        b(iron,-6.296,3.25,.102,.139,12.724+j*.133,12.75+j*.133)
    for x in np.arange(-6.17,3.31,.899):
        b(iron,x,x+.042,.072,.164,12.71,13.286)
    b(iron,-6.286,3.337,.084,.179,13.279,13.345)
    for x in (-5.692,-5.271,-1.12,1.952,2.515):
        f.plant(x,-.231,12.884,.23)
    vines(f,1.94,.512,12.83,.936,7,134)

def lodging(data):
    zone('Loggia')
    f=Front(0,8.5)
    b=f.B
    # Stitched stone surround to the original passage. Rebates turn
    # under the lintel and continue down the inside face of each return.
    for u in (-1.822,1.032):
        b(pebble,u-.034,u+.041,-.553,.421,1.382,4.089)
        b(soot,u-.018,u+.023,-.624,-.544,1.319,4.087)
    for x,X in ((-2.813,-1.788),(1.014,1.107)):
        b(pebble,x,X,.306,.421,1.871,4.121)
        for i in range(4):
            z=1.883+i*.533
            b(ash,x,X,.414,.427,z,z+.011)
    b(pebble,-1.862,1.121,.014,.138,4.597,4.928)
    b(iron,-1.863,1.137,.126,.177,4.827,4.86)
    b(pebble,-2.834,1.174,.404,.469,4.075,4.545)
    for x in (-2.77,-1.871,-.419,1.001):
        b(soot,x,x+.014,.461,.478,4.079,4.541)
    for x in (-2.216,.638):
        b(iron,x,x+.136,.459,.519,4.155,4.264)
        b(drop,x+.022,x+.111,.495,.527,4.17,4.239)
    lamp(f,-2.277,.433,3.631)
    # A deep corner light: the ironwork is jointed and the inner blind
    # does not touch either of the working pivots.
    b(iron,.039,3.511,1.333,1.425,6.369,6.464)
    b(gold,.048,3.49,1.414,1.437,6.396,6.432)
    b(ash,.027,3.464,1.267,1.348,4.367,4.539)
    for x in (.077,.964,1.95,2.617,3.416):
        b(iron,x,x+.018,1.335,1.363,4.376,4.533)
    for u in (2.006,3.341):
        b(iron,u-.035,u+.035,1.21,1.265,4.574,6.38)
        b(oxidised,u-.022,u+.024,1.26,1.282,4.572,6.311)
    b(iron,1.998,3.415,1.226,1.27,4.723,4.789)
    for u in (.204,1.072,1.931):
        b(iron,u-.022,u+.022,1.231,1.284,5.147,5.658)
    f.pipe(iron,.189,1.256,5.638,1.973,1.256,5.638,.021)
    casement(f,.224,.827,5.67,.401,1.203,.273)
    b(oak,2.029,2.713,.706,1.029,4.863,4.922)
    for x in (2.093,2.568):
        b(oak,x,x+.042,.717,.947,4.554,4.873)
    plant(data,'Bush',(2.38,7.621,4.924),.716,.618)
    curtain(f,2.849,4.656,.758,.328,1.648,'a27951',.61)
    curtain(f,-2.023,4.945,-.19,.316,1.287,'c5aa86')
    for u in (-2.107,-.114):
        b(edgecap,u-.063,u+.048,.056,.168,4.882,6.362)
    # Convert the large sheet of blue glass above the passage to a
    # row of sliding sashes, keeping the public gallery behind them clear.
    f=Front(0,7.809)
    b=f.B
    b(oldred,-1.914,1.395,.059,.256,6.716,7.06)
    b(ash,-1.921,1.401,.064,.337,6.997,7.109)
    for x in (-1.831,-1.067,-.286,.503,1.312):
        b(iron,x-.031,x+.031,.029,.133,7.084,9.387)
        b(oxidised,x-.018,x+.018,.121,.154,7.092,9.385)
    for h in (7.166,8.707,9.178):
        b(iron,-1.881,1.332,.047,.152,h,h+.054)
    for x in (-1.853,1.329):
        b(oldred,x-.093,x+.09,.001,.242,6.73,9.46)
        b(edgecap,x-.128,x+.116,.017,.274,9.251,9.441)
    casement(f,-1.765,.675,7.213,1.494,.141,.593)
    for u in (-1.313,-.287,.721):
        f.pipe(steel,u,.115,8.921,u,.772,9.254,.019)
    f.awning(-1.944,3.395,9.315,.814,'856344')
    # Flowering vines framing the corner, an orange tree at the foot of the wall.
    f=Front(0,8.5)
    f.B(terracotta,1.543,2.231,1.391,1.536,6.619,6.891)
    f.B(iron,1.503,2.259,1.369,1.586,6.635,6.702)
    for x in (1.543,2.176):
        f.pipe(iron,x,1.268,6.382,x,1.51,6.646,.024)
        f.B(iron,x-.025,x+.037,.239,1.491,6.573,6.633)
    creeper(f,1.602,1.548,6.923,5,667)
    plant(data,'Cane',(3.664,7.972,M+.006),.955,1.34)
    clip(3.485,3.864,7.816,8.113,M,M+.412)
    # An armoured cabinet faces the stairs. Its conduit rises to the
    # residential meter. Centre it using the actual exported depth.
    inject(data,'Fuse',(-2.324,7.842,2.223),1.174)
    for x in (-2.531,-2.471):
        f.pipe(iron,x,.476,2.711,x,.477,4.075,.017)
        for z in (2.942,3.893):
            f.B(gold,x-.031,x+.029,.422,.514,z,z+.034)
    # Narrow side facade catches river light next to the existing stair.
    side=Front(3.31,8.5,pi/2)
    side.B(iron,-.069,2.43,.124,.331,4.309,4.427)
    side.B(ash,-.106,2.455,.032,.389,4.432,4.571)
    side.B(oak,-.118,2.429,.061,.292,6.296,6.45)
    side.B(iron,-.118,2.45,.062,.409,6.449,6.518)
    for x in (-.018,.774,1.563,2.339):
        side.B(iron,x-.033,x+.032,.021,.272,4.568,6.337)
    for z in (4.648,5.937,6.205):
        side.B(iron,-.072,2.393,.017,.26,z,z+.049)
    side.B(glass,-.041,2.293,.228,.241,4.595,6.245)
    side.B(iron,-.081,2.453,.312,.387,6.51,6.583)
    f.B(steel,1.55,3.306,.19,.781,4.132,4.213)
    f.B(oak,1.501,3.373,.743,.83,4.127,4.235)
    for x in (1.632,2.56,3.267):
        f.pipe(iron,x,.149,3.826,x,.71,4.128,.022)
    for s in (0,1):
        x=1.594 if not s else 3.149
        f.B(iron,x-.019,x+.016,.111,.324,1.689,3.78)
        for z in (2.04,3.124,3.52):
            f.pipe(brass,x,.309,z,x,.309,z+.107,.019)
    # Rolled sheets and an upper shelf in the open transom.
    f.B(oak,1.573,3.156,-.533,-.046,3.76,3.822)
    for j in range(5):
        x=1.677+j*.178
        f.pipe(('d2b27f','bfa687','6d5541')[j%3],x,-.192,3.88,x,-.472,3.94,.058)
        f.pipe(soot,x,-.193,3.88,x,-.171,3.878,.029)

def tree_square(data):
    zone("Landing")
    # Traditional curb of split stone and a distinct start of the old incline.
    for j in range(7):
        a=-5.849+j*.401
        edge(pebble,a,a+.397,1.063,1.269,H-.033,H+.224+.003*cos(j),.013)
    for x in (-5.722,-3.256):
        edge(ash,x-.081,x+.084,1.029,1.22,H+.201,H+.238)
    vines(Front(-2.785,.21,pi/2),1.696,.034,H+.176,.482,9,520)
    # A soft spill from the shop crosses the sill, a damp dark strip
    # follows the fall of the street. Nothing intrudes on the walking line.
    f=Front(-9.601,0,pi/2)
    for x in (.088,4.701,7.747):
        f.B(finish('234848',-8),x-.081,x+.112,.007,.274,H+x*.084-.04,6.477)
        for z in (4.574,6.21):
            f.B(edgecap,x-.113,x+.136,.048,.301,z,z+.071)
    f.B(iron,-.124,4.91,.046,.429,6.366,6.492)
    f.B(gold,-.103,4.853,.418,.464,6.383,6.415)
    for j in range(6):
        x=.163+j*.873
        f.pipe(oxidised,x,.203,6.936,x,.877,6.479,.024)
    for x in (.147,4.826):
        lamp(f,x,.293,5.346)
    plant(data,'Cane',(-9.021,5.423,H+.454),.963,-.335)
    f.B(iron,5.186,7.526,.21,.302,6.738,8.926)
    for x in np.arange(5.266,7.43,.19):
        f.B(oxidised,x,x+.061,.312,.356,6.838,8.927)
    f.B(oxidised,5.125,7.546,.292,.404,8.883,9.009)
    f.B(oxidised,5.125,7.546,.292,.404,7.014,7.066)
    for x in (5.311,7.318):f.pipe(iron,x,.309,7.115,x,.921,7.53,.034)
    f.B(ash,5.121,7.561,.326,.978,7.538,7.638)
    for x,r in ((5.388,.177),(5.86,.242),(6.593,.202)):f.plant(x,.676,7.639,r)
    vines(f,6.659,.981,7.756,.916,8,922)
    # A pair of small pressure gauges and brackets feed the top floors.
    for j in range(2):
        x=4.907+j*.127
        f.pipe(zinc,x,.14,3.83,x,.14,9.887,.033)
        f.pipe(gold,x,.143,4.717,x,.143,4.851,.049)
        f.pipe(iron,x,.143,4.789,x,.257,4.789,.026)
        f.pipe(cream,x,.234,4.789,x,.254,4.789,.038)
    # Projecting fins are individual steel beams bolted to the concrete arch.
    f=Front(5.141,8.5,-pi/2)
    for i in range(3):
        x=.49+i*.985
        f.B(oxidised,x-.024,x+.019,.07,.116,U+.041,U+2.648)
    # The awning edge above the river-side path should catch daylight
    # even when the player looks straight down at the concrete beneath it.
    f=Front(5.045,5.183,-pi/2)
    for j in range(9):
        x=j*.956
        f.B(ash,x,x+.948,.001,.024,6.361,6.668)
        f.B(salt,x+.008,x+.939,.023,.043,6.405,6.689)
    f.B(finish("b2522f",4,.282,1.093),.03,8.596,.04,.082,6.367,6.415)
    for j in range(5):
        x=5.461+j*.459
        box(ash,x,x+.036,-3.418,4.18,6.291,6.368)
    # A slender standing seam awning on the left side of the tunnel.
    f=Front(-1.848,8.533,pi/2)
    f.B(iron,.33,4.052,.004,.091,3.846,3.977)
    for i in range(2):
        x=.716+2.067*i
        f.B(oak,x,x+.591,.009,.059,2.45,3.272)
        f.B('d9c9ad',x+.041,x+.556,.041,.078,2.488,3.227)
        for j in range(6):
            f.B('79603d',x+.106,x+.407+.053*cos(j),.073,.082,2.59+j*.083,2.599+j*.083)
        lamp(f,x+.928,.024,2.888)
    f=Front(-1.87,14.423,pi)
    for j in (0,1):
        f.pipe(iron,.123+j*.623,.004,2.172,.123+j*.623,.904,2.61,.025)
    f.B(oxidised,.014,1.078,.012,.979,2.61,2.683)
    vines(f,.107,.889,2.811,.794,7,24)

def party_wall():
    # Tailor's back stair: two runs of louvred lights flank a pale
    # glass-brick spine. The parapet rises above a separate laundry roof.
    zone('Uphill')
    f=Front(-18,8.17,-pi/2)
    b=f.B
    ochre=finish("c09469",0,.72,2.62)
    b(ochre,.006,8.061,.007,.092,6.521,12.973)
    b(milkglass,.475,1.894,.096,.184,6.651,12.636)
    for u in (.28,1.87,7.781):
        b(ash,u,u+.175,.04,.273,6.441,13.312)
    for z in (6.52,9.591,12.762):
        b(ash,-.031,8.13,.035,.364,z,z+.173)
        b(soot,-.023,8.112,.292,.381,z+.138,z+.18)
    for z in (7.101,10.19):
        for x,w in ((2.382,2.572),(5.382,1.81)):
            b(oak,x,x+w,.084,.156,z,z+1.92)
            b('263537',x+.061,x+w-.06,.145,.165,z+.113,z+1.803)
            b(glass,x+.05,x+w-.05,.239,.248,z+.105,z+1.808)
            for t in (0,.5,1):
                u=x+t*w
                b(iron,u-.034,u+.034,.162,.281,z,z+1.85)
            for j in range(7):
                h=z+.149+j*.214
                b(oxidised,x+.019,x+w*.5,.222,.337,h,h+.107)
            for h in (z+.06,z+1.77,z+1.512):
                b(iron,x,x+w,.161,.309,h,h+.064)
            b(ash,x-.115,x+w+.108,.047,.418,z-.091,z+.031)
    for u in (.184,7.569):
        f.pipe(iron,u,.192,6.612,u,.192,13.116,.047)
        for z in (6.851,9.369,11.391,12.664):
            b(iron,u-.071,u+.069,.048,.203,z,z+.067)
    b(salt,-.071,8.184,.008,.397,12.942,13.155)
    b(iron,.088,8.012,.014,.342,13.127,13.209)
    # Triangulated balcony brackets carry the wash line and trough.
    for u in (2.424,4.921):
        f.pipe(iron,u,.174,9.171,u,.971,9.851,.052)
        b(iron,u-.038,u+.038,.088,.972,9.826,9.934)
        b(iron,u-.035,u+.035,.895,.966,9.927,11.026)
    b(edgecap,2.257,5.116,.101,1.084,9.911,10.074)
    for z in (10.283,10.531,10.772,10.978):
        f.pipe(iron,2.366,.941,z,5.013,.941,z,.032)
    b(terracotta,2.79,3.735,.552,.888,10.061,10.326)
    vines(f,2.854,.913,10.439,.782,6,349)
    for x in (4.281,4.659):f.plant(x,.671,10.075,.166)
    b(oxidised,2.212,5.151,.011,1.258,12.161,12.262)
    for x in (2.391,4.906):
        f.pipe(iron,x,.079,12.658,x,1.117,12.242,.037)
    # Distant roof profile: water tank with straps standing on masonry.
    for y in (2.86,3.727):box(ash,-16.733,-15.191,y,y+.212,13.026,13.47)
    tube(oxidised,(-15.931,3.39,13.451),(-15.931,3.39,14.732),.774,20)
    for z in (13.48,13.81,14.33,14.711):
        tube(zinc,(-15.931,3.39,z),(-15.931,3.39,z+.036),.802,20)
    tube(iron,(-15.931,3.39,14.724),(-15.931,3.39,14.909),.783,20,.318)


def dress(data):
    upper_shop()
    lodging(data)
    tree_square(data)
    zone("DryGallery")
    # Old suspended fan over the service gallery, beside the model hulls.
    inject(data,"Fan",(6.442,1.432,6.361-.828*data["Fan"][:,2].max()),.828,.46)
    party_wall()
    landing_details()


def landing_details():
    zone("Landing")
    # Recessed service covers set just back from the stair. The two sizes
    # correspond to the meter conduit and the channel by the retaining wall.
    for x,y,w,h,z in ((-2.254,-1.321,.411,.611,H),(-5.491,-.861,.447,.601,H),
                      (4.642,7.461,.318,.381,M),(-1.728,7.351,.403,.536,M)):
        edge(iron,x-w/2,x+w/2,y-h/2,y+h/2,z-.009,z+.008,.005)
        edge(ash,x-w/2+.023,x+w/2-.023,y-h/2+.023,y+h/2-.023,z+.006,z+.012,.003)
        for side in (-1,1):
            for t in (-1,1):
                a=x+side*(w/2-.055)
                b=y+t*(h/2-.063)
                tube(soot,(a,b,z+.009),(a,b,z+.015),.013,8)
        for j in range(7):
            a=x+(j-3)*w*.087
            box(iron,a,a+.014,y-h*.241,y+h*.241,z+.011,z+.017)
    # Quiet details on the original brick lodging, with a vented copper
    # downpipe that follows the two setbacks either side of the fan unit.
    f=Front(0,8.5)
    for u in (-3.73,-3.608):
        path=[(.227,4.629),(.233,6.289),(.654,6.481),(.656,6.805),
              (.461,6.984),(.462,9.342),(.682,9.534),(.681,9.736)]
        for (v,z),(w,h) in zip(path,path[1:]):
            f.pipe(oxidised,u,v,z,u,w,h,.045)
        for v,z in ((.234,4.979),(.233,5.926),(.461,7.813),(.461,8.966)):
            f.B(iron,u-.061,u+.063,v-.071,v+.068,z,z+.042)
    # Drain from the window-box, street name under the light and ceramics
    # at the entrance. The main opening and canopy remain unobstructed.
    f.pipe(oxidised,1.937,1.311,4.41,1.937,1.311,4.529,.027)
    f.pipe(oxidised,1.937,.428,4.32,1.937,1.311,4.41,.027)
    f.B(iron,-1.181,-.088,.463,.533,4.142,4.466)
    f.B(oxidised,-1.156,-.116,.527,.545,4.159,4.447)
    sign(f,"江湾里",-1.042,.559,4.402,.247,False)
    # A small stack of trimmed books sits on the outer shelf, away from
    # the route through the shop. Glued boards overlap the text block.
    for j in range(4):
        z=3.822+j*.047
        x=2.617+.033*sin(j*5.63)
        f.B(('832e28','3b5146','ab883c','862d22')[j],x,x+.297,-.354,-.085,z,z+.046)
        f.B('dcc092',x+.009,x+.288,-.091,-.082,z+.007,z+.039)
