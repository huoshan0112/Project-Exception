"""Street elevation of the tea house, in metres. Run in Blender 4.5.

The three existing upstairs windows belong to JiangwanTea. Never put a
backplane in front of them. The return wings close the former shared roof.
"""
from pathlib import Path
import sys
import math
from math import cos, sin, pi
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jiangwan_ferry as g

g.ZONE='Row'
box,bar,edge=g.box,g.bar,g.edge
alternate='--loggia' in sys.argv
# sRGB albedo, roughness. Red brick apartment, plaster shop and tiled
# stair landing share a single baked vertex-colour draw, including trim.
paint={
    'Lime':('d8c7a6',.79),'Stone':('a99a83',.74),'Light':('ece0c7',.72),
    'Ochre':('d1a262',.76),'Shadow':('5c473a',.84),'Pine':('563428',.44),
    'Red':('84402d',.51),'Wood':('936042',.56),'Ink':('202626',.57),
    'Iron':('374a44',.33),'Copper':('ae864a',.33),'Roof':('665852',.81),
    'Glass':('374349',.22),'Shade':('253337',.32),'Curtain':('b2a58c',.81),
    'Apron':('304d45',.49),'Blue':('526f77',.56),'Tile':('92a8a3',.655),
    'Brick':('895749',.89),'Salt':('b67556',.78),'Flue':('836353',.74),
    'Linen':('d8cbab',.8),'Cloth':('727e98',.85),'Tin':('748683',.62),
    'Bottle':('315648',.655),
    # Keep enamel clear of the .655 mosaic band in JiangwanHouse.
    'Marine':('466658',.39),'Verdigris':('618174',.47),'Zinc':('95aaa4',.38),
    'Plant':('556432',.76),'Young':('83813b',.73)
}

def trim(col,x0,x1,front,z,h=.08,back=-2.021):
    box(col,x0,x1,front,back,z,z+h)

def prism(col,p,y0,y1):
    # Outline counter-clockwise in the XZ elevation.
    n=len(p)
    verts=[(x,y,z) for y in (y0,y1) for x,z in p]
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend((j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n))
    g.put('Row_'+col,verts,faces)

def arch(x,base,rise,r,depth):
    # Full depth soffit with stepped stone rebates and a raised key.
    def point(i,extra):
        a=i*pi/24
        return (x+(r+extra)*cos(a),base+(rise+extra)*sin(a))
    for i in range(24):
        a,b=point(i,0),point(i+1,0)
        prism('Ochre' if i in (11,12) else 'Lime',
              [a,(a[0],6.74),(b[0],6.74),b],depth,-2.043)
        for m,t,d,w in [('Light',0,.049,.082),('Stone',.082,.026,.036),('Light',.118,.032,.032)]:
            prism(m,[point(i,t),point(i,t+w),point(i+1,t+w),point(i+1,t)],depth-d,depth+.005)
    prism('Light',[(x-.067,base+rise-.027),(x+.067,base+rise-.027),
                   (x+.104,6.688),(x-.104,6.688)],depth-.078,depth-.032)
    for j in range(1,8):
        a=j*pi/8
        bar('Pine',(x,depth+.056,base),(x+r*.994*cos(a),depth+.056,base+rise*.99*sin(a)),.013,6)
    trim('Wood',x-r,x+r,depth+.004,base-.034,.052,depth+.099)

def shutter(x,y,s,w,h=1.20):
    # Projecting timber shutters, not a texture on the glass.
    for d in (0,w-.048):
        box('Pine',x+d,x+d+.048,y-.03,y+.027,4.742,4.742+h)
    for z in (4.742,4.742+h-.064):
        box('Wood',x,x+w,y-.032,y+.03,z,z+.064)
    for j in range(13):
        z=4.804+j*(h-.127)/13
        box('Red' if j%5 else 'Wood',x+.046,x+w-.046,y-.041,y+.019,z,z+.053)
    for z in (4.847,5.743):
        bar('Copper',(x+s*w,y-.041,z),(x+s*w,y-.041,z+.095),.018,7)

def apron(x0,x1,depth,z):
    # Projecting slab with drip, end stays and a continuous handrail.
    for m,out,h,t in [('Stone',.011,-.143,.087),('Light',.041,-.058,.055),('Flue',-.008,-.003,.024)]:
        trim(m,x0,x1,depth-out,z+h,t)
    # The slab cantilevers over a later sign (top 4.68 m). Mount
    # straps above the slab at either wall return, clear of the lettering.
    for x in (x0,x1):
        trim('Iron',x-.032,x+.032,-2.129,z+.022,.698)
        bar('Iron',(x,-2.102,z+.693),(x,depth+.022,z+.039),.021,6)
    for u in (.063,.19,.623,.726):
        bar('Iron' if u<.7 else 'Wood',(x0,depth,z+u),(x1,depth,z+u),.017 if u<.7 else .026,8)
        for x in (x0,x1):
            bar('Iron',(x,depth,z+u),(x,-2.046,z+u),.017)
    for x in (x0,x1):
        for j in range(5):
            y=depth+(-2.13-depth)*j/4
            bar('Iron',(x,y,z),(x,y,z+.725),.018,6)
    n=24 if x1-x0>4 else 8
    for j in range(n):
        w=(x1-x0)/n
        x=x0+w*(j+.5)
        bar('Iron',(x,depth,z),(x,depth,z+.72),.013,5)
        for side in (-1,1):
            p=(x,depth,z+.189)
            for k in range(1,7):
                q=(x+side*w*.426*sin(pi*k/6),depth,z+.19+.43*k/6)
                bar('Iron',p,q,.009,4)
                p=q
        if j%3==0:bar('Copper',(x,depth,z+.363),(x,depth,z+.456),.026,7)

def planter(x,y,z,r,seed):
    # Three terracotta pots belonging to the room. Each folded blade
    # springs from the soil and bends outwards under its own weight.
    bar('Red',(x,y,z),(x,y,z+r*1.43),r,12)
    bar('Salt',(x,y,z+r*1.28),(x,y,z+r*1.56),r*1.12,12)
    bar('Shadow',(x,y,z+r*1.5),(x,y,z+r*1.58),r*.94,12)
    for j in range(17):
        a=2.4*j+seed
        d=Vector((cos(a),sin(a),0))
        n=Vector((-sin(a),cos(a),0))*r*.294
        stem=Vector((x,y,z+1.55*r))+d*r*.21
        span=r*(.91+j*.113)
        high=Vector((0,0,r*(3.4-.143*j+.71*cos(j*3.28))))
        bend=stem+high+d*(span*.66)
        tip=bend+d*span*.63+Vector((0,0,r*(.931-j*.127)))
        pts=[stem,bend-n,bend+Vector((0,0,r*.193)),bend+n,tip]
        faces=[(0,1,2),(2,1,4),(0,2,3),(2,4,3)]
        colour='Row_Young' if j%4==0 else 'Row_Plant'
        g.put(colour,pts,faces)
        g.put(colour,[p-Vector((0,0,.001)) for p in pts],[f[::-1] for f in faces])

def shop():
    depth=-2.39 if alternate else -2.278
    for x in (-2,0,2):
        arch(x,5.917,.439,.814,depth)
        trim('Light',x-.862,x+.862,depth-.047,4.687,.066)
        for s in (-1,1):
            p=x+s*.888
            trim('Stone',p-.083,p+.083,depth+.015,4.743,1.174)
            for z in (4.759,5.843):
                trim('Light',p-.103,p+.103,depth-.041,z,.091)
            if x==0 or (alternate and x<0):continue
            shutter(x-.805 if s<0 else x+.475,depth+.082,0 if s<0 else 1,.33)
    for s in (-1,1):
        x=3.436*s
        trim('Lime',x-.474,x+.474,depth,4.687,2.077)
        for j in range(6):
            trim('Stone',x-.456,x+.456,depth-.014,4.921+.271*j,.013)
        for k in (-1,1):
            p=x+.318*k
            trim('Light',p-.052,p+.052,depth-.061,4.691,1.979)
        for z in (4.733,6.378,6.531):
            trim('Light',x-.48,x+.48,depth-.086,z,.083)
    if alternate:
        apron(-3.0,3.0,-3.036,4.846)
    else:
        apron(-2.876,-1.132,-2.884,4.846)
        apron(1.132,2.876,-2.884,4.846)
    planter(-2.626,-2.613,4.87,.158,.7)
    planter(-2.303,-2.63,4.87,.117,2.3)
    planter(1.424,-2.613,4.87,.129,1.2)
    for m,y,z,h in [('Stone',-.065,6.637,.079),('Lime',-.107,6.716,.121),
                    ('Shadow',-.114,6.837,.043),('Light',-.176,6.88,.097)]:
        trim(m,-3.982,3.982,depth+y,z,h)
    for k in range(29):
        x=(k-14)*.268
        trim('Light',x-.055,x+.055,depth-.113,6.708,.164)
    # A set-back storey closes the real ceiling above the ring corridor.
    box('Lime',-3.956,3.956,-1.824,2.258,6.817,7.786)
    box('Stone',-3.968,3.968,-2.185,-1.722,6.928,7.226)
    for j in range(-8,9):
        x=.436*j
        for s in (-1,1):
            bar('Light',(x,-2.157,7.201),(x+.205*s,-2.157,7.478),.043,6)
    trim('Light',-3.979,3.979,-2.224,7.459,.106,-1.764)
    # Shaped parapet, raised centre held by four rendered piers.
    for x in (-3.785,-1.228,1.228,3.785):
        trim('Lime',x-.148,x+.148,-2.287,6.944,.838,-1.792)
        trim('Light',x-.195,x+.195,-2.328,7.721,.093,-1.766)
    for j in range(22):
        def profile(k):
            u=(k-11)/11
            return u*1.184,7.749+.531*(1-u*u)**2
        a,h=profile(j)
        b,k=profile(j+1)
        for m,y,off in [('Lime',-2.311,0),('Light',-2.389,.076)]:
            lo,other=(7.077,7.077) if off==0 else (h-.007,k-.007)
            prism(m,[(a,lo),(b,other),(b,k+off),(a,h+off)],y,-2.177)
    for j in range(8):
        a=j*pi/4
        bar('Stone',(0,-2.334,7.697),(.245*cos(a),-2.334,7.697+.233*sin(a)),.032,7)
    bar('Ochre',(0,-2.371,7.697),(0,-2.303,7.697),.088,12)

def dwelling(x,y,base,w,h,finish,curtain):
    # A dark return, deep sill, net curtain and individually repaired sashes.
    trim('Shadow',x-w,x+w,y-.024,base,h,y+.01)
    for j in range(3):
        a=x-w+(j*2*w/3)
        trim(('Shade','Glass','Curtain' if curtain else 'Shade')[j],
             a,a+2*w/3,y-.055,base+.081,h-.162,y-.017)
        trim(finish,a-.021,a+.024,y-.098,base,h,y-.049)
    trim(finish,x+w-.021,x+w+.025,y-.098,base,h,y-.05)
    for z in (base,base+.72*h,base+h-.056):
        trim(finish,x-w-.025,x+w+.025,y-.102,z,.061,y-.044)
    trim('Light',x-w-.091,x+w+.092,y-.228,base-.073,.083,y+.03)
    trim('Stone',x-w-.067,x+w+.067,y-.194,base+h,.091,y+.03)

def service():
    # Later additions recede behind the original shop, leaving the arch
    # visible from eye level. The two flank tenancies have separate eaves.
    off=.77 if alternate else -.042
    box('Flue',-3.875,1.72,off,4.581,7.736,10.076)
    box('Stone',-3.986,1.89,off-.26,4.68,10.076,10.216)
    for x in (-2.645,-.108):
        dwelling(x,off,8.286,.796,1.491,'Pine',x<0)
    # Sun-bleached clay tiles run down the slope to a continuous gutter.
    for x in (-3.723,-1.68,.16,1.63):
        bar('Pine',(x,off,9.55),(x,off-.904,9.911),.034)
    for j in range(35):
        x=-3.984+.171*j
        g.loft('Roof' if j%5 else 'Flue',[(x,off-1.018),(x+.17,off-1.018),
                (x+.17,off),(x,off)],9.936,[10.012,10.012,10.208,10.208])
        bar('Salt',(x,off-1.028,10.014),(x,off,10.216),.038,6)
    bar('Tin',(-4.04,off-1.041,9.947),(2.01,off-1.041,9.947),.065)
    # Roof laundry on steel supports, a ribbed tank on a raised stand.
    for x in (2.324,3.684):
        for y in (.253,1.36):
            bar('Iron',(x,y,7.771),(x,y,8.38),.043)
            bar('Iron',(x,y,7.78),(6.008-x,y,8.357),.022)
    box('Iron',2.317,3.7,.167,1.486,8.32,8.398)
    bar('Tin',(3,.814,8.394),(3,.814,9.767),.645,20)
    for z in (8.416,8.759,9.031,9.374,9.733):
        bar('Iron',(3,.814,z),(3,.814,z+.03),.656,20)
    bar('Tin',(3,.814,9.742),(3,.814,9.839),.354,16)
    for x in (1.486,3.825):
        bar('Iron',(x,-1.269,7.673),(x,-1.269,9.178),.025)
    bar('Wood',(1.407,-1.269,9.17),(3.909,-1.269,9.17),.024)
    for j,m in enumerate(('Linen','Cloth','Light')):
        l=1.65+.642*j
        for k in range(9):
            a=l+.057*k
            b=a+.057
            y=-1.269+.041*sin(k*1.86)
            d=-1.269+.041*sin((k+1)*1.86)
            edge(m,(a,y),(b,d),.024,8.238+.145*j+.024*cos(k),9.177)
    # Left tenant. Brick stairwell has staggered landings.
    box('Brick',-6.33,-3.986,-2.077,2.207,4.077,11.786)
    for j,z in enumerate((4.891,7.097,9.498)):
        x=-5.34+.412*(j%2)
        dwelling(x,-2.077,z,.579,1.344,'Iron',j==1)
        for k in range(7):
            p=x-.55+.184*k
            bar('Ink',(p,-2.236,z),(p,-2.236,z+1.392),.013,5)
        trim('Stone',-6.338,-3.978,-2.198,z-.234,.112)
    trim('Stone',-6.342,-3.962,-2.274,11.57,.292)
    trim('Lime',-6.347,-3.943,-2.297,11.824,.107)
    # Opposite tenant. Blue mosaic casing, closed balcony and a mesh cage.
    box('Tile',3.976,6.331,-2.084,2.148,4.074,8.716)
    for j,z in enumerate((4.873,6.978)):
        dwelling(5.179,-2.084,z,.837,1.347,'Blue',j==0)
        trim('Blue',4.108,6.269,-2.459,z-.313,.27)
        for k in range(12):
            u=4.355+k*.149
            bar('Iron',(u,-2.407,z-.074),(u,-2.407,z+1.479),.011,5)
        for h in (z+.39,z+.97):
            bar('Iron',(4.302,-2.407,h),(6.054,-2.407,h),.014)
        trim('Tin',4.152,6.24,-2.662,z+1.47,.072)
    box('Stone',3.951,6.35,-2.371,2.212,8.715,8.881)
    for x,h in [(-6.188,11.681),(-3.985,7.567),(3.985,7.672),(6.183,8.453)]:
        bar('Tin',(x,-2.437,3.876),(x,-2.437,h),.041,8)
        for z in (3.876,h):
            bar('Tin',(x,-2.437,z),(x,-2.042,z),.041,8)
        for j in range(int((h-3.92)/1.41)):
            z=4.19+j*1.41
            bar('Iron',(x,-2.437,z),(x,-2.437,z+.066),.059)
            bar('Iron',(x,-2.437,z),(x,-2.043,z),.024)

def alley():
    # Continuous ring beam underneath both independent additions. The
    # original side passages and their roller shutters stay at ground level.
    for a,b in ((-6.34,-3.978),(3.978,6.34)):
        box('Stone',a,b,-2.106,2.242,3.948,4.089)
        box('Lime',a,b,-2.184,2.255,4.038,4.115)
    # North-facing landing windows at the rear of the brick stairwell.
    for x,z in [(-5.167,5.324),(-5.167,8.473)]:
        box('Shadow',x-.611,x+.611,2.196,2.244,z,z+1.45)
        for k in range(3):
            box('Glass' if k!=1 else 'Shade',x-.55+k*.371,x-.189+k*.371,2.244,2.262,z+.05,z+1.397)
        for k in range(9):
            h=z+.147+k*.146
            bar('Blue',(x-.573,2.284,h),(x+.573,2.284,h),.026,6)
        box('Stone',x-.677,x+.677,2.181,2.416,z-.085,z+.012)
        for u in (x-.586,x+.586):
            box('Iron',u-.028,u+.028,2.233,2.309,z,z+1.433)
    # Close the unlit crack along the service strip. The adjacent street
    # block was built from the other direction, down to street level.
    box('Roof',-19.33,-6.301,2.479,2.578,-.081,.293)
    box('Stone',-19.33,-6.301,2.508,2.597,.284,.321)
    # Foul and storm water pipes have separate runs and iron clips.
    def stack(x,y,sign,bottom,top,metal):
        p=y+sign*.089
        bar(metal,(x,p,bottom),(x,p,top),.061,10)
        for j in range(int((top-bottom-.24)/1.392)+1):
            h=bottom+.192+j*1.392
            bar('Iron',(x,p,h),(x,p,h+.061),.075,10)
            box('Iron',x-.106,x+.106,min(y,p)-.015,max(y,p)+.015,h+.014,h+.049)
        bar('Ink',(x,p,bottom),(x,p,bottom+.302),.076,10)
        bar('Iron',(x,p,top),(x,y-.026*sign,top+.062),.064,8)
    for x in (-6.495,-10.932,-15.39):
        stack(x,2.52,1,.012,6.122,'Tin')
    # Fixed shelves, vent grilles and conduit behind the three shops.
    # Their high sills leave the wall below free of projections.
    for k,x in enumerate((-8.572,-13.082,-17.592)):
        box('Shadow',x-1.09,x+1.09,2.506,2.542,1.892,2.689)
        for i in range(8):
            z=1.934+.094*i
            box(('Iron','Wood','Tin')[k],x-1.045,x+1.045,2.539,2.621,z,z+.051)
        for u in (x-1.056,x+.02,x+1.056):
            box('Ink',u-.03,u+.03,2.531,2.645,1.863,2.716)
        box('Stone',x-1.15,x+1.15,2.483,2.681,1.822,1.908)
        box('Lime',x-1.229,x+1.229,2.491,2.836,2.708,2.793)
        u=x-1.523
        box('Ink',u-.257,u+.257,2.51,2.58,1.169,1.833)
        box('Blue' if k==1 else 'Tin',u-.232,u+.232,2.576,2.649,1.197,1.812)
        box('Shade',u-.168,u+.168,2.648,2.659,1.543,1.721)
        for m in (-1,1):
            bar('Iron',(u+m*.118,2.586,1.804),(u+m*.118,2.586,3.195),.021)
            bar('Tin',(u+m*.118,2.586,.316),(u+m*.118,2.586,1.19),.024)
        bar('Tin',(x-2.252,2.593,3.197),(x+2.268,2.593,3.197),.031)
    # The tea house has wrought-iron rain hoods and a fired tile dado.
    # All windows exist in the FBX. Keep the lower panes see-through.
    for y,sign,bays,end,ground in [(4.62,-1,4,-4,0),(12.14,1,3,-6.42,.39)]:
        def panel(mat,x0,x1,d0,d1,z0,z1):
            f,b=sorted((y+d0*sign,y+d1*sign))
            box(mat,x0,x1,f,b,z0,z1)
        pitch=(end+16.82)/bays
        panel('Roof',-16.815,end,0,.038,ground-.022,ground+.172)
        panel('Tile',-16.815,end,0,.026,ground+.166,1.044)
        panel('Apron',-16.819,end,0,.049,1.033,1.094)
        panel('Stone',-16.82,end,0,.079,3.756,3.863)
        panel('Light',-16.82,end,0,.084,7.783,7.944)
        for k in range(bays):
            x=-16.82+pitch*(k+.5)
            if k:
                stack(x-pitch/2,y,sign,ground,7.741,'Tin' if k%2 else 'Iron')
            for z in (0,4.06):
                cx=x if z==0 or sign<0 else -16.82+(16.82-5.44)/3*(k+.5)
                panel('Pine',cx-.986,cx+.986,-.02,.112,z+1.077,z+1.155)
                for side in (-1,1):
                    u=cx+side*.925
                    panel('Pine',u-.04,u+.04,-.019,.07,z+1.154,z+3.029)
                    panel('Stone',u-.07,u+.07,0,.092,z+2.868,z+3.038)
                panel('Light',cx-1.014,cx+1.014,-.023,.109,z+2.963,z+3.128)
                # Corbel-supported awnings alternate fabric and metal.
                if z and (k+int(sign>0))%2:continue
                for u in (cx-.838,cx+.838):
                    bar('Iron',(u,y,2.768+z),(u,y+.48*sign,2.995+z),.023,6)
                    bar('Iron',(u,y,3.143+z),(u,y+.583*sign,2.966+z),.023,6)
                y0,y1=sorted((y-.015*sign,y+.567*sign))
                f,b=(3.191,3.018) if sign>0 else (3.018,3.191)
                for j in range(13):
                    a=cx-1.086+j*.167
                    mat=('Apron','Blue','Red','Roof')[k] if j%2==0 or z else 'Linen'
                    prism(mat,[(a,z+2.94),(a+.167,z+2.94),(a+.167,z+3.022),(a,z+3.022)],
                          min(y+sign*.544,y+sign*.576),max(y+sign*.544,y+sign*.576))
                    points=[(a,y0,z+f),(a+.167,y0,z+f),(a+.167,y1,z+b),(a,y1,z+b)]
                    g.put(g.ZONE+'_'+mat,points+[(u,v,h-.025) for u,v,h in points],
                          [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
        stack(-16.571,y,sign,ground,7.745,'Iron')
    # Cap the return above the cantilevered upper passage.
    box('Stone',-16.846,-5.41,12.126,12.245,7.788,7.96)
    # Rear wall and coping match the IceDistrict.Court dimensions. The
    # opening for deliveries, its awning and sign still belong to Unity.
    box('Lime',-4.058,4.058,10.324,10.498,3.923,8.221)
    box('Stone',-4.241,4.241,1.8865,10.8195,8.1335,8.3825)
    box('Light',-4.265,4.265,10.478,10.854,8.339,8.413)
    box('Stone',-3.992,3.992,10.396,10.579,3.848,4.112)
    for x in (-3.717,3.896):
        stack(x,10.499,1,3.72,8.071,'Iron')
        stack(x,10.526,1,.39,3.724,'Iron')
    # Each bracket sits above the CANOPY. The spigot never runs through
    # its underside or the sign. Two bands clasp the brick return above.
    u=-2.892
    box('Tin',u-.295,u+.295,10.449,11.447,3.635,4.184)
    box('Tin',u-.295,u+.295,10.884,11.447,4.184,8.938)
    for z in (3.719,4.15,5.309,6.468,7.815,8.764):
        box('Iron',u-.316,u+.316,10.859,11.473,z,z+.049)
        if 4.1<z<8:
            for s in (-1,1):
                a=u+s*.281
                bar('Iron',(a,10.466,z-.208),(a,10.951,z+.017),.029)
                bar('Iron',(a,10.466,z+.017),(a,10.951,z+.017),.025)
    box('Ink',u-.299,u+.299,10.865,11.467,8.936,9.132)
    box('Tin',u-.417,u+.417,10.792,11.558,9.121,9.175)
    for j in range(3):
        x=-1.515+j*1.955
        box('Shadow',x-.721,x+.721,10.476,10.523,5.359,6.979)
        for k in range(14):
            z=5.39+k*.111
            box('Apron' if j!=1 else 'Pine',x-.685,x+.685,10.513,10.597,z,z+.067)
        for d in (-.706,0,.706):
            box('Wood',x+d-.039,x+d+.039,10.501,10.614,5.341,7.017)
        box('Stone',x-.796,x+.796,10.465,10.778,5.254,5.359)
        box('Light',x-.864,x+.864,10.48,11.03,7.009,7.102)
        for s in (-1,1):
            a=x+s*.614
            bar('Iron',(a,10.492,6.789),(a,10.928,7.017),.027)
    # Tension rods, timber eaves and flashing just above the Unity canopy.
    for x in (-3.329,-1.626,1.139,3.414):
        bar('Iron',(x,10.421,4.437),(x,11.542,3.492),.025)
        box('Iron',x-.064,x+.064,10.48,10.571,4.313,4.547)
    box('Wood',-3.495,3.796,11.596,11.656,3.335,3.471)
    box('Copper',-3.5,3.808,11.599,11.673,3.465,3.51)
    # A slim iron channel along each run of the old lane. Avoid tiny
    # repeated slits at grazing angles. Use paired channels at the outlets.
    for y,z,end in ((4.429,0,-4.078),(12.343,.39,-6.469)):
        box('Roof',-16.82,end,y-.063,y+.063,z-.003,z+.006)
        for d in (-.064,.064):
            box('Tin',-16.82,end,y+d-.009,y+d+.009,z+.003,z+.011)
        for j in range(6):
            x=-16.624+j*1.872
            for k in range(6):
                u=x+k*.039
                box('Iron',u,u+.019,y-.057,y+.057,z+.004,z+.012)
    # A single hinged screen on the return catches light at the bend.
    # The face of the return is at x=-19.34. Keep it clear of the turn.
    box('Pine',-19.372,-19.268,2.886,4.739,.208,2.682)
    for i in range(2):
        y=2.943+i*.887
        box('Apron',-19.275,-19.236,y,y+.842,.235,2.631)
        for j in range(13):
            z=1.27+j*.091
            box('Blue',-19.241,-19.191,y+.058,y+.793,z,z+.064)
        box('Wood',-19.236,-19.197,y+.071,y+.773,.319,1.15)
        bar('Copper',(-19.156,3.717+.199*i,.942),(-19.156,3.717+.199*i,1.22),.022)
        for z in (.948,1.214):
            bar('Copper',(-19.242,3.717+.199*i,z),(-19.155,3.717+.199*i,z),.019)
    box('Stone',-19.366,-18.853,2.792,4.815,2.686,2.794)
    box('Salt',-19.352,-18.831,2.756,4.857,2.79,2.836)


def arcade():
    """Ground floor at the two occupied passages, in the original bays.

    Nothing should enter the centreline of a shutter or obscure the
    side-street name, stone house number or central signboard.
    """
    for sign in (-1,1):
        def panel(m,x,r,y,b,z,h):
            l,u=(x,r) if sign>0 else (-r,-x)
            box(m,l,u,y,b,z,h)

        def rod(m,p,q,r=.014,n=6):
            bar(m,(sign*p[0],*p[1:]),(sign*q[0],*q[1:]),r,n)

        # Ink in the vertex-colour batch, a small set of pen strokes in
        # millimetres. On the opposite wall the writing must face west.
        def paper(material,x,y,h,outline):
            pts=[(sign*x,y-sign*u,h+v) for u,v in outline]
            g.put('Row_'+material,pts,[tuple(range(len(pts)))])

        def stroke(m,x,y,h,u,v,a,b,r):
            t=r/math.hypot(a-u,b-v)
            l,d=(b-v)*t,(u-a)*t
            paper(m,x,y,h,[(u+l,v+d),(a+l,b+d),(a-l,b-d),(u-l,v-d)])

        def number(x,y,h,s,tilt):
            pen={
                '0':[(2,0),(0,2),(0,8),(2,10),(5,10),(7,8),(7,2),(5,0),(2,0)],
                '1':[(0,7),(4,10),(4,0),(7,0)],
                '2':[(0,8),(2,10),(5,10),(7,8),(6,6),(0,0),(7,0)],
                '3':[(0,9),(6,10),(3,5.5),(6,5),(7,2),(5,0),(0,1)],
                '4':[(6,0),(6,10),(0,3),(8,3)],
                '5':[(7,10),(1,10),(0,5),(5,5),(7,3),(6,1),(4,0),(0,1)],
                '8':[(2,5),(0,7),(1,10),(5,10),(7,8),(5,5),(2,5),(0,3),(1,0),(6,0),(7,3),(5,5)],
            }
            for j,ch in enumerate(s):
                points=[]
                for u,v in pen[ch]:
                    a=(u+.13*v-4+(j-(len(s)-1)*.5)*10)*.00245
                    b=(v-5)*.00264+a*tilt
                    points.append((a,b))
                for p,q in zip(points,points[1:]):
                    stroke('Ink',x,y,h,*p,*q,.00182)

        # Original square piers. Wrap the later glazed skirt around three
        # sides and keep its corners clear of the old number plate.
        panel('Bottle',3.298,3.902,-2.166,-1.557,.186,.895)
        panel('Iron',3.281,3.918,-2.176,-1.542,.163,.22)
        panel('Light',3.279,3.921,-2.178,-1.538,.819,.861)
        panel('Stone',3.267,3.929,-2.189,-1.533,1.003,1.039)
        for x in (3.376,3.82):
            panel('Light',x-.018,x+.018,-2.145,-2.101,1.097,2.201)
        # Rebated plaster panel, slim flutes and stepped capital.
        panel('Lime',3.348,3.852,-2.122,-1.591,1.041,2.61)
        panel('Stone',3.36,3.84,-2.151,-1.57,1.051,1.099)
        for i in range(3):
            x=3.509+.091*i
            panel('Stone',x-.014,x+.014,-2.134,-2.126,1.204,2.174)
        for x0,x1,y,h in [(3.314,3.886,-2.161,2.577),(3.288,3.912,-2.177,2.625),
                           (3.239,3.962,-2.223,2.801),(3.199,3.993,-2.256,2.855)]:
            panel('Stone' if h<2.625 else 'Light',x0,x1,y,-1.574,h,h+.052)
        # Flat plaster fan above the arch spring. The old green bead and
        # brass fillet remain visible on the inner edge of the arch.
        for k in range(18):
            def archpt(t,offset):
                return sign*(3.4+offset*.65)*sin(t),2.8+(.85+offset)*cos(t)
            a=(.421+k*.578/18)*pi/2
            b=(.421+(k+1)*.578/18)*pi/2
            for m,t,w,y in [('Stone',.091,.036,-2.105),('Light',.127,.059,-2.124)]:
                vs=[archpt(a,t),archpt(b,t),archpt(b,t+w),archpt(a,t+w)]
                prism(m,vs if sign>0 else vs[::-1],y,-2.062)
        # Porcelain return above a low granite kick, thin square glazed
        # mosaics and service wall. The finish turns INTO the side lane.
        toe='Bottle' if sign>0 else 'Tile'
        panel('Stone',5.882,6.318,-2.488,.368,-.011,.187)
        panel(toe,5.895,6.314,-2.493,.368,.187,1.027)
        panel('Light',5.874,6.319,-2.504,.366,.971,1.012)
        panel('Stone',5.872,6.32,-2.509,.373,1.024,1.085)
        panel('Lime',5.889,6.318,-2.492,.363,1.081,3.14)
        panel('Stone',5.852,6.335,-2.526,.363,3.069,3.184)
        # Stop short of the roller shutter guides and of the shop plaque.
        for x in (5.946,6.256):
            panel('Light',x-.022,x+.022,-2.517,-2.486,1.109,3.06)
        panel('Pine',5.925,6.277,-2.534,-2.506,2.663,2.782)
        for h in (1.286,1.974,2.644):
            panel('Stone',5.882,5.902,-2.475,.353,h,h+.013)
        # A wrought rail carrying the rolled door. Rust is confined to
        # the bearings and ends, not randomly painted across the plaster.
        panel('Iron',4.085,5.868,-2.253,-2.209,2.46,2.49)
        for x in (4.139,5.801):
            panel('Tin',x-.046,x+.046,-2.262,-2.209,2.441,2.538)
            rod('Copper',(x,-2.275,2.484),(x,-2.253,2.484),.019)
        # Supply runs meet the pipe on the projecting upper tenant.
        x=6.181
        rod('Tin',(x,-2.587,.372),(x,-2.587,3.712),.034,8)
        rod('Tin',(x,-2.587,3.697),(x,-2.437,3.902),.034,8)
        rod('Tin',(x,-2.586,.395),(x,-2.519,.214),.034,8)
        for z in (.582,1.366,2.23,2.905,3.651):
            rod('Iron',(x,-2.587,z),(x,-2.587,z+.048),.046,8)
            panel('Iron',x-.065,x+.066,-2.595,-2.479,z+.016,z+.033)
        # Both holes in the party walls remain usable. New hardware and
        # woodwork sit back from the original 1.6 m clear route.
        for y in (-1.476,-.508):
            panel('Wood',5.819,5.917,y-.03,y+.03,1.11,2.356)
        panel('Pine',5.809,5.904,-1.579,-.423,1.142,2.304)
        if sign>0:
            # A photographer's order window. Prints are mounted vertically
            # with cream corners. A sliding tray passes envelopes below.
            panel('Ink',5.781,5.821,-1.519,-.484,1.216,2.233)
            for index in range(3):
                y=-1.453+index*.314
                h=1.463+.04*(index%2)
                panel('Linen',5.766,5.79,y,y+.263,h,h+.345)
                # Three photographs share the studio's existing atlas.
                # The mounts and metal pin heads are part of this mesh.
                for t in (y+.018,y+.236):
                    rod('Copper',(5.739,t,h+.327),(5.77,t,h+.327),.008)
            for j in range(5):
                y=-1.499+j*.197
                x=(5.714,5.706,5.714,5.658,5.712)[j]
                panel('Wood' if j!=1 else 'Pine',x,5.809,y,y+.185,1.239,1.393)
                panel('Shadow',x-.004,x+.002,y+.038,y+.145,1.304,1.367)
                panel('Linen',x-.007,x-.003,y+.045,y+.139,1.31,1.36)
                number(x-.01,y+.092,1.335,str(15-j),.06*sin(j))
                for u in (.061,.124):
                    rod('Copper',(x-.019,y+u,1.278),(x,y+u,1.278),.006)
                rod('Copper',(x-.019,y+.056,1.278),(x-.019,y+.13,1.278),.004)
            panel('Pine',5.73,5.805,-1.561,-.449,1.409,1.441)
            for i in range(4):
                y=-1.48+i*.247
                panel('Wood',5.77,5.801,y,y+.223,1.928,2.153)
                for j in range(3):
                    a=y+.018+.066*j
                    if i==1 and j==2:continue
                    h=1.971+.006*cos(i*2+j)
                    panel('Linen' if (i+j)%3 else 'Stone',5.764,5.775,a,a+.047,h,h+.119)
                    paper('Red' if i==2 else 'Ink',5.761,a,h,
                          [(-.044,.092),(-.004,.092),(-.004,.098),(-.044,.098)])
                    for k in range(3):
                        w=.011+.021*abs(sin(i*2-j*5+k))
                        stroke('Shadow',5.761,a,h,-.039,.074-.009*k,w-.039,.074-.009*k,.0016)
            panel('Iron',5.692,5.861,-1.61,-.373,2.291,2.353)
        else:
            # Two generations of letter boxes. Enamel flaps, brass label
            # holders, a missing door and a letter wedged in one slot.
            panel('Iron',5.75,5.816,-1.549,-.454,1.194,2.262)
            for i in range(9):
                y=-1.524+(i%3)*.354
                h=1.223+(i//3)*.337
                m=('Marine','Zinc','Verdigris','Flue','Marine','Tin','Verdigris','Marine','Apron')[i]
                panel('Ink',5.737,5.766,y,y+.328,h,h+.316)
                if i==5:
                    # Retain a pale outline and two old hinge plates.
                    panel('Shadow',5.731,5.739,y+.033,y+.293,h+.059,h+.278)
                    panel('Ink',5.727,5.735,y+.038,y+.287,h+.067,h+.27)
                    for a in (.052,.226):
                        panel('Tin',5.706,5.741,y+.005,y+.023,h+a,h+a+.043)
                    continue
                panel(m,5.713,5.749,y+.013,y+.316,h+.012,h+.301)
                panel('Shade',5.704,5.715,y+.047,y+.28,h+.221,h+.256)
                panel('Tin',5.678,5.716,y+.037,y+.291,h+.254,h+.272)
                panel('Copper',5.697,5.714,y+.056,y+.17,h+.083,h+.151)
                panel('Linen',5.692,5.698,y+.067,y+.159,h+.095,h+.139)
                number(5.689,y+.113,h+.117,str(201+100*(i//3)+i%3),.088*cos(i*3))
                rod('Copper',(5.699,y+.262,h+.109),(5.715,y+.262,h+.109),.021,12)
                rod('Tin',(5.696,y+.262,h+.109),(5.7,y+.262,h+.109),.014,10)
                stroke('Ink',5.693,y+.262,h+.109,.0,-.01,.0,.009,.0026)
                for j in (.043,.235):
                    rod('Iron',(5.71,y+.011,h+j),(5.71,y+.011,h+j+.043),.007)
                if i==4:
                    # A letter hanging out from under the lip. Lay both
                    # crease and postal mark on its inclined face.
                    def flap(material,p,offset=0):
                        g.put('Row_'+material,
                              [(-5.707+.63*v+offset,y+.115+u,h+.244-v+.061*u) for u,v in p],
                              [tuple(reversed(range(len(p))))])
                    flap('Light',[(0,0),(.15,0),(.15,.078),(0,.078)])
                    flap('Stone',[(0,0),(.075,.055),(.15,0),(.15,.006),(.075,.059),(0,.006)],.002)
                    flap('Red',[(.097,.046),(.136,.046),(.136,.068),(.097,.068)],.003)
                    flap('Linen',[(.1,.049),(.133,.049),(.133,.065),(.1,.065)],.005)
                    for a in (.105,.113,.121):
                        flap('Red',[(a,.052),(a+.005,.052),(a+.005,.063),(a,.063)],.007)
            panel('Wood',5.687,5.902,-1.59,-.411,2.27,2.331)
            for h in (2.429,2.508):
                rod('Iron',(5.836,-2.053,h),(5.836,.328,h),.019)
                for y in (-1.86,-1.21,-.562,.181):
                    panel('Tin',5.821,5.901,y-.017,y+.017,h-.024,h+.024)

def build(dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dest.mkdir(exist_ok=True,parents=True)
    shop()
    arcade()
    service()
    alley()
    points,faces,labels=[],[],[]
    for group,(verts,polys) in g.parts.items():
        mat=group.split('_',1)[1]
        start=len(points)
        faces.extend([tuple(x+start for x in p) for p in polys])
        points.extend(verts)
        labels.extend([mat]*len(polys))
    tree=BVHTree.FromPolygons(points,faces)
    # Keep the old side routes, including the new letter boxes, clear
    # in the rendered geometry as well as in the collision model.
    for sign in (-1,1):
        for x in (4.253,4.581,4.966,5.249,5.562):
            for h in (.12,1.107,1.625,2.09):
                start=Vector((sign*x,-2.713,h))
                assert tree.ray_cast(start,Vector((0,1,0)),3.123)[0] is None,(start,h)
    print('Arcade clearance',40)
    # No roof bracket, planter or riser may strike the existing shop fascia.
    fascia=BVHTree.FromPolygons([(x,y,z) for z in (3.638,4.682)
            for y in (-2.295,-2.033) for x in (-3.917,3.917)],
            [(0,1,3,2),(4,5,7,6),(0,4,5,1),(2,6,7,3),(0,4,6,2),(1,5,7,3)])
    clashes=tree.overlap(fascia)
    assert not clashes,[(labels[j],points[faces[j][0]]) for j,k in clashes[:5]]
    # Both old French-window side bays and the middle one must see out.
    for x in (-2,0,2):
        for z in (5.1,5.67,5.841):
            hit=tree.ray_cast(Vector((x,-1.71,z)),Vector((0,-1,0)),1.65)
            assert hit[0] is None,(x,z,hit)
    # Window axes and shutter clearances on both alleys, and both bearing seats.
    for y,s,n,end in [(4.62,-1,4,-4),(12.14,1,3,-6.42)]:
        for j in range(n):
            for z in (0,4.06):
                b=-5.44 if z and s>0 else end
                x=-16.82+(j+.5)*(b+16.82)/n
                for dx in (-.64,-.23,.23,.64):
                    for h in (1.44,2.276):
                        start=Vector((x+dx,y-s*.12,z+h))
                        assert tree.ray_cast(start,Vector((0,s,0)),.85)[0] is None,(start,s)
    for s in (-1,1):
        for x in (4.071,4.327,5.595,6.181):
            for z in (3.985,4.026,4.071):
                assert tree.ray_cast(Vector((x*s,-2.404,z)),Vector((0,1,0)),.465)[0] is not None
    # Check the Unity hatch, delivery sign and the top of the canopy.
    for x in (1.533,1.83,2.17,2.51,2.85,3.19,3.487):
        for z in (.72,1.386,2.227,2.713,2.895,3.05,3.216):
            assert tree.ray_cast(Vector((x,11.96,z)),Vector((0,-1,0)),1.275)[0] is None,(x,z)
    for i in range(36):
        x=-3.46+i*.205
        for y in (10.718,10.938,11.183,11.363):
            assert tree.ray_cast(Vector((x,y,3.274)),Vector((0,0,1)),.255)[0] is None,(x,y)
    mesh=bpy.data.meshes.new('Tea elevation')
    mesh.from_pydata(points,[],faces)
    assert not mesh.validate(verbose=True)
    mesh.update()
    assert min(f.area for f in mesh.polygons)>1e-7
    layer=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER').data
    samples=[]
    for j in range(16):
        a=j*2.399963
        d=(j+.5)/16
        samples.append((cos(a)*math.sqrt(d),sin(a)*math.sqrt(d),math.sqrt(1-d)))
    for face,key in zip(mesh.polygons,labels):
        hexcode,finish=paint[key]
        col=[(int(hexcode[j:j+2],16)/255)**2.2 for j in (0,2,4)]
        normal=face.normal
        a=normal.orthogonal().normalized()
        b=normal.cross(a)
        rays=[a*x+b*y+normal*z for x,y,z in samples]
        for idx in face.loop_indices:
            p=mesh.vertices[mesh.loops[idx].vertex_index].co.lerp(face.center,.031)+normal*.0016
            over=0
            for ray in rays:
                gap=tree.ray_cast(p,ray,.462)[3]
                if gap is not None:over+=1-gap/.462
            occ=max(.248,1-.91*over/len(rays))
            layer[idx].color=tuple(c*occ for c in col)+(finish,)
    obj=bpy.data.objects.new('House_Street',mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/'JiangwanHouse.blend'))
    bpy.ops.export_scene.fbx(filepath=str(dest/'JiangwanHouse.fbx'),object_types={'MESH'},
        bake_anim=False,apply_scale_options='FBX_SCALE_UNITS',use_triangles=True,colors_type='LINEAR')
    print('House', 'loggia' if alternate else 'paired',len(mesh.loop_triangles),'triangles, 121 clear sightlines, 24 bearing samples, 193 kitchen samples')

if __name__=='__main__':
    build(Path(sys.argv[sys.argv.index('--')+1]))
