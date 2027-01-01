"""The station approach. Food and watch repair share shade but not a counter."""
from street import *
def tiled(x,X,y,Y,z,Z):
    # Grout is filtered in the glazed surface. No overlapping coplanar strips.
    pad(finish("18594c",-8),x,X,y,Y,z,Z,.017)
    for a in (z+.019,Z-.237):
        pad(jade,x-.019,X+.019,y-.013,Y+.013,a,a+.047,.014)
def stool(x,y,h,colour=teak):
    tube(colour,(x,y,h+.426),(x,y,h+.49),.189,16)
    for i in range(4):
        a=2*i*pi/4+.63
        tube(ink,(x+.157*cos(a),y+.157*sin(a),h),(x+.102*cos(a),y+.102*sin(a),h+.429),.017,6)
def tea(data,x,y,z,spin=0):
    inject(data,"Dish",(x,y,z),1.04,spin)
    inject(data,"Cup",(x,y,z+.008),1.04,spin)

def vault(y):
    for i in range(14):
        def rim(k):
            a=k*pi/14
            return (-5.971-1.26*cos(a),H+2.906+.474*sin(a))
        x,z=rim(i);X,Z=rim(i+1)
        # The actual arched intrados, with separate end faces.
        face(limestone,[(x,y,z),(x,y+.309,z),(X,y+.309,Z),(X,y,Z)])
        for v in (y,y+.309):
            p=[(x,v,z),(X,v,Z),(X,v,H+3.574),(x,v,H+3.574)]
            face(plaster,p if v==y else p[::-1])
        tube(limestone,(x,y,z),(X,y,Z),.034,7)
    for x in (-7.18,-4.966):
        box(limestone,x-.075,x+.088,y-.042,y+.351,H+2.798,H+2.941)
    for x in (-7.158,-7.076,-5.034):
        tube(ink,(x,y,H+2.736),(x,min(y+3.456,-2.104),H+2.736),.018)
        tube(zinc,(x,y,H+2.736),(x,y+.079,H+2.736),.026)
def lamp(x,y,h):
    tube(ink,(x,y,h+.21),(x,y,H+3.59),.016)
    tube(brass,(x,y,h+.123),(x,y,h+.233),.052)
    for j in range(7):
        a=pi*j/7
        tube(shine,(x,y,h-.156*cos(a)),(x,y,h-.156*cos(a+pi/7)),.162*max(.004,sin(a)),12,.162*max(.004,sin(a+pi/7)),False)
def restaurant_structure():
    zone("Breakfast")
    box(cream,-16,-11.51,-20.2,-2.1,H,H+3.58,True)
    for y in (-20.2,-15.981,-6.93,-2.25):
        box(plaster,-11.53,-7.29,y,y+.145,H,H+3.58,True)
    for x in (-10.87,-9.99):
        for y in (-13.33,-11.87,-10.41,-8.95,-7.49):
            clip(x,x+.657,y-.71,y+.316,H,H+.811)
    box(finish("24564e",-9),-8.14,-7.068,-14.67,-8.29,H,H+.91,True)

def kitchen(data):
    restaurant_structure()
    for j,y in enumerate((-13.33,-11.87,-10.41,-8.95,-7.49)):
        lamp(-10.104,y,H+2.63)
        for i,x in enumerate((-10.87,-9.99)):
            edge(teak,x,x+.657,y-.316,y+.316,H+.746,H+.809)
            edge(finish("d8c49e",2,.18,1.8),x+.024,x+.633,y-.292,y+.292,H+.805,H+.816,.005)
            tube(steel,(x+.32,y,H),(x+.32,y,H+.75),.044)
            tube(ink,(x+.32,y,H+.008),(x+.32,y,H+.044),.216,14,.092)
            stool(x+.32+.055*sin(j*3+i),y-.548,H)
            if (j+i)%3==0:
                tea(data,x+.242,y-.097,H+.82,j+.272)
                inject(data,"Plate",(x+.461,y+.052,H+.818),1.13,j*.105)
                inject(data,"RollB",(x+.471,y+.039,H+.826),1.42,j)
            elif j==0 and i==1:
                inject(data,"Pot",(x+.259,y+.031,H+.818),1.24,1.12)
                tea(data,x+.477,y-.118,H+.819,-.21)
            if (j*2+i)%5==2:
                for k in range(4):
                    box("e3dabe",x+.079+k*.006,x+.324,y-.113,y+.156,H+.817+k*.004,H+.821+k*.004)
                for k in range(8):
                    box("726552",x+.114,x+.28,y-.093+.025*k,y-.088+.025*k,H+.836,H+.839)
            if i==0:
                box(steel,x+.024,x+.165,y+.078,y+.219,H+.817,H+.934)
                box(cream,x+.061,x+.153,y+.115,y+.157,H+.925,H+.969)
        if j in (1,3):
            box(wood,-10.757,-9.41,y-.745,y-.693,H+.52,H+.91)
            edge("297064",-10.812,-9.39,y-.791,y-.721,H+.55,H+.899)
    # A fan, timber wainscot and a framed view of the river face the window tables.
    end=Front(-11.42,-6.93)
    end.B(jade,.006,4.043,.007,.063,H+.01,H+1.22)
    end.B(wood,.006,4.043,.007,.103,H+1.18,H+1.256)
    end.B(teak,.286,1.947,.115,.173,H+1.506,H+2.343)
    end.B(cream,.324,1.909,.174,.19,H+1.541,H+2.303)
    end.B("94bba9",.39,1.85,.192,.206,H+1.605,H+2.241)
    end.B("437779",.39,1.85,.207,.215,H+1.605,H+1.81)
    for j in range(18):
        x=.43+j*.076
        end.B("5b7971",x,x+.061,.211,.218,H+1.81,H+1.924+.046*cos(j*1.67))
    for j in range(6):
        x=.65+j*.116
        end.pipe("e4e1b5",x,.224,H+1.716+j*.009,x+.411,.224,H+1.716+j*.009,.008)
    end.B(teak,2.38,3.66,.116,.183,H+1.464,H+2.357)
    end.B(steel,2.426,3.614,.19,.202,H+1.514,H+2.318)
    for j in range(7):
        for a,b in ((2.57,3.124+.101*cos(j)),(3.347,3.534)):
            end.B("cec9b1",a,b,.203,.213,H+1.59+.102*j,H+1.605+.102*j)
    axis=(-9.203,-9.994,H+3.187)
    tube(steel,axis,add(axis,(0,0,.393)),.041)
    tube(steel,add(axis,(0,0,-.151)),axis,.15,18)
    tube(brass,add(axis,(0,0,-.136)),add(axis,(0,0,-.109)),.158,18)
    for i in range(3):
        a=2*pi*i/3
        start=axis[:2];tip=(-9.203+.76*cos(a),-9.994+.76*sin(a))
        beam(wood,start,tip,.139,H+3.074,H+3.105)
    # Screen masks the back-of-house without sealing off light from the alley.
    clip(-11.35,-11.16,-13.34,-7.695,H,H+3.38)
    for j in range(27):
        y=-13.23+.209*j
        box(teak,-11.33,-11.174,y,y+.071,H,H+3.38)
        if j<26:
            for i in (1,2,3,4):
                tube(wood,(-11.187,y+.04,H+.588*i),(-11.187,y+.242,H+.588*i+.299),.023,5)
                tube(wood,(-11.187,y+.04,H+.588*i+.299),(-11.187,y+.242,H+.588*i),.019,5)
    box(finish("ead993",-5,.82),-11.46,-11.447,-13.25,-7.72,H+.151,H+3.37)
    for y in (-15.829,-7.035):
        box(teak,-11.453,-7.574,y,y+.098,H+2.42,H+2.526)
        for j in range(6):
            x=-11.24+j*.573
            box(wood,x,x+.061,y,y+.109,H,H+2.448)
    edge(finish("655d53",-9),-8.184,-6.94,-14.81,-8.14,H+.901,H+1.009)
    box(zinc,-6.949,-6.929,-14.806,-8.165,H+.934,H+.987)
    box(brass,-7.079,-7.054,-14.67,-8.294,H+.089,H+.157)
    for y in (-14.65,-13.16,-11.63,-10.11,-8.38):
        box(brass,-7.072,-7.05,y,y+.021,H+.149,H+.873)
    inject(data,"Kettle",(-7.432,-8.508,H+1.015),1.083,.164)
    inject(data,"Pot",(-7.808,-8.665,H+1.011),1.19,2.862)
    # Extractor, perforated steel, droplets tray and folded towel.
    for u in (-7.843,-7.407):
        tube(zinc,(u,-11.75,H+2.385),(u,-11.75,H+3.581),.122,16)
    edge(zinc,-7.995,-7.094,-12.956,-10.652,H+2.212,H+2.392)
    box(steel,-7.767,-7.074,-12.926,-10.678,H+2.096,H+2.237)
    box(finish("95a5a1",-11),-7.756,-7.061,-12.902,-10.697,H+2.072,H+2.207)
    for y in (-12.91,-11.806,-10.704):
        box(zinc,-7.782,-7.054,y,y+.027,H+2.064,H+2.211)
    for z in (H+1.016,H+1.044):
        edge(wood,-7.369,-6.995,-14.486,-14.043,z,z+.028,.006)
    towel=finish("e5d6b5",0,.43,.244)
    box(towel,-7.343,-6.923,-13.676,-13.368,H+1.008,H+1.022)
    box(towel,-6.944,-6.922,-13.676,-13.368,H+.811,H+1.022)
    for y in (-13.64,-13.413):
        box("446060",-6.923,-6.917,y,y+.013,H+.813,H+1.024)
        box("446060",-7.345,-6.917,y,y+.013,H+1.021,H+1.025)
    # Cutlery, takeaway slips, stacked bamboo steamers, brushed steel cooker and display.
    for y in (-13.96,-13.11,-9.18):
        tube(zinc,(-7.31,y,H+1.015),(-7.31,y,H+1.14),.084,12)
        for j in range(9):
            dx=.047*cos(2.4*j);dy=.048*sin(2.4*j)
            tube(wood,(-7.31+dx,y+dy,H+1.017),(-7.31+dx*1.48,y+dy*1.48,H+1.32+.016*j),.008,5)
        tea(data,-7.243,y+.207,H+1.01,.5*y)
        for i in range(5):
            z=H+1.014+i*.031
            tube(cream,(-7.55,y+.143,z),(-7.55,y+.143,z+.076),.061,12,.116)
    for j in range(2):
        y=-12.71+j*.543
        for i in range(4-j):
            z=H+1.014+i*.127
            tube(finish("dc9955",3,.47,.543),(-7.43,y,z),(-7.43,y,z+.116),.238,32)
            for v in (.016,.04,.084):
                tube(finish("a37439",3,.3,.753),(-7.43,y,z+v),(-7.43,y,z+v+.005),.239,32, .239,False)
            tube("8c5b36",(-7.43,y,z+.113),(-7.43,y,z+.129),.239,24)
        top=H+1.014+(4-j)*.127
        for k in range(-10,11):
            x=k*.021
            width=sqrt(.23**2-x*x)
            box(finish("d8b074",3,.29,.49),-7.43+x-.01,-7.43+x+.01,y-width,y+width,top-.003,top+.012)
        for k in (-1,1):
            tube(wood,(-7.43,y+.034*k,top+.004),(-7.43,y+.034*k,top+.052),.009)
        tube(wood,(-7.43,y-.039,top+.052),(-7.43,y+.039,top+.052),.009)
    tube(zinc,(-7.454,-11.51,H+1.017),(-7.454,-11.51,H+1.367),.298,48)
    for h in (H+1.051,H+1.342):
        tube(zinc,(-7.454,-11.51,h),(-7.454,-11.51,h+.017),.304,40)
    tube(ink,(-7.454,-11.51,H+1.011),(-7.454,-11.51,H+1.027),.305,40)
    tube(zinc,(-7.454,-11.51,H+1.37),(-7.454,-11.51,H+1.401),.32,48)
    tube(ink,(-7.454,-11.51,H+1.401),(-7.454,-11.51,H+1.458),.048,10,.061)
    for k in (-1,1):
        y=-11.51+k*.285
        for x in (-7.528,-7.381):
            tube(zinc,(x,y,H+1.249),(x,y+.114*k,H+1.283),.014)
        tube(ink,(-7.539,y+.114*k,H+1.283),(-7.369,y+.114*k,H+1.283),.021)
    for z in (H+1.017,H+1.31,H+1.59):
        box(zinc,-7.72,-7.02,-10.94,-9.65,z,z+.023)
        if z<H+1.5:
            for j in range(4):
                for x in (-7.515,-7.209):
                    y=-10.79+j*.31
                    inject(data,("RollA","RollB")[j%2],(x,y,z+.024),1.995,.41+2.1*j+1.7*x)
            box(shine,-7.128,-7.094,-10.876,-9.71,z+.254,z+.273)
    for y in (-10.96,-9.65):
        box(glass,-7.71,-7.055,y+.007,y+.018,H+1.03,H+1.596)
        box(steel,-7.067,-7.017,y-.004,y+.038,H+1.014,H+1.63)
    box(glass,-7.047,-7.033,-10.925,-9.649,H+1.031,H+1.585)
    for y in (-14.8,-13.447,-12.11,-10.77,-9.48,-8.09):
        box(brass,-7.13,-7.053,y,y+.047,H+2.33,H+3.54)
    for h in (2.34,3.12):box(brass,-7.148,-7.037,-14.81,-8.014,H+h,H+h+.073)
    box(glass,-7.112,-7.107,-14.81,-8.01,H+2.38,H+3.12)
    for y in (-14.77,-8.35):
        for j in range(4):
            x=-7.29+j*.127
            box(brass,x,x+.052,y,y+.184,H,H+3.36)
            box(glass,x+.031,x+.049,y+.015,y+.39,H+.21,H+2.49)
    # An eat-in niche, clear of the walk line.
    for y in (-18.84,-17.14):
        edge(wood,-8.4,-6.87,y-.357,y+.357,H+.73,H+.803)
        for x in (-8.21,-7.144):
            tube(ink,(x,y,H),(x,y,H+.75),.047)
            stool(x,y-.562,H);stool(x,y+.562,H)
        tea(data,-7.246,y,H+.806,y)
        clip(-8.62,-6.76,y-.776,y+.757,H,H+.84)
    for y in (-20.16,-19.1,-18.04,-16.98,-15.993,-15.886,-7.43,-6.99):
        box(teak,-7.51,-7.306,y,y+.091,H,H+3.58)
    box(glass,-7.422,-7.404,-20.15,-16.004,H+.11,H+3.51,True)
    # Repair booth with a clock in three depths and a brass task arm.
    zone("Watch")
    box(teak,-8.27,-6.96,-6.72,-2.29,H,H+.961,True)
    edge(wood,-8.317,-6.849,-6.753,-2.275,H+.959,H+1.034)
    box(wood,-9.51,-9.32,-6.74,-2.26,H,H+3.57,True)
    f=Front(-9.32,-6.426,pi/2)
    f.window(2.02,3.49,H+.901,1.71,4,teak,brass)
    # The narrow return wall carries the repaired clocks. A repeated tray of
    # identical dials would read as a shop display, not a working repair bench.
    for j in range(3):
        y=-5.34+j*.922
        r=(.245,.307,.185)[j]
        h=H+(2.11,2.34,2.12)[j]
        tube([teak,brass,steel][j],(-9.17,y,h),(-9.029,y,h),r+.032,32)
        tube("f3e2b8",(-9.032,y,h),(-9.018,y,h),r,32)
        for k in range(12):
            a=k*pi/6
            tube(ink,(-9.014,y+r*.79*sin(a),h+r*.79*cos(a)),(-9.014,y+r*.94*sin(a),h+r*.94*cos(a)),r*.023,6)
        for a,size in [(j*.37,.72),(j+1.56,.57)]:
            tube(ink,(-9.008,y,h),(-9.008,y+r*size*sin(a),h+r*size*cos(a)),.01,6)
        tube(brass,(-9.018,y,h),(-8.992,y,h),.021)
    box(wood,-9.302,-8.861,-6.44,-2.784,H+1.219,H+1.278)
    for j in range(8):
        y=-6.296+j*.418
        for k in range(1+j%3):
            h=H+1.278+k*.106
            box(["a78448","365846","884937"][j%3],-9.164,-8.92,y,y+.327,h,h+.104)
            box(cream,-8.922,-8.914,y+.069,y+.228,h+.023,h+.079)
    inject(data,"Alarm",(-7.314,-5.422,H+1.039),1.125,pi/2)
    inject(data,"Alarm",(-9.014,-3.184,H+1.28),1.24,1.31)
    edge("315849",-7.806,-7.067,-4.952,-3.817,H+1.035,H+1.052,.005)
    for i in (0,1,2):
        y=-4.79+.297*i
        x=-7.258+.022*i
        tube(teak if i else steel,(x,y,H+1.054),(x,y,H+1.081),.051,14)
        tube(zinc,(x-.323,y,H+1.065),(x-.126,y+.028,H+1.065),.008)
        tube(["755337","3c4d54","b0965a"][i],(x-.543,y-.014,H+1.065),(x-.323,y,H+1.065),.02)
        for j in range(3):
            q=x-.063-.041*j
            tube(brass,(q,y+.092,H+1.056),(q,y+.092,H+1.071),.018,9)
    for j in range(2):
        y=-3.768+.216*j
        tube("c29047",(-7.412,y,H+1.037),(-7.412,y,H+1.076),.083,16)
        tube(cream,(-7.412,y,H+1.07),(-7.412,y,H+1.078),.069,16)
    for j in (0,1):
        y=-5.894+j*3
        tube(steel,(-7.47,y,H+1.06),(-7.59,y,H+1.77),.032)
        tube(steel,(-7.59,y,H+1.77),(-7.269,y+.143,H+1.924),.032)
        tube("5a785d",(-7.25,y+.136,H+1.797),(-7.25,y+.136,H+1.987),.157,16,.042)
        tube(shine,(-7.25,y+.136,H+1.78),(-7.25,y+.136,H+1.81),.12,12)
    box(teak,-7.57,-7.161,-5.633,-3.484,H+2.47,H+3.131)
    sign(Front(-7.161,-5.633,pi/2),"修表",.54,.033,H+3.048,.517)
    stool(-6.452,-5.38,H)
    pot(-6.61,-2.604,H,.31)

def arcade(data):
    zone("Ice")
    f=Front(-4.54,-20.2,pi/2)
    for i in range(6):
        y=-20+i*3.45
        box(stone,-4.94,-4.508,y-.053,y+.439,H,H+.426)
        tiled(-4.89,-4.558,y,y+.394,H+.425,H+3.55)
        box(jade,-4.96,-4.496,y-.088,y+.476,H+3.315,H+3.605)
        # Centre the 309 mm arch in its 394 mm tiled pier. The old front
        # faces shared a plane across the spring line on all six piers.
        vault(y+(.394-.309)*.5)
        if i<5:lamp(-5.898,y+1.86,H+2.831)
    f.B(jade,0,18.05,.012,.092,H+3.522,H+4.076)
    f.B(cream,.02,18.02,.003,.176,H+4.079,H+4.159)
    f.B(steel,6,11.8,.113,.301,H+3.08,H+4.028)
    for h in (3.147,3.947):f.B(brass,6.07,11.73,.301,.315,H+h,H+h+.018)
    sign(f,"岭南冰室",7.42,.353,H+3.932,.743)
    for u in (2.1,5.445,8.837,12.32,15.803):
        f.window(u,2.13,H+4.76,1.915,3,steel,cream,u in (2.1,8.837))
        for j in (-1,1):
            a=u+j*1.32
            f.B(jade,a-.2,a+.2,.102,.217,H+4.69,H+6.712)
            for k in range(12):f.B(steel,a-.193,a+.193,.204,.247,H+4.72+k*.16,H+4.798+k*.16)
        for j in range(16):
            a=pi*j/16
            b=pi*(j+1)/16
            f.pipe(limestone,u+1.53*cos(a),.183,H+6.698+.49*sin(a),u+1.53*cos(b),.183,H+6.698+.49*sin(b),.096)
        f.window(u,3.17,H+7.808,2.09,5)
    f.B(limestone,0,18,.007,.609,H+7.39,H+7.61)
    f.B(steel,-.15,18.22,.003,.432,H+10.51,H+10.78)
    f.stack(17.777,H+.22,10.41)
    apartment(Front(-4.54,-2.1,pi),11.45,7.55,2,4)
    zone("Return")
    r=Front(8.6,-6,-pi/2)
    apartment(r,18.86,H+3.66,2,5)
    for i in range(5):r.shop(.27+i*3.68,3.074,H+.05,i%3)
    b=Front(14.96,-23.1,pi)
    # The line of the bus lane carries through a portal in the existing south frontage.
    apartment(b,30.96,H+4.872,1,8,False)
    b.shop(20.271,2.92,H+.036,0)
    b.shop(24.105,3.469,H+.019,2)
    b.shop(6.712,2.531,H+.026,3)
    b.B(stone,9.42,19.764,.003,.363,H+4.553,H+4.786)
    for u in (9.42,19.42):
        b.B(stone,u,u+.339,.051,.386,H,H+4.559)
        b.B(steel,u-.067,u+.461,.17,.461,H+3.222,H+3.354)
    for j in range(5):
        y=-23.48-j*1.43
        box(stone,-4.53,5.23,y-.103,y+.103,H+4.58,H+4.76)
        for x in (-2.44,3.16):
            tube(shine,(x,y,H+4.535),(x,y,H+4.586),.149,16)
    # Beyond the playable edge, the covered road bends behind the retaining wall.
    box(dark,-9.381,-4.544,-43,-29.781,H-.1,H+7.14)
    box(dark,-6.118,18.411,-44.36,-42.244,H-.19,H+8.14)
    box(stone,-4.574,-3.549,-42.417,-22.996,H-.18,H+.082)
    box(stone,4.281,5.23,-33.6,-22.997,H-.175,H+.082)
    box(asphalt,-3.55,4.28,-41.721,-22.99,H-.189,H+.017)
    box(asphalt,4.28,17.349,-41.721,-33.6,H-.189,H+.017)
    for x in (-3.298,4.101):
        box("d8c075",x,x+.065,-39.401,-22.91,H+.017,H+.026)
    for y in (-25.1,-28.1,-31.1,-34.1,-37.1):
        box("dcccc0",.256,.361,y,y+1.471,H+.017,H+.023)
    # Edge of the garden at the far side of the bend. A low kerb carries the road to the left.
    box(asphalt,-3.553,17.351,-42.25,-41.72,H-.164,H+.014)
    box(flood,-4.49,17.34,-42.26,-40.173,H,H+.741)
    box(limestone,-4.53,17.34,-42.29,-40.072,H+.728,H+.806)
    for j in range(4):
        x=-3.328+3.711*j
        box(brick,x,x+3.693,-42.278,-41.822,H+.715,H+5.847)
        box(limestone,x-.021,x+3.7,-42.278,-41.604,H+5.858,H+6.111)
        f=Front(x+3.658,-41.822,pi)
        f.window(1.841,2.7,H+2.78,2.571,4,steel,stone,j%2==0)
        for u in (.601,1.79,2.772):
            foliage(x+u,-40.686,H+.799,1.303+.449*sin(j+u*4.6))
    for j in range(8):
        x=-3.291+j*1.039
        box(ink,x,x+.947,-40.17,-40.115,H+.09,H+.621)
        for h in (.081,.37):
            beam("e9c878",(x+.559,-40.103),(x+.866,-40.106),.035,H+h,H+h+.164)
    for x in (-3.341,-2.646,2.82,3.663):
        tube(ink,(x,-24.577,H),(x,-24.577,H+.697),.073,10)
        tube(cream,(x,-24.577,H+.473),(x,-24.577,H+.584),.077,10)
    for j in range(7):
        y=-21.316+3.05*j
        box(teak,-17.69,-17.62,y,y+.127,H,H+3.28)
        box(steel,-17.669,-17.607,y,y+2.994,H+2.933,H+3.081)
    box(limestone,-17.959,-17.249,-22.989,.064,H+3.091,H+3.343)
    apartment(Front(-17.809,-22.9,pi/2),22.931,H+3.81,1,6,False)
    apartment(Front(23,-6,pi),14.3,H+3.61,2,4,False)
    zone("Stops")
    box(asphalt,-3.55,4.28,-22.99,-6.11,H-.03,H+.017)
    for x in (-3.65,4.29):
        edge(stone,x,x+.115,-22.981,-6.102,H,H+.097)
        box("e7c775",x+.27 if x<0 else x-.205,x+.359 if x<0 else x-.133,-22.91,-6.13,H+.017,H+.025)
    for j in range(5):
        y=-22.11+3*j
        box("f3e8c5",.256,.361,y,y+1.47,H+.017,H+.024)
    for i in range(12):box("d5d8c8",-3.32+i*.616,-2.959+i*.616,-9.06,-7.11,H+.017,H+.026)
    for y in (-17.95,-12.57):
        box(steel,6.812,6.928,y,y+.106,H,H+2.831,True)
        box(steel,4.83,7.14,y,y+.106,H+2.673,H+2.78)
    box(glass,4.84,7.125,-17.94,-12.52,H+2.74,H+2.79)
    box(glass,6.812,6.83,-17.853,-12.51,H+.57,H+2.686,True)
    for x in (4.803,5.932,6.932):box(steel,x,x+.071,-18.03,-12.46,H+2.74,H+2.82)
    edge(wood,6.19,6.68,-17.44,-13.41,H+.432,H+.521)
    box(wood,6.661,6.73,-17.43,-13.42,H+.55,H+.938)
    for y in (-17.32,-15.36,-13.57):box(ink,6.259,6.659,y,y+.082,H,H+.45)
    clip(6.189,6.714,-17.424,-13.404,H,H+.929)
    box("173754",4.796,4.962,-12.25,-11.292,H,H+2.567,True)
    f=Front(4.796,-11.292,-pi/2)
    sign(f,"江湾路北站",.022,.021,H+2.398,.18)
    f.B(cream,.043,.921,.01,.033,H+.619,H+2.013)
    for j in range(4):
        v=H+.818+.303*j
        f.B(["217478","ca7541","2f3c63","7c7642"][j],.112,.816,.042,.054,v,v+.035)
        for i in range(6):f.B(ink,.145+i*.125,.164+i*.125,.054,.067,v-.012,v+.053)
    kitchen(data)
