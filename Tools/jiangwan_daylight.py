"""North-light retouching loft over the Jiangwan photo shop. Blender, metres.
The public rooms and their two rear roof lights are in jiangwan_studio.
Front and return are a single static mesh sharing the street's house finish.
"""
from math import cos, sin, sqrt
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import jiangwan_ferry as g
from jiangwan_ferry import box, bar, loft, edge

# Colour in sRGB, roughness in alpha. Small blue tiles are confined to the
# wet service wall. Brick infill only on the returns, clear of the tea shop.
palette={
    'iron':('28353a',.39), 'zinc':('617276',.52), 'copper':('aa7542',.42),
    'blue':('396073',.655), 'clay':('9d563e',.81), 'sienna':('be7855',.78),
    'buff':('c5b9a1',.77), 'chalk':('e2d6bd',.74), 'scar':('877463',.79),
    'brick':('885042',.895), 'flax':('d3b381',.84), 'bark':('654738',.61),
    'ink':('192227',.74), 'silver':('6c8287',.21), 'glass':('344852',.19),
    'grey':('4b5c63',.22), 'wood':('693c2a',.57)
}
L,R=6.31,10.82
A,B=6.484,9.476


def eave(x):
    return 8.37+(x-L)*.683


def sheet(key,points,depth):
    # Four corners around the top, anticlockwise in plan.
    v=[(x,y,z-depth) for x,y,z in points]+points
    f=[(0,3,2,1),(4,5,6,7)]+[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)]
    g.put('Loft_'+key,v,f)


def shell():
    # A real floor, party walls, return wall and pitched roof. Preserve
    # the transom over the entrance to the portrait shed below the loft.
    box('buff',L,R,-2.262,2.52,3.979,4.322)
    box('buff',L,R,-2.172,2.52,6.604,6.829)
    box('brick',L,A,-2.236,2.518,4.322,8.434)
    box('brick',R-.188,R,-2.057,2.519,4.322,10.782)
    box('brick',B,B+.145,-2.12,2.41,4.322,10.477)
    box('buff',B,R,2.326,2.52,3.98,10.744)
    loft('buff',[(L,2.325),(B,2.325),(B,2.52),(L,2.52)],3.98,
         [eave(L),eave(B),eave(B),eave(L)])
    # The room is a sealed exterior study for now. No invisible collision
    # volume in the public lobby or under the skylights.
    box(None,L,R,-2.096,2.52,3.98,6.822,True)
    for i in range(8):
        x=L-.111+i*.423
        v=x+.423
        sheet('zinc',[(x,-2.841,eave(x)),(v,-2.841,eave(v)),(v,2.65,eave(v)),
                      (x,2.65,eave(x))],.097)
        box('iron',x,x+.018,-2.85,2.653,eave(x)-.027,eave(x)+.044)
    for y in (-2.837,-2.395,2.564):
        x,v=L-.121,B+.099
        sheet('iron',[(x,y,eave(x)),(v,y,eave(v)),(v,y+.088,eave(v)),
                      (x,y+.088,eave(x))],.149)
    # A returned drip, projecting rain heads and a bracketed downpipe.
    box('zinc',L-.10,L+.093,-2.839,2.65,8.13,8.263)
    bar('iron',(L-.085,-2.842,8.262),(L-.085,2.656,8.262),.028,8)
    path=[(6.351,-2.595,8.192),(6.351,-2.595,7.97),(6.394,-2.393,7.761),
          (6.394,-2.393,4.587),(6.409,-2.596,4.385),(6.409,-2.596,3.964),
          (6.443,-2.288,3.868)]
    for p,q in zip(path,path[1:]):
        bar('zinc',p,q,.052,10)
    for h in (5.089,6.439,7.641):
        box('iron',6.372,6.418,-2.404,-2.163,h,h+.054)
        bar('iron',(6.394,-2.393,h),(6.394,-2.393,h+.057),.066,10)
    # Asymmetric tiled stair head with a clay ventilation screen.
    box('blue',B,R,-2.363,-1.955,4.212,10.878)
    box('chalk',B-.052,R+.057,-2.536,2.603,10.749,10.927)
    box('zinc',B-.076,R+.081,-2.562,2.633,10.926,10.978)
    box('buff',B-.057,B+.101,-2.541,-2.246,4.188,10.776)
    box('buff',R-.12,R+.038,-2.545,-2.244,4.188,10.777)
    for z,n in ((4.682,6),(7.088,10)):
        box('ink',9.621,10.661,-2.379,-2.335,z,z+n*.334)
        for j in range(n):
            h=z+j*.334
            for k in range(3):
                x=9.637+.334*k
                c='sienna' if (j+2*k)%5 else 'clay'
                box(c,x,x+.333,-2.497,-2.38,h,h+.036)
                box(c,x,x+.037,-2.496,-2.38,h+.036,h+.334)
                a,b=(h+.04,h+.326) if (k+j)%2 else (h+.326,h+.04)
                bar(c,(x+.029,-2.443,a),(x+.324,-2.443,b),.032,4)
        box('clay',10.639,10.667,-2.494,-2.38,z,z+n*.334)
        box('clay',9.637,10.668,-2.498,-2.38,z+n*.334,z+n*.334+.033)
        box('chalk',9.594,10.709,-2.591,-2.332,z-.074,z+.01)
    for h in (4.113,6.716):
        box('chalk',L-.007,R+.021,-2.566,-2.17,h,h+.113)
        box('scar',L-.008,R+.022,-2.507,-2.147,h-.072,h)
    box('iron',L,R,-2.369,-1.969,3.811,3.981)


def glazing():
    # Lower projecting oriel. Wrap the carved timber mullions around the
    # chamfered sides. Its top becomes the light shelf for the upper room.
    plan=[(A,-2.116),(6.837,-2.639),(9.093,-2.639),(B,-2.116)]
    for h,H,key in [(4.196,4.708,'blue'),(4.658,4.752,'chalk'),(6.368,6.641,'buff')]:
        loft(key,plan+[(B,-1.981),(A,-1.981)],h,H)
    for i,(p,q) in enumerate(zip(plan,plan[1:])):
        n=5 if i==1 else 1
        for j in range(n):
            def pos(t):
                return tuple(a+(b-a)*t/n for a,b in zip(p,q))
            a,b=pos(j),pos(j+1)
            edge('glass' if i!=1 or j%2 else 'grey',a,b,.026,4.741,6.389)
            bar('wood',(*a,4.715),(*a,6.409),.047,6)
            if j==n-1:
                bar('wood',(*b,4.715),(*b,6.409),.047,6)
            for h in (4.743,5.955,6.358):
                edge('wood',a,b,.092,h,h+.047)
    for h in (4.674,6.424,6.578):
        box('buff' if h<6 else 'iron',6.716,9.237,-2.754,-2.593,h,h+.058)
    # Two matchstick blinds stop short of the original bay sill.
    for x,H in ((6.881,5.32),(7.793,5.746)):
        box('flax',x,x+.822,-2.762,-2.714,H,6.299)
        bar('bark',(x-.016,-2.763,H),(x+.847,-2.763,H),.036,8)
        for j in range(1,int((6.302-H)/.069)):
            h=H+j*.069
            box('bark',x,x+.818,-2.767,-2.761,h,h+.011)
        for u in (x+.139,x+.687):
            box('bark',u,u+.013,-2.778,-2.763,H,6.327)
    box('iron',6.738,9.212,-2.827,-2.592,6.29,6.392)

    # The upper glazing follows the pitch. A solid rebate each side of
    # the steel casement catches the shadows from the overhanging roof.
    box('blue',A,B,-2.212,-1.925,6.804,7.096)
    for x in (A,B):
        box('chalk',x-.071,x+.077,-2.31,-2.012,6.792,eave(x)-.037)
    for j in range(6):
        x=A+j*(B-A)/6
        v=x+(B-A)/6
        h=eave(x)-.095
        H=eave(v)-.095
        for k in range(2):
            low=7.072+k*.756
            z,Z=(low+.756,low+.756) if k==0 else (h,H)
            loft(('grey','silver','glass','grey','silver','grey')[(j+2*k)%6],
                 [(x,-2.057),(v,-2.057),(v,-2.022),(x,-2.022)],low,[z,Z,Z,z])
        box('iron',x-.025,x+.025,-2.19,-1.984,7.048,h+.031)
        # A hinged top sash is propped out above two fixed lights.
        if j in (2,3,4):
            y=-2.15
            t=8.392
            box('iron',x,v,-2.196,-2.034,t,t+.046)
            g.put('Loft_glass',[(x,y-.28,t-.514),(v,y-.28,t-.514),
                                (v,y,t),(x,y,t)],[(0,1,2,3)])
            for u in (x+.02,v-.022):
                bar('iron',(u,y-.28,t-.51),(u,y,t),.024,5)
                bar('copper',(u,y-.27,t-.503),(u,y,t-.452),.015,5)
            bar('iron',(x,y-.28,t-.514),(v,y-.28,t-.514),.031,5)
    box('iron',A,B,-2.208,-2.036,7.826,7.878)
    box('chalk',A-.051,B+.051,-2.492,-1.914,7.026,7.122)
    bar('iron',(A,-2.135,eave(A)-.109),(B,-2.135,eave(B)-.109),.062,6)
    # The original wall has a louvred exhaust under its tall rafter.
    for j in range(8):
        box('zinc',9.016,9.437,-2.154,-2.048,9.226+j*.071,9.267+j*.071)


def make_front():
    g.ZONE='Loft'
    shell()
    glazing()
    # Collapse by building, with no extra real-time lights, materials or
    # planar cameras. Bake a short-range accessibility factor at the joins.
    vertices,faces,keys=[],[],[]
    for name in list(g.parts):
        if not name.startswith('Loft_'):
            continue
        vs,fs=g.parts.pop(name)
        offset=len(vertices)
        vertices.extend(vs)
        faces.extend(tuple(i+offset for i in face) for face in fs)
        keys.extend([name.split('_')[1]]*len(fs))
    bvh=BVHTree.FromPolygons(vertices,faces)
    # The public shop below, both portrait shed lights and the alley must
    # remain untouched. Check the roof for gaps from inside the loft.
    assert min(v[2] for v in vertices)>=3.80
    assert max(v[1] for v in vertices)<2.7
    hits=0
    for i in range(27):
        for j in range(19):
            x=A+.061+i*.109
            y=-1.94+j*.23
            p=bvh.ray_cast(Vector((x,y,7.16)),Vector((0,0,1)),4.25)[0]
            assert p and abs(p.z-eave(x))<.17,(x,y,p)
            hits+=1
    g.put('PhotoFront_Wood',vertices,faces)

    print('Studio roof',hits,'clearance checks')
    return contact_colours(bvh,keys,palette,'Loft')


def contact_colours(bvh,keys,palette,layer):
    def bake(mesh):
        samples=[]
        for k in range(12):
            t=(k+.5)/12
            a=k*2.399963
            samples.append((cos(a)*sqrt(t),sin(a)*sqrt(t),sqrt(1-t)))
        attr=mesh.color_attributes.new(name=layer,type='BYTE_COLOR',domain='CORNER')
        assert len(mesh.polygons)==len(keys)
        for face,key in zip(mesh.polygons,keys):
            rgb,rough=palette[key]
            color=[(int(rgb[i:i+2],16)/255)**2.2 for i in (0,2,4)]
            n=face.normal
            u=n.orthogonal().normalized()
            v=n.cross(u)
            rays=[u*x+v*y+n*z for x,y,z in samples]
            for idx in face.loop_indices:
                p=mesh.vertices[mesh.loops[idx].vertex_index].co.lerp(face.center,.058)+n*.001
                shade=0
                for ray in rays:
                    d=bvh.ray_cast(p,ray,.39)[3]
                    if d is not None:
                        shade+=1-d/.39
                factor=max(.253,1-.078*shade)
                attr.data[idx].color=tuple(c*factor for c in color)+(rough,)
        print(layer,len(mesh.loop_triangles),'triangles')
    return bake
