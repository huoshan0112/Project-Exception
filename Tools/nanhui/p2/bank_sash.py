"""Blender workshop. Fanlight, inset teak sash and lime render architrave.
Local +X along the facade, -Y to the lane, Z above the sill. Metres.
"""
import bpy
import bmesh
import numpy as np
from math import pi,cos,sin,hypot


def make(arrays):
    parts=[]
    def block(name,m,points,depth,front,bevel):
        # Closed extrusion in the XZ plane. Bevel the exposed arrises in
        # Blender and preserve split normals after triangulation.
        n=len(points)
        order=list(range(n))
        verts=[(x,-d,z) for d in (front,front-depth) for x,z in points]
        polys=[order,list(reversed(range(n,2*n)))]
        for i in range(n):
            j=(i+1)%n
            polys.append((i,n+i,n+j,j))
        b=bmesh.new()
        bm=[b.verts.new(v) for v in verts]
        for ids in polys:b.faces.new([bm[i] for i in ids])
        bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
        b.normal_update()
        if bevel:
            edges=[e for e in b.edges if e.calc_face_angle(0)>.51]
            bmesh.ops.bevel(b,geom=edges,offset=bevel,segments=2,affect='EDGES',clamp_overlap=True)
            bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
        mesh=bpy.data.meshes.new(name)
        b.to_mesh(mesh);b.free();mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        group.objects.link(obj)
        mesh.calc_loop_triangles()
        parts.append((mesh,m))
    def panel(name,m,a,b,z,t,d,e,r=0):
        block(name,m,[(a,z),(b,z),(b,t),(a,t)],d,e,r)
    def rib(x,z,X,Z,w):
        q=.5*w/hypot(X-x,Z-z)
        a=(z-Z)*q;b=(X-x)*q
        block('Copper tracery',brass,[(x+a,z+b),(x-a,z-b),(X-a,Z-b),(X+a,Z+b)],.032,.192,0)
    def arch(name,m,r,R,d,e,bev):
        def row(radius):
            return [(radius*cos(pi*i/20),1.452+radius*sin(pi*i/20)) for i in range(21)]
        block(name,m,row(R)+row(r)[::-1],d,e,bev)
    group=bpy.data.collections.new("Bank house | rolled fanlight | z = sill")
    bpy.context.scene.collection.children.link(group)
    group.hide_render=True
    ink=('173839',4,.21,1.73)
    lime=('dcc89e',0,.39,1.25)
    black=('183239',-1,1,1)
    brass=('bb8952',-2,1,1)
    lacquer=('874934',3,.4,.989)
    panel('Recess',black,-.638,.638,0,1.455,.022,.036)
    fan=[(.626*cos(pi*i/24),1.45+.626*sin(pi*i/24)) for i in range(25)]
    block('Transom',('374f54',-1,1,1),fan,.015,.037,0)
    arch('Lime reveal',lime,.613,.771,.186,.185,.012)
    arch('Outer roll',lime,.759,.801,.105,.218,.009)
    arch('Teak head',ink,.563,.633,.103,.154,.008)
    arch('Inner hoop',brass,.223,.242,.022,.186,0)
    for i in range(7):
        a=pi*(i+1)/8
        rib(.223*cos(a),1.45+.223*sin(a),.588*cos(a),1.45+.588*sin(a),.019)
    block('Keystone',lime,[(-.073,2.067),(.073,2.067),(.135,2.312),(-.135,2.312)],.132,.254,.012)
    for sign in (-1,1):
        x=sign*.693
        panel('Reveal',lime,x-.079,x+.079,-.024,1.462,.19,.188,.009)
        panel('Springer',lime,x-.142,x+.142,1.376,1.48,.21,.242,.011)
        for j in range(2):
            x=sign*(.58-.308*j)
            panel('Glazed stile',ink,x-.024,x+.024,.02,1.464,.091,.142)
    for z in (.041,.52,1.398):
        panel('Cross rail',ink,-.612,.612,z,z+.058,.107,.151,.004)
    panel('Centre bar',ink,-.046,.046,.061,1.411,.079,.154,.003)
    for side in (-1,1):
        x=.313*side
        panel('Apron',lacquer,x-.26,x+.26,.084,.513,.062,.112,.005)
        panel('Painted inset',ink,x-.209,x+.209,.146,.451,.023,.136,.006)
        panel('Bolt',brass,x*.24-.014,x*.24+.014,.674,.842,.048,.169,.004)
    panel('Drip',lime,-.875,.875,-.142,.012,.36,.331,.018)
    panel('Drip throat',lacquer,-.85,.85,-.18,-.14,.137,.197,.004)
    verts=[];tri=[]
    for mesh,(rgb,id,strength,pitch) in parts:
        base=len(verts)
        for v in mesh.loops:
            p=mesh.vertices[v.vertex_index].co
            normal=mesh.corner_normals[v.index].vector
            uv=(p.y if abs(normal.x)>.8 else p.x,p.y if abs(normal.z)>.8 else p.z)
            verts.append((*p,*normal,uv[0]/pitch,uv[1]/pitch,id,strength,*bytes.fromhex(rgb)))
        for t in mesh.loop_triangles:tri.append([base+j for j in t.loops])
    arrays['MoonSash']=np.asarray(verts,'f')
    arrays['MoonSashIndices']=np.asarray(tri,'i')
    print("Workshop MoonSash",len(tri))
