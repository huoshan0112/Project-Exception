"""Jiangwan's old water court. Facades follow foundations, not the slope."""
from street import *
from living import vines,blind,drape
from hillside import at,width,deck,height,cut,gate0,gate1,length

clay=finish("aa573a",0,.71,.72)
wash=finish("cbbc9e",0,.49,2.171)
blue=finish("295958",4,.31,1.562)
slate=finish("414643",5,.44,.781)
rail=finish("284644",4,.15,2.35)
old=finish("78533a",3,.59,1.289)
sand=finish("b5a386",2,.67,1.541)
moss=finish("546548",0,.36,1.92)
jade_tile=finish("35685c",-8)
milk=finish("dfcda9",-8)
glow=finish("ffcd73",-5,1.72)
tile=finish("705141",5,.54,.71)
sun=finish("c89041",0,.33,1.27)
red=finish("833a2e",4,.32,2.17)


def glazed(data,f,u,z,scale=1):
    inject(data,'MoonSash',(*f.xy(u,.007),z),scale,atan2(f.b,f.a))
    f.B(glass,u-.554*scale,u+.554*scale,.064*scale,.084*scale,z+.546*scale,z+1.427*scale)


def hanging(f,u,d,z,drop=.418):
    f.pipe(ink,u,d,z,u,d,z-drop,.011)
    p=(*f.xy(u,d),z-drop)
    tube(rail,p,add(p,(0,0,.135)),.228,16,.056)
    tube(glow,add(p,(0,0,-.036)),p,.116,14,.212)
    tube(cream,add(p,(0,0,-.084)),add(p,(0,0,-.036)),.043,12,.068)


def eaves(f,x,w,h,depth=.68):
    # The roof edge shows two layers of fired half-round tile. A single
    # pitched face catches the sun behind the heavier rolled nose.
    b=f.B
    pts=[(*f.xy(u,d),z) for u,d,z in [(x,.013,h+.286),(x,depth,h),(x+w,depth,h),(x+w,.013,h+.286)]]
    face(slate,pts)
    face(old,pts[::-1])
    b(old,x,x+w,depth-.103,depth-.029,h-.151,h)
    b(sand,x+.057,x+w-.057,.01,.229,h-.246,h-.064)
    b(rail,x+.014,x+w-.014,depth-.063,depth+.015,h-.061,h-.009)
    n=round(w/.186)
    for j in range(n):
        u=x+(j+.5)*w/n
        # Thin half-round ceramic shells. Leave the mouths hollow and
        # taper towards the ridge, instead of closing them with discs.
        glaze=(slate,tile,finish('53463c',5,.51,.64),slate)[(j+j//5)%4]
        def roll(k,d,r):
            a=pi*k/6
            return (*f.xy(u+cos(a)*r,d),h+.286*(1-d/depth)+sin(a)*r-.009)
        for k in range(6):
            t=depth+.049
            a,c=roll(k,.022,.052),roll(k+1,.022,.052)
            p,q=roll(k,t,.071),roll(k+1,t,.071)
            m,v=roll(k,t,.055),roll(k+1,t,.055)
            face(glaze,[a,c,q,p])
            face(finish("875b43",5,.61,.43),[p,q,v,m])
            face("423027",[m,v,roll(k+1,.013,.043),roll(k,.013,.043)])
        if j<n-1:
            b(slate,u+.066,u+w/n-.066,depth-.016,depth+.024,h-.032,h+.004)
        if j%6==2:
            b(old,u-.044,u+.044,.024,depth-.038,h-.234,h-.118)
            f.pipe(old,u,.104,h-.54,u,depth-.129,h-.183,.055)


def balcony(f,a,w,h,shade=blue):
    b=f.B
    b(wash,a,a+w,.012,.723,h-.172,h)
    b(sand,a-.043,a+w+.043,.646,.754,h-.128,h-.064)
    b(shade,a,a+w,.681,.731,h+.119,h+.176)
    f.pipe(shade,a,.704,h+.938,a+w,.704,h+.938,.029)
    for u in (a+.034,a+w-.034):
        b(shade,u-.029,u+.029,.653,.737,h,h+.979)
        f.pipe(shade,u,.72,h+.938,u,.03,h+.938,.029)
        f.pipe(shade,u,.102,h-.526,u,.582,h-.15,.034)
    n=round(w/.227)
    for j in range(1,n):
        u=a+w*j/n
        b(shade,u-.013,u+.013,.693,.718,h+.147,h+.93)


def creeper(f,u,d,z,count,seed):
    # Woody bougainvillea stems with irregular sprays of thin paired blades.
    rng=random.Random(seed)
    for j in range(count):
        x=u+.189*j
        prev=(*f.xy(x,d-.095),z)
        for k in range(rng.randint(4,10)):
            x+=rng.uniform(-.089,.099)
            y=d+.131*sin(.57*k)+rng.uniform(.013,.043)
            h=z+.167-.127*k+.106*cos(3*j+.71*k)
            pt=(*f.xy(x,y),h)
            tube('53603a',prev,pt,.007,4,.005,False)
            prev=pt
            bloom=rng.random()<.33
            for l in range(6):
                a=2.4*l+k
                size=rng.uniform(.105,.211)
                tangent=(cos(a),sin(a),0)
                left=(-sin(a),cos(a),0)
                side=mul(left,.28*size)
                centre=add(pt,add(mul(tangent,.49*size),(0,0,.043)))
                tip=add(pt,add(mul(tangent,size),(0,0,rng.uniform(-.11,.061))))
                color=finish(rng.choice(('204733','36502a','52662a','658234','3b5d27')),-4)
                for sign in (-1,1):
                    p=add(centre,add(mul(side,sign),(0,0,-.021)))
                    uv=[(.5,0),(.5,.52),(.5,1),(.5+.5*sign,.5)]
                    face(color,[pt,centre,tip,p],uv=uv)
                if bloom and l%2:
                    bud=add(centre,(0,0,.036))
                    for q in range(3):
                        b=a+2*pi*q/3
                        top=add(bud,(.043*cos(b),.043*sin(b),.062))
                        p=add(bud,(.044*cos(b+.59),.044*sin(b+.59),.029))
                        v=add(bud,(.047*cos(b-.681),.047*sin(b-.681),.026))
                        face(finish(rng.choice(('c54847','ce4363','e95764','b84151','eb765e')),-4),
                             [bud,p,top,v],uv=[(.5,0),(1,.53),(.5,1),(0,.53)])


def door(f,x,w,z,c=blue):
    b=f.B
    b(ink,x,x+w,.02,.084,z,z+2.52)
    for u in (x,x+w-.09):
        b(old,u,u+.09,.041,.196,z,z+2.573)
    for a in (x+.084,x+w*.5):
        r=a+w*.5-.1
        b(c,a,r,.079,.128,z+.017,z+2.117)
        for h in (.141,.608):
            b(wood,a+.062,r-.062,.117,.141,z+h,z+h+.318)
            b(c,a+.089,r-.089,.132,.156,z+h+.023,z+h+.287)
        b("344349",a+.061,r-.061,.129,.143,z+1.024,z+1.946)
        b(glass,a+.066,r-.066,.147,.158,z+1.037,z+1.94)
        for k in range(3):
            u=a+.065+(r-a-.13)*k*.5
            b(c,u-.018,u+.018,.154,.175,z+1.011,z+1.966)
        b(brass,a+.057,a+.104,.136,.188,z+.891,z+1.041)
    for j in range(7):
        a=x+w*(j+.42)/7
        b(old,a,a+.032,.082,.151,z+2.119,z+2.511)
    for h in (2.075,2.453):b(old,x-.052,x+w+.052,.068,.192,z+h,z+h+.091)
    b(stone,x-.104,x+w+.104,.011,.303,z,z+.078)

def courtyard(data):
    zone('HillCourt')
    f=Front(-33.662,10.761)
    z=deck
    b=f.B
    eaves(f,-.208,8.132,9.381,.881)
    b(sand,-.031,7.741,-.132,.184,9.172,9.372)
    b(wash,-.108,7.855,-.11,.217,5.624,5.979)
    b(old,-.161,7.914,.176,.268,5.719,5.814)
    for x in (.024,2.568,4.838,7.233):
        b(wash,x-.125,x+.125,-.309,.163,z,5.778,True)
        b(jade_tile,x-.153,x+.153,-.329,.19,z,z+.916)
        b(sand,x-.176,x+.174,-.349,.212,z+.889,z+.981)
        for h,v in ((5.304,.16),(5.498,.213),(5.589,.269)):
            b(sand,x-v,x+v,-.341,v,h,h+.122)
        b(sand,x-.056,x+.056,.123,.227,6.016,9.217)
    for j,x in enumerate((1.294,3.689,6.074)):
        glazed(data,f,x,6.492,1.023)
        hanging(f,x,-.663,5.715,.411+.061*j)
    balcony(f,2.401,2.581,6.13)
    b(blue,2.726,4.858,.269,.643,6.161,6.494)
    creeper(f,2.907,.763,6.89,9,212)
    for x in (.456,1.957,5.19,6.766):
        b(blue,x-.096,x+.096,.059,.316,6.353,8.017)
    f.stack(7.443,z+.07,6.518)
    front=Front(-33.662,12.15)
    door(front,2.679,2.094,z,red)
    for x in (1.19,6.056):
        front.window(x,1.826,z+.866,1.574,3,blue,sand)
    front.B(jade_tile,0,2.59,.011,.071,z,z+.807)
    front.B(jade_tile,4.841,7.28,.011,.071,z,z+.807)
    b(wood,-.01,7.41,-1.386,-.025,5.645,5.746)
    for j in range(12):
        a=.177+j*.618
        b(old,a,a+.068,-1.388,-.033,5.554,5.654)
    # A hatched return, a long ceramic wash trough and its supply pipe.
    side=Front(-26.365,10.776,-pi/2)
    side.B(milk,.081,4.137,.013,.092,z+.069,z+1.21)
    side.B(jade_tile,.07,4.151,.009,.111,z+1.104,z+1.161)
    side.B(blue,.82,3.263,.118,.647,z+.54,z+.641)
    for x in (.901,3.052):
        side.B(sand,x,x+.13,.137,.565,z,z+.565,True)
    for x in (.826,3.174):
        side.B(milk,x,x+.084,.115,.641,z+.632,z+.799)
    side.B(milk,.819,3.259,.574,.671,z+.618,z+.812)
    side.B(None,.82,3.28,.112,.663,z,z+.793,True)
    for x in (1.413,2.643):
        side.pipe(zinc,x,.107,z+.996,x,.371,z+.996,.024)
        side.pipe(zinc,x,.371,z+1.02,x,.371,z+.932,.023)
        side.pipe(brass,x-.077,.193,z+1.048,x+.077,.193,z+1.048,.012)
        side.pipe(zinc,x,.193,z+.993,x,.193,z+1.061,.011)
    # Shallow rain shelter by the court entrance. The central walk is free.
    gate=Front(-33.662,6.589)
    eaves(gate,1.938,2.923,z+2.697,.411)
    for x in (2.104,4.598):
        gate.B(brick,x-.159,x+.159,-.293,.088,z,z+2.698,True)
        gate.B(sand,x-.193,x+.193,-.321,.126,z,z+.329)
        gate.B(wash,x-.201,x+.201,-.315,.117,z+2.281,z+2.532)
    gate.B(old,1.991,4.747,-.124,.063,z+2.359,z+2.665)
    gate.light(4.61,.102,z+1.597)
    for x in (1.213,1.523):
        gate.B(blue,x-.022,x+.275,.023,.148,z+.564,z+.946)
        gate.B(rail,x-.04,x+.293,.009,.206,z+.918,z+.961)
        gate.B(ink,x+.014,x+.237,.14,.162,z+.83,z+.88)
        gate.B(brass,x+.014,x+.238,.153,.181,z+.864,z+.887)
        gate.B(cream,x+.043,x+.154,.148,.157,z+.694,z+.754)
        gate.pipe(brass,x+.219,.157,z+.678,x+.219,.178,z+.678,.018)
    gate.B(old,4.388,4.829,.107,.165,z+2.01,z+2.044)
    for x in (4.524,4.693):
        gate.B(rail,x-.011,x+.011,.272,.301,z+1.641,z+2.01)
    for j in range(3):
        gate.B(rail,4.482,4.733,.271,.299,z+1.702+.114*j,z+1.716+.114*j)
    # The low side wall catches afternoon laundry and terracotta pots.
    left=Front(-33.657,6.588,pi/2)
    left.B(teak,.046,4.091,.025,.181,z+2.251,z+2.382)
    for a in (1.102,3.365):
        left.pipe(teak,a,.054,z+1.816,a,.712,z+2.543,.032)
        left.pipe(teak,a,.707,z+2.543,a,.703,z+.081,.041)
    left.pipe(brass,.552,.72,z+2.53,3.953,.72,z+2.53,.017)
    drape(left,.748,.713,z+2.535,.632,1.183,finish('bd7957',-14,3,.294))
    drape(left,1.617,.713,z+2.535,.549,.851,finish('d6b888',-14,1,.301))
    drape(left,2.276,.713,z+2.535,.904,1.073,finish('7a9c9d',-14,2,.31))
    # Tea by the wash basin. No fixtures in the central route through the portico.
    for x in (-32.379,-31.333):
        for y in (9.616,10.128):
            tube(old,(x,y,z),(x,y,z+.672),.038,8,.054)
    edge(wood,-32.527,-31.172,9.528,10.236,z+.653,z+.722,.016)
    clip(-32.527,-31.172,9.528,10.236,z,z+.722)
    for x,y,name,scale,ang in [(-32.177,9.924,"Kettle",.918,.781),
                               (-31.86,9.72,"Cup",1.19,.02),(-31.617,10.111,"Cup",1.14,1.6),
                               (-31.412,9.786,"Aloe",1.08,.183)]:
        inject(data,name,(x,y,z+.726),scale,ang)
    for x in (-32.26,-31.54):
        tube(blue,(x,9.135,z),(x,9.135,z+.353),.143,10,.111)
        tube(old,(x,9.135,z+.343),(x,9.135,z+.408),.166,14)
    clip(-32.448,-31.356,8.97,9.289,z,z+.403)
    front.plant(5.421,.864,z,.294)
    front.plant(5.916,.846,z,.138)
    for x in (-33.326,-26.673):
        pot(x,7.142,z,.261)
    # A raised waste channel and flush brass line around the flagstones.
    for x in (-31.024,-29.077):
        box(sand,x,x+.091,6.921,10.877,z-.028,z+.004)
    for y in (7.225,10.071):
        box(sand,-30.937,-29.077,y,y+.083,z-.01,z+.004)
    for y in (6.989,10.43):
        box(ink,-30.828,-29.313,y,y+.082,z-.013,z+.007)
        for j in range(26):
            x=-30.811+j*.058
            box(zinc,x,x+.014,y-.009,y+.085,z+.002,z+.011)
    for x in (-31.148,-28.901):
        pot(x,7.331,z,.136)
    creeper(f,.031,.339,6.31,6,215)
    zone('Lodging')
    creeper(Front(0,8.5),2.856,1.485,4.929,4,193)


def banks(data):
    zone('BankWest')
    # Windows on the south side climb into an early glazed tenement.
    f=Front(-25.11,.644,pi)
    for x in (.198,4.86,9.683):
        f.B(wash,x-.133,x+.133,.011,.243,2.382,8.51)
    f.B(moss,.011,9.873,.01,.136,1.94,3.682)
    f.B(wash,0,9.811,.074,.302,3.602,3.759)
    f.B(finish('d89964',0,.33,1.333),.031,9.781,.009,.092,3.754,8.342)
    for j in range(4):
        x=1.317+j*2.415
        f.window(x,1.791,3.913,1.652,4,blue,sand)
        if j!=2:f.window(x,1.693,6.378,1.47,3,old,wash)
        else:glazed(data,f,x,6.194,.849)
    f.B(rail,.042,9.819,.128,.399,5.78,5.861)
    balcony(f,2.538,4.76,5.989)
    blind(f,2.682,1.728,7.992,1.031,.716)
    drape(f,5.827,.699,6.933,.644,1.043,finish('739093',-14,2,.24))
    f.stack(.32,2.466,5.709)
    f.air(8.658,5.928)
    f.awning(.399,3.874,5.684,.631,blue)
    eaves(f,-.182,10.218,8.486,.784)
    f=Front(-18.02,2.633,pi)
    f.B(brick,.013,6.707,.012,.11,2.412,5.793)
    for j,x in enumerate((1.238,3.406,5.537)):
        f.window(x,1.372,3.675,1.801,2,old if j==0 else blue,wash)
        f.window(x,1.464,6.609,2.18,3,blue,sand)
    balcony(f,.208,4.138,6.038)
    f.B(wash,-.182,6.943,.052,.362,9.811,10.307)
    f.air(5.617,6.08)
    f.stack(6.439,2.238,7.614)
    # A narrow pitched return at the end of the view from the tunnel.
    f=Front(-35.257,1.24,pi)
    f.B(sand,.082,7.231,.003,.183,4.81,5.28)
    for x in (1.182,3.581,5.994):
        f.window(x,1.669,5.971,1.865,3,old,sand)
        f.window(x,1.531,9.341,1.724,2,blue,wash)
    f.awning(.023,6.73,8.292,1.071,red)
    f.stack(.241,4.212,7.641)
    f.B(wash,-.122,7.275,.002,.319,11.716,12.173)
    f=Front(-39.72,1.805,pi/2)
    for x in (1.531,4.483,7.439):
        f.window(x,1.82,3.301,1.929,3,old,wash)
        f.window(x,1.754,6.346,2.274,3,rail,wash)
    balcony(f,.63,5.129,5.813)
    f.B(jade_tile,0,9.284,.021,.143,1.234,2.918)
    f.B(wash,0,9.284,.026,.199,2.81,3.015)
    f.awning(.116,8.737,5.598,.76,rail)
    f.stack(6.079,1.191,7.973)
    f.light(5.818,.068,3.534)
    f.B(wash,-.118,9.299,.034,.379,9.056,9.513)
    # River facade. Morning light grazes the shuttered return to the quay.
    zone("BankExit")
    f=Front(-17.12,23.801,pi)
    for x in (1.241,3.637,5.976,7.924):
        f.window(x,1.58,4.119,1.78,3,rail,wash)
        f.window(x,1.327,7.048,1.624,2,old,wash)
        f.window(x,1.406,9.782,1.706,2,old,sand)
    balcony(f,.132,4.66,6.356)
    f.stack(4.771,1.661,9.847)
    f.B(rail,0,8.88,.009,.325,11.686,11.981)
    f=Front(-26,23.801,-pi/2)
    for x in (1.52,4.438,7.535):
        f.window(x,2.147,7.123,1.716,4,rail,sand)
        f.window(x,2.212,9.92,1.632,3,rail,sand)
    balcony(f,.315,5.389,6.687)
    f.awning(.264,5.497,9.273,.788,blue)
    f.B(wash,-.114,9.32,.01,.422,11.617,11.993)
    f.B(jade_tile,.089,9.122,.007,.134,3.13,6.231)
    f.B(sand,-.084,9.361,.012,.252,6.092,6.317)
    for x in (1.492,4.207,7.233):
        glazed(data,f,x,3.691,.913)
    f.B(moss,4.471,9.231,.009,.123,.181,3.141)
    f.window(7.01,2.837,1.326,1.452,4,old,wash)
    f.stack(5.179,.024,11.58)
    f.awning(.548,4.016,3.279,.856,red)
    f.light(4.778,.128,2.06)
    f.light(.556,.082,2.193)
    for x in (.281,4.738):
        f.B(sand,x-.187,x+.187,.008,.295,-.228,3.112)
    # West and north ends of the same residence differ in their floor levels.
    f=Front(-33.691,14.45,-pi/2)
    eaves(f,-.083,3.944,9.365,.531)
    f.window(1.788,2.212,6.562,1.765,4,rail,sand)
    f.window(1.717,1.975,3.125,1.849,3,old,wash)
    f.awning(.219,3.139,5.344,.71,old)
    f.B(sand,.037,3.721,.004,.184,1.06,2.418)
    f.stack(.234,1.407,7.741)
    f=Front(-25.93,14.45,pi)
    for x in (1.58,4.166,6.573):
        f.window(x,1.814,7.031,1.694,3,blue,sand)
    eaves(f,-.175,8.119,9.322,.574)
    f.window(6.331,1.68,3.239,1.914,3,old,sand)
    f=Front(-26.217,16.764,pi)
    door(f,.457,1.466,1.112)
    f.B(old,0,4.851,.012,.127,3.921,4.021)
    f.window(3.452,1.851,1.872,1.502,3,blue,wash)
    f.window(2.638,3.455,4.256,1.667,5,blue,sand)
    f.awning(.015,4.784,3.793,.976,blue)
    balcony(f,.421,4.091,3.871)
    blind(f,1.959,1.616,6.111,.956,.777)
    f.light(2.087,.091,2.357)
    f.B(sand,-.146,4.985,.03,.348,6.277,6.588)
    f.stack(4.624,1.069,5.275)
    f=Front(-31.043,16.764,-pi/2)
    f.window(1.091,1.5,4.222,1.667,3,blue,sand)
    f.window(1.176,1.434,1.803,1.461,3,blue,wash)
    f.B(sand,-.073,2.311,.01,.352,6.277,6.588)



def plate(f,x,d,z,w,words):
    glyph.update({"里":"1216 12828616 1484 5059 2787 0999"})
    # White enamel inset with a small rolled brass lip.
    f.B(brass,x-w*.5-.018,x+w*.5+.018,d,d+.04,z-.189,z+.189)
    f.B(cream,x-w*.5,x+w*.5,d+.039,d+.052,z-.17,z+.17)
    f.B(rail,x-w*.5+.012,x+w*.5-.012,d+.049,d+.063,z-.154,z+.154)
    sign(f,words,x-len(words)*.129,d+.071,z+.123,.258)


def passage():
    # Below the tailor, joists follow the existing floor upstairs. Tile
    # courses step down independently of the ramp and its running kerb.
    zone('Uphill')
    for upper in (True,False):
        if upper:
            a,b,l,r,z=-17,-9.6,8.628,11.142,6.672
            faces=[Front(a,l,pi),Front(b,r)]
            trim=old
        else:
            zone('BankExit')
            a,b,l,r,z=-26,-17.12,19.346,22.908,3.125
            faces=[Front(a,l,pi),Front(b,r)]
            trim=rail
        w=b-a
        cy=(l+r)*.5
        for j,f in enumerate(faces):
            lo=3.565 if upper else -.122
            n=4 if upper else 5
            for i in range(n):
                u=w*i/n
                h=lo+1.01+.124*(n-1-i if j==0 else i)*(1 if upper else -1)
                if not upper:h+=.449
                f.B(jade_tile if upper else milk,-u-w/n,-u,.005,.054,lo,h)
                f.B(old if upper else blue,-u-w/n,-u,.018,.073,h-.03,h+.064)
                f.B(trim,-u-w/n-.047,-u-w/n+.047,.01,.088,lo,z-.057)
            f.B(wash,-w,0,.004,.084,z-.224,z-.028)
            f.B(trim,-w,0,.083,.117,z-.189,z-.111)
            f.pipe(zinc,-.03,.129,z-.241,-w+.033,.129,z-.241,.026)
            for i in range(4):
                x=-.61-i*(w-1.22)/3
                f.pipe(brass,x,.087,z-.242,x,.17,z-.242,.038)
        k=13 if upper else 9
        for j in range(k+1):
            x=a+.081+(w-.162)*j/k
            box(trim,x-.046,x+.046,l+.021,r-.021,z-.108,z-.006)
        for x in ((-11.26,-15.24) if upper else (-23.931,-19.269)):
            hanging(Front(x,cy),0,0,z,.324 if upper else .407)
            tube(ink,(x,l,z-.127),(x,cy,z-.127),.015,7)
        # Shallow shuttered service windows preserve head/shoulder clearance.
        for j in range(2 if upper else 4):
            f=faces[j%2]
            x=-(w*(.278 if j<2 else .719))
            h=z-1.232 if upper else z-1.456
            f.B(ink,x-.736,x+.736,.011,.074,h,h+.866)
            for s in (-.683,0,.683):
                f.B(trim,x+s-.04,x+s+.04,.059,.112,h-.019,h+.876)
            for s in range(8):
                t=h+.056+s*.104
                f.B(blue if upper else old,x-.673,x+.673,.075,.096,t,t+.067)
            f.B(sand,x-.771,x+.771,.042,.143,h-.043,h+.013)
    # The lane reads in both directions from the stair and the waterfront.
    f=Front(-9.60,8.628,pi/2)
    f.B(old,.014,2.504,.016,.153,6.488,6.726)
    for x in (.115,2.413):
        f.B(rail,x-.078,x+.078,.003,.139,4.191,6.541)
        f.B(brass,x-.091,x+.091,.006,.148,6.329,6.372)
    plate(f,3.147,.086,5.877,1.026,'江湾里')
    f.B(blue,2.537,3.744,.007,.081,4.195,5.391)
    f.B(wash,2.536,3.764,.014,.099,5.322,5.421)
    f=Front(-17.12,19.346,pi/2)
    f.B(rail,-.02,3.576,.014,.186,2.931,3.294)
    for x in (.102,3.461):
        f.B(sand,x-.106,x+.106,.004,.179,-.124,2.974)
        f.B(blue,x-.139,x+.139,.011,.212,-.124,.706)
    plate(f,1.781,.191,3.094,1.041,'江湾里')
    # Mount the plaque above the fabric awning with its back against tile.
    plate(Front(-26,23.801,-pi/2),2.729,.135,3.51,1.263,'江湾渡口')
    # Cornice and small rooms over the inland exit.
    f=Front(-17,18.5,-pi/2)
    for x in (1.733,4.942,8.113):
        for z in (7.516,10.477):
            f.window(x,1.981,z,1.836,3,blue,sand)
    f.B(sand,.012,10.284,.012,.265,13.766,14.728)
    f.awning(6.997,3.173,6.758,.81,rail)
    f.B(jade_tile,4.286,7.352,.004,.092,2.363,5.016)
    f.window(5.936,1.656,5.111,1.201,2,old,wash)
    f.stack(7.199,3.496,9.929)
    f.light(7.088,.099,5.254)


def bank_tree():
    # A windswept crown above the old quay wall. Branches fork towards
    # the water. Keep the full Blender banyan only on the main square.
    rng=random.Random(626)
    def limb(p,v,r,order):
        q=add(p,v)
        tube(bark,p,q,r,7 if order>1 else 5,r*.66,False)
        if order:
            count=3 if order>1 else 4
            for j in range(count):
                a=2*pi*j/count+rng.uniform(-.51,.41)+order
                k=rng.uniform(.26,.63)
                tip=add(mul(v,.56),mul((cos(a),sin(a)+.14,rng.uniform(-.38,.74)),k))
                limb(q,tip,r*.54,order-1)
            return
        # Two spray clusters per tip, bent across the midrib.
        for j in range(11):
            a=2.4*j
            d=(cos(a),sin(a),0)
            e=(-sin(a),cos(a),0)
            o=add(q,mul(v,-rng.uniform(0,.81)))
            r=rng.uniform(.142,.291)
            tip=add(o,add(mul(d,r),(0,0,rng.uniform(-.127,.207))))
            m=add(mul(add(o,tip),.5),(0,0,.051))
            mat=finish(rng.choice(('344f1d','3e5f29','466d28','5a7126','2c4723','6a8938')),-4)
            for sign in (-1,1):
                side=add(m,add(mul(e,sign*r*.273),(0,0,-.031)))
                face(mat,[o,m,tip,side],uv=[(.5,0),(.5,.5),(.5,1),(.5+sign*.5,.5)])
    p=(-39.896,12.571,4.217)
    q=add(p,(.156,.146,.754))
    tube(bark,p,q,.317,10,.215)
    for j in range(6):
        a=2.399*j
        v=(cos(a)*.852,sin(a)*.942+.349,rng.uniform(.671,1.573))
        limb(q,v,.102,3)
        tube(bark,add(p,(.279*cos(a),.509*sin(a),.028)),q,.112,6,.037)


def parapet():
    zone('BankLane')
    # Continuous wrought handrail and a stone coping on the river curve.
    def rim(s,z):
        return at(s,width(s)+.101,z)
    marks=np.linspace(34,50.88,14)
    def lip(s):
        return .334 if s<49 else .087
    for i,s in enumerate(marks):
        a=rim(s,0)
        if i in (0,5,10,13):
            x,y,z=a
            pad(sand,x-.151,x+.151,y-.151,y+.151,z+.039,z+1.049,.026)
            edge(wash,x-.18,x+.18,y-.18,y+.18,z+1.012,z+1.105,.019)
            tube(rail,rim(s,1.098),rim(s,1.165),.122,10,.096)
            tube(glow,rim(s,1.165),rim(s,1.347),.08,12)
            tube(rail,rim(s,1.346),rim(s,1.418),.128,12,.052)
        else:
            tube(rail,rim(s,lip(s)-.031),rim(s,1.031),.04,8)
            tube(rail,rim(s,lip(s)-.013),rim(s,lip(s)+.076),.078,8,.062)
            tube(brass,rim(s,.951),rim(s,.989),.052,8)
        if not i:continue
        t=marks[i-1]
        for m,h,r in ((rail,1.021,.043),(rail,.51,.024),(blue,.886,.023)):
            for p,q in ((t,(s+t)*.5),((s+t)*.5,s)):
                tube(m,rim(p,h),rim(q,h),r,8)
        for u in np.linspace(t,s,6)[1:-1]:
            tube(rail,rim(u,.501),rim(u,.891),.014,6)
        # Ferries are glimpsed through the narrow semi-circular pattern.
        for k in (1,3):
            c=t+(s-t)*(k+.5)/5
            for j in range(12):
                def hoop(j):
                    v=pi*j/6
                    return rim(c+.128*cos(v),.691+.171*sin(v))
                tube(blue,hoop(j),hoop(j+1),.011,5,None,False)

    # Receding roots and overhanging leaves round out the west bank.
    zone('BankWest')
    box(moss,-40.782,-39.54,11.032,14.241,3.795,4.159)
    edge(sand,-40.859,-39.426,10.962,14.327,4.138,4.29)
    bank_tree()
    q=Front(-39.54,11.136,pi/2)
    vines(q,.017,.169,4.313,1.211,23,4)
    creeper(q,.23,.191,4.37,6,551)
    for j in range(6):
        foliage(-39.832,11.233+j*.487,4.243,.41+.24*sin(j*.61))
    for s in (8.1,8.6,9.2,11.4,13,14.9,15.63,17.61,19,19.46,
              22.46,25.41,26.39,27.,28.26,28.76,29.85,32.27,33.57):
        foliage(*at(s,width(s)+.409,.168 if s>14 else .414),
                .625+.322*cos(s*2.11))
    for s in (8,9.2,10.6,13.29,14.97,15.34,17.6,18.2,
              19.7,20.4,24.81,25.76,27.81,30.77,31.37,32.78,33.49,
              34.7,35.03,36.76,37.33,39.31,40.,41.39,43.52,44.,45.18,45.96):
        foliage(*at(s,-width(s)-.483,.515 if s<14 else (.079 if s>39 else .284)),
                .617+.299*cos(s*2.57))
    # Finger palms and red dracaena occur in clumps in shade.
    for s,side in ((12.14,-1),(12.57,-1),(20.21,1),(25.952,1),
                   (28.462,-1),(32.21,-1),(39.715,-1),(45.25,-1)):
        foliage(*at(s,side*(width(s)+.408),.531 if s<14 else .161),
                .659+.22*sin(s),('642e28','8d3523','b76133','793627'))
    # A small stoop at the lower kitchen door, set into the slope.
    edge(stone,-28.78,-26.21,16.748,17.515,-.412,1.125)
    for j in range(3):
        edge(sand,-28.465,-26.531,17.508+j*.285,17.795+j*.285,-.38,1.021-.105*j)
    pot(-28.51,17.202,1.125,.185)
    for x in (-28.712,-26.286):
        tube(rail,(x,17.417,1.104),(x,17.417,1.97),.028,8)
        tube(rail,(x,17.417,1.967),(x,16.824,1.967),.036,8)
    creeper(Front(-26.217,16.764,pi),2.541,.764,4.784,10,91)
    pots=Front(-26,23.801,-pi/2)
    for x in (1.211,1.661,1.991):
        pots.plant(x,.301,6.692,.16)
    vines(pots,.362,.76,7.197,1.291,13,73)

def screens():
    # The yard is a lower storey on a taller plot. A sawtooth of roofs
    # and ventilation blocks breaks up the west and south party walls.
    zone('HillCourt')
    f=Front(-26.19,10.751,-pi/2)
    eaves(f,-.113,4.319,4.933,.631)
    f.B(wash,-.136,4.218,.011,.242,4.748,4.871)
    f.B(jade_tile,.013,4.165,.028,.184,3.43,3.801)
    f.B(sand,.012,4.174,.036,.232,3.762,3.856)
    g=Front(-26.365,6.599,pi/2)
    eaves(g,-.059,4.281,4.92,.672)
    g.B(jade_tile,.013,4.154,.015,.21,2.313,3.726)
    g.B(wash,-.018,4.172,.037,.294,3.686,3.794)
    g.B(rail,.573,3.694,.063,.095,3.91,4.521)
    for i in range(12):
        x=.652+i*.266
        g.B(wash,x-.028,x+.028,.054,.137,3.898,4.519)
        for t in (-1,1):
            g.pipe(sand,x,.119,4.204,x+.127,.119,4.204+t*.241,.021)
            g.pipe(sand,x+.256,.119,4.204,x+.127,.119,4.204+t*.241,.021)
    vines(g,.311,.691,4.971,.827,14,65)
    g.B(old,1.374,1.522,.025,.321,2.091,4.815)
    g.B(old,3.794,3.922,.025,.321,2.01,4.825)
    g.light(3.822,.282,4.031)
    # Distinctive return above the wash room, seen through the bend.
    f=Front(-25.942,14.54,-pi/2)
    for x in (1.034,2.743):
        f.window(x,1.363,6.067,1.711,2,old,wash)
        f.window(x,1.37,8.673,1.591,2,blue,wash)
    f.B(sand,-.06,3.834,.018,.256,10.231,10.647)
    f.B(sand,.024,3.693,.035,.222,5.499,5.733)
    f=Front(-25.942,10.818)
    f.B(jade_tile,.012,4.687,.004,.071,3.123,4.768)
    for x in (1.221,3.449):
        f.window(x,1.618,5.903,1.837,3,old,wash)
        f.window(x,1.374,8.521,1.588,2,blue,wash)
    balcony(f,.166,4.214,5.558)
    f.B(sand,-.117,4.772,.048,.354,10.21,10.633)
    blind(f,1.224,2.11,7.981,1.27,.91)
    f.stack(.184,3.73,6.483)
    f.air(3.262,4.967)
    f.B(rail,1.31,3.763,.13,.568,5.564,5.812)
    creeper(f,1.493,.671,6.154,11,471)
    eaves(f,.015,4.617,8.293,.836)
    f=Front(-21.314,10.822,pi/2)
    f.B(moss,.012,3.71,.01,.093,2.817,5.093)
    for z in (5.757,8.49):
        f.window(1.939,2.08,z,1.56,3,old,wash)
    f.awning(.223,3.097,5.329,.796,red)
    f=Front(-33.862,10.779,-pi/2)
    eaves(f,-.078,4.316,5.081,.503)
    f.B(sand,-.096,4.198,.007,.142,2.039,3.334)
    vines(f,.037,.538,5.16,1.014,19,691)
    f.B(wash,-.051,4.181,.011,.171,3.245,3.391)
    f=Front(-33.662,6.589)
    for a,b in ((-.205,2.127),(4.571,7.363)):
        f.B(wash,a,b,-.281,.092,3.569,3.648)
    # Small masonry cap over the pair of letterboxes.
    f.B(sand,1.111,1.911,.011,.191,3.608,3.683)
    vines(f,5.393,.102,3.796,.89,13,701)
    for x in (5.734,6.074,6.51):
        f.plant(x,-.152,3.651,.15)
    zone('BankWest')
    # The narrow edge of the stepped house is visible above the awning.
    side=Front(-24.768,2.633,-pi/2)
    side.B(sand,.017,5.026,.01,.273,9.808,10.324)
    side.stack(.231,3.254,6.72)
    for x in (1.116,3.354):
        side.window(x,1.303,7.262,1.863,2,old,wash)
    side=Front(-35.257,-3.231,pi/2)
    side.B(sand,.033,4.584,.015,.331,11.687,12.165)
    side.window(3.127,1.781,9.489,1.597,3,old,wash)
    # Utility wires seen above the path, draped rather than ruler straight.
    for a,b in [((-17.261,8.426,7.082),(-21.31,11.496,7.497)),
                ((-23.744,2.831,7.972),(-26.082,10.523,7.563)),
                ((-32.865,.956,7.662),(-33.841,10.488,7.186)),
                ((-34.754,1.059,6.648),(-39.659,9.102,6.421)),
                ((-33.789,11.214,6.361),(-39.642,9.592,6.38))]:
        for k in range(2):
            def sag(t):
                return add(add(mul(a,1-t),mul(b,t)),(0,.036*k,-k*.09-(.39+.154*k)*sin(t*pi)))
            for j in range(9):
                tube(ink,sag(j/9),sag((j+1)/9),.014,5,None,False)


def dress(data):
    random.seed(514)
    courtyard(data)
    banks(data)
    passage()
    parapet()
    screens()
