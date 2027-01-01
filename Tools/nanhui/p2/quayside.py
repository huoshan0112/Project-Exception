"""Street furniture at the quay and beneath the arcades. Distances in metres."""
from street import *

def bicycle(f,x,h,paint,basket=True):
    def rod(a,b,r=.015,m=paint):
        f.pipe(m,x+a[0],a[1],h+a[2],x+b[0],b[1],h+b[2],r)
    def arc(cx,d,cz,r,start,end,n,radius,mat):
        def point(a):return cx+r*cos(a),d,cz+r*sin(a)
        for i in range(n):
            rod(point(start+(end-start)*i/n),point(start+(end-start)*(i+1)/n),radius,mat)
    for i in (-.554,.554):
        arc(i,0,.336,.313,0,2*pi,32,.024,"272525")
        arc(i,0,.336,.289,0,2*pi,32,.009,zinc)
        arc(i,0,.336,.357,.32 if i<0 else 1.041,pi-.22 if i>0 else pi+.21,18,.019,steel)
        rod((i,-.07,.336),(i,.07,.336),.034,zinc)
        for j in range(16):
            a=2*pi*j/16
            rod((i,(-1)**j*.028,.336),(i+.287*cos(a),0,.336+.287*sin(a)),.0047,"838679")
    post=(-.17,0,.794)
    crank=(-.026,0,.315)
    stem=(.344,0,.849)
    for d in (-.041,.041):
        rod((-.554,d,.336),post,.013)
        rod((-.554,d,.336),crank,.013)
        rod((.554,d,.336),(.413,0,.673),.016)
    rod(crank,post,.029)
    rod(crank,(.427,0,.701),.028)
    rod((-.132,0,.623),(.166,0,.601),.023)
    rod((.166,0,.601),stem,.023)
    rod((.436,0,.645),stem,.035)
    rod(stem,(.31,0,1.026),.019,zinc)
    rod((.31,0,1.026),(.31,0,1.078),.029)
    rod(post,(-.199,0,.924),.024,zinc)
    f.B(teak,x-.329,x-.091,-.088,.088,h+.904,h+.963)
    for d in (-1,1):
        rod((.31,0,1.055),(.31,.177*d,1.102),.015,zinc)
        rod((.31,.177*d,1.102),(.159,.259*d,1.1),.021,teak)
        rod((-.026,.058*d,.315),(-.026,.058*d,.315+.131*d),.013,zinc)
        rod((-.026,.058*d,.315+.131*d),(-.026,.147*d,.315+.131*d),.023,ink)
    arc(-.026,.054,.315,.097,0,2*pi,19,.011,zinc)
    rod((-.554,.054,.352),(-.026,.054,.412),.014,steel)
    rod((-.554,.054,.314),(-.026,.054,.22),.011,steel)
    rod((-.185,.029,.306),(-.308,.149,0),.013,ink)
    if basket:
        f.B(ink,x+.442,x+.772,-.164,.164,h+.731,h+.754)
        for i in range(8):
            u=.444+i*.047
            for d in (-.16,.16):
                rod((u,d,.752),(u+.02,d*1.099,.967),.006,ink)
            rod((.451,.04*i-.14,.752),(.47,.04*i-.14,.964),.005,ink)
        for z in (.84,.966):
            f.B(ink,x+.449,x+.803,-.178,-.165,h+z,h+z+.013)
            f.B(ink,x+.449,x+.803,.165,.178,h+z,h+z+.013)
            f.B(ink,x+.781,x+.805,-.179,.179,h+z,h+z+.014)
    f.B(None,x-.856,x+.864,-.13,.13,h+.021,h+.971,True)

def port():
    zone("Promenade")
    # Boat and wayfinding arrow on a deep blue blade at the stair foot.
    pad("173f66",5.783,6.346,16.982,17.187,0,2.077,.043,True)
    g=Front(6.346,17.187,pi)
    for v in [1.023,1.821]:g.B(brass,.02,.534,.021,.028,v,v+.018)
    for a,b,c,d in ((.109,1.473,.453,1.473),(.109,1.473,.163,1.374),
                    (.453,1.473,.39,1.374),(.173,1.48,.173,1.595),(.397,1.48,.397,1.595),
                    (.173,1.595,.397,1.595),(.286,1.596,.286,1.69),(.093,1.314,.478,1.314),
                    (.116,.755,.436,.755),(.116,.755,.234,.895),(.116,.755,.234,.626)):
        g.pipe(cream,a,.023,b,c,.023,d,.012)
    g.B(steel,.003,.561,.002,.097,.01,.107)
    bicycle(Front(0,19.523,pi),-13.915,.007,finish("267e92",-2))
    # Bench facing the river, outside the j/k test lines and all queue lanes.
    for x in (-7.633,-6.03):
        pad(stone,x,x+.177,21.438,22.03,0,.408,.028,True)
        tube(steel,(x+.083,21.519,.351),(x+.083,21.401,.913),.042)
    for j in range(5):
        y=21.544+j*.103
        edge(wood,-7.794,-5.62,y,y+.096,.403,.481)
    for j in range(4):
        y=21.493-.026*j
        edge(wood,-7.788,-5.617,y,y+.075,.519+.107*j,.618+.107*j)
    clip(-7.792,-5.617,21.415,22.051,0,.758)
    # Flush bands on the wall follow the rake of the exterior stair.
    for j in range(5):
        y=11.31+j*1.099
        h=3.36-.56*(y-10.85)
        box(steel,10.302,10.36,y,y+.29,h+.428,h+.563)
        box(shine,10.291,10.302,y+.026,y+.271,h+.452,h+.507)
    for y in np.arange(11.1,16.94,.816):
        box(stone,10.351,10.361,y,y+.011,0,3.575)
    for x in (12.94,13.34,13.74,14.14):
        edge(teak,x,x+.328,18.821,19.284,.401,.461)
    clip(12.933,14.484,18.835,19.295,0,.446)
    for x in (13.069,14.23):pad(stone,x,x+.11,18.85,19.24,0,.402,.017)
    # Raised clock collar, ledge and bronze rim, visible from the floating jetty.
    for z,r in ((13.615,.068),(13.776,.035)):
        pad(limestone,10.393,13.019,16.79,18.735,z,z+.112,r)
    pad(brass,10.451,12.991,16.813,18.681,13.724,13.779,.055)
    for x in (10.55,12.873):tube(brass,(x,18.69,.58),(x,18.69,13.627),.023)
    # Exterior mullion returns and the lower guard inside the projecting hall.
    for j in range(15):
        x=13.137+.559*j
        box(steel,x,x+.038,18.141,18.218,3.841,5.159)
        if j%3==0:pot(x,17.887,3.87,.218)
    for h in (4.02,5.109):box(brass,12.983,21.362,18.16,18.212,h,h+.061)
    for x in (13.921,16.576,19.119,21.051):
        tube(zinc,(x,17.615,9.27),(x,17.615,7.18),.013)
        tube(brass,(x,17.615,7.029),(x,17.615,7.24),.121,14,.053)
        tube(shine,(x,17.615,6.979),(x,17.615,7.031),.095,12)

def arcade_side():
    zone("Cycles")
    bicycle(Front(-4.176,0,pi/2),-18.57,H,finish("218a84",-2))
    bicycle(Front(-4.166,0,pi/2),-4.162,H,finish("a86036",-2),False)
    # Narrow planters remain on the curb side of the columns.
    for y in (-16.33,-12.74,-9.5,-2.84):
        pad(stone,-4.495,-3.919,y-.248,y+.248,H,H+.54,.038,True)
        pad("433830",-4.453,-3.961,y-.209,y+.209,H+.54,H+.554,.032)
        foliage(-4.183,y,H+.535,.716)
