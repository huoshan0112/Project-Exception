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

def build(dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dest.mkdir(exist_ok=True,parents=True)
    shop()
    service()
    points,faces,labels=[],[],[]
    for group,(verts,polys) in g.parts.items():
        mat=group.split('_',1)[1]
        start=len(points)
        faces.extend([tuple(x+start for x in p) for p in polys])
        points.extend(verts)
        labels.extend([mat]*len(polys))
    tree=BVHTree.FromPolygons(points,faces)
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
    print('House', 'loggia' if alternate else 'paired',len(mesh.loop_triangles),'triangles, nine clear sightlines')

if __name__=='__main__':
    build(Path(sys.argv[sys.argv.index('--')+1]))
