"""Old parcel receiving shed on the falling street, in metres.

The existing warehouse remains solid behind the service recess. Freight
does not invade the pushcart lane. All additions use one coloured mesh.
"""
from math import cos, sin, pi
from mathutils.bvhtree import BVHTree
from jiangwan_daylight import contact_colours
from jiangwan_sailmaker import workshop


PAINT = {
    'Enamel': ('32605b', .361), 'Foot': ('393633', .44),
    'Seam': ('514130', .719), 'Linen': ('c3ad89', .81), 'Selvedge': ('ae8f62', .74),
    'Indigo': ('485b70', .71), 'Slate': ('454947', .68),
    'Brick': ('a66444', .89), 'Sill': ('cdc6ac', .78), 'Lintel': ('82786a', .74),
    'Salt': ('c6b898', .76), 'Dark': ('202625', .57), 'Sea': ('426159', .50),
    'Red': ('90442e', .59), 'Rust': ('874937', .61), 'Slat': ('778179', .641),
    'Window': ('405156', .21), 'Dust': ('776349', .28), 'Coal': ('191e21', .58),
    'Zinc': ('667377', .423), 'Iron': ('333e3c', .52), 'Oak': ('834e2f', .703),
    'Brass': ('c49956', .45), 'Rope': ('86583f', .78), 'Ink': ('645443', .723),
    'Edge': ('bf9667', .68), 'Paper': ('e8d6aa', .81), 'Twine': ('9e784e', .69),
    'Straw': ('d5b67a', .73), 'Green': ('5c7049', .68), 'Ochre': ('d49a39', .54),
}


def shed(g):
    previous = g.ZONE
    g.ZONE = 'Freight'
    # u increases east (downhill). Positive d projects towards the lane.
    def point(u, d, z):
        return 28.71+u, 13.32-d, z

    def panel(m, l, r, near, far, h, k, solid=False):
        x, y, _ = point(l, far, h)
        xx, yy, _ = point(r, near, k)
        g.box(m, x, xx, y, yy, h, k, solid)

    def worktop(m, left, right, near, far, low, top, nx, ny):
        # Sample the actual support surface, not a dark transparent quad
        # under each item. Leave the four sides and bottom untouched.
        panel(m, left, right, near, far, low, top)
        key = 'Freight_'+m
        pts, fs = g.parts[key]
        cap = fs.pop(-5)
        assert len(cap)==4 and all(pts[k][2]==top for k in cap)
        grid = [point(left+(right-left)*i/nx, far-(far-near)*j/ny, top)
                for j in range(ny+1) for i in range(nx+1)]
        quads = []
        for j in range(ny):
            for i in range(nx):
                k=j*(nx+1)+i
                quads.append((k,k+1,k+nx+2,k+nx+1))
        g.put(key,grid,quads)

    def bar(m, a, b, radius, n=6):
        g.bar(m, point(*a), point(*b), radius, n)

    def parcel(u, d, base, w, height, shade, priority=False):
        l, r = u-w/2, u+w/2
        panel(shade, l, r, d-.34, d, base, base+height)
        # Tape across the lid, string binding the corners, and an offset
        # docket. Use actual strokes so the stamps cast no extra draw calls.
        panel('Twine',l+.007,r-.007,d-.201,d-.144,base+height,base+height+.002)
        for x in (l+w*.164, r-w*.139):
            size = .007 if not priority else .005
            panel('Twine', x-size, x+size, d-.342, d+.006, base, base+height+.005)
        h = base+height*.493
        offset = .062*w*sin(u*72+base*5)
        left = u-w*.221+offset
        right = u+w*.226+offset
        size = min(height*.38,w*.30)
        panel('Paper',left,right,d,d+.008,h-size*.5,h+size*.5)
        if priority:
            mark = int(u*3+height*7) % 3
            for i in range(2+(mark!=1)):
                y = h+size*(.19-i*.22)
                panel('Ink',left+.012,right-.058-i*.011,d+.008,d+.011,y,y+.005)
            if mark==1:
                panel('Sea',right-.049,right-.008,d+.009,d+.012,h-.031,h+.028)
            else:
                bar('Red',(right-.036,d+.008,h-.006),(right-.036,d+.012,h-.006),.023,9)
            if mark==2:
                panel('Red',l+.007,r-.008,d,d+.009,base+height-.044,base+height-.032)
            else:
                panel('Rope',l-.002,r+.002,d+.002,d+.011,base+.041,base+.049)
        else:
            panel('Rust',left+.011,right-.011,d+.008,d+.011,h+.007,h+.016)

    def sack(u, d, base, rotation, height=1., spread=1.):
        # Pleats converge under the knot. Offset each seam and turn the
        # cloth mouth towards the wall. Colour a few bands in the weave.
        pts, groups = [], {'Straw': [], 'Ochre': [], 'Rope': []}
        sides = 13
        layers = ((0,.166,.138,0),(.042,.223,.162,0),(.165,.237,.161,.005),
                  (.229,.232,.158,.012),(.254,.229,.155,.019),(.341,.201,.139,.028),
                  (.427,.144,.093,.048),(.481,.062,.048,.058),(.509,.049,.037,.063),
                  (.556,.078,.054,.072),(.572,.018,.021,.063))
        for j,(h, rx, ry, lean) in enumerate(layers):
            for i in range(sides):
                a = i*2*pi/sides
                t = a+rotation+j*.044
                fold = 1+.053*cos(3*t)+(.041+.149*max(0,j-5)/5)*sin(6*t)
                x = cos(a)*rx*spread*fold+lean*sin(rotation)
                y = sin(a)*ry*fold
                pts.append(point(u+x,d+y,base+height*(h+.013*min(j*.25,1)*sin(3*t))))
                if j:
                    p, q = j*sides+i, j*sides+(i+1)%sides
                    key = 'Rope' if j==8 else 'Ochre' if j==4 and rotation<2 else 'Straw'
                    groups[key].append((p-sides,p,q,q-sides))
        groups['Straw'].append(tuple(reversed(range(10*sides,11*sides))))
        for m, fs in groups.items():
            if fs:
                idx = sorted({k for f in fs for k in f})
                mapped = {k:j for j,k in enumerate(idx)}
                g.put('Freight_'+m,[pts[k] for k in idx],
                      [tuple(mapped[k] for k in face) for face in fs])

    def bench_scale(u, h):
        # Cast-iron counter scale. The dial projects below the rim of
        # the pan. Graduations are cut into the same static display.
        panel('Sea',u-.312,u+.312,-.287,.208,h,h+.078)
        panel('Sea',u-.208,u+.208,-.211,.049,h+.072,h+.475)
        z = h+.334
        for m, a, b, r in [('Iron',-.144,.187,.278),('Sea',.184,.22,.268),
                           ('Brass',.214,.23,.249),('Paper',.227,.237,.23)]:
            bar(m,(u,a,z),(u,b,z),r,24)
        for j in range(17):
            angle=(j-8)*pi/10
            r=.142 if j%4==0 else .172
            x,y=sin(angle),cos(angle)
            bar('Ink',(u+r*x,.242,z+r*y),(u+.208*x,.242,z+.208*y),.005,4)
        bar('Red',(u-.031,.248,z-.07),(u+.096,.248,z+.166),.011)
        bar('Brass',(u,.244,z),(u,.257,z),.026,10)
        panel('Iron',u-.04,u+.04,-.098,.023,h+.453,h+.688)
        worktop('Zinc',u-.357,u+.357,-.339,.225,h+.668,h+.699,10,8)
        for a in (-.341,.341):
            panel('Zinc',u+a-.018,u+a+.018,-.341,.221,h+.685,h+.741)
        parcel(u-.071,.148,h+.699,.423,.236,'Straw',True)

    # A low office, a packing bench and a rolling goods shutter share
    # one deep truss. The three plinths meet the sloping pavement.
    floors = []
    for j in range(3):
        l = j*3.296
        level = -(28.71+l+1.648-18.6)*.084
        base = level+.209
        floors.append(base)
        panel('Lintel', l,l+3.296,-.834,.31,level-.382,base)
        panel(None,l,l+3.296,-.836,.316,level-.382,1.42,True)
        if j==0:
            panel('Sill',l,l+3.296,-.827,.315,base-.047,base+.005)
        else:
            worktop('Sill',l,l+3.296,-.827,.315,base-.047,base+.005,32,11)
    for i in range(4):
        u = (.119,3.288,6.588,9.766)[i]
        a = floors[min(i,2)]
        panel('Brick',u-.119,u+.119,-.851,.14,a,1.885)
        panel('Sill',u-.131,u+.131,-.844,.166,a,a+.406)
        panel('Lintel',u-.143,u+.143,-.832,.165,1.475,1.731)
    # The receiving clerk sits behind wire-glass transoms. A low pass
    # through has a bright shelf and a small stack of wrapped receipts.
    f = floors[0]
    panel('Salt',.232,3.186,-.829,.034,f,f+.769)
    panel('Salt',.232,3.186,-.829,.034,f+1.342,1.585)
    panel('Salt',.232,.875,-.829,.034,f+.769,f+1.342)
    panel('Salt',1.933,3.186,-.829,.034,f+.769,f+1.342)
    panel('Sea',.864,1.951,-.829,-.794,f+.762,f+1.369)
    panel('Oak',.811,1.966,-.802,.187,f+.763,f+.821)
    for j in range(5):
        panel(('Oak','Paper','Green')[j%3],.996+j*.164,1.112+j*.164,-.761,-.562,f+.817,f+1.171+.032*(j%3))
    panel('Sea',.244,3.162,.032,.091,f,f+.701)
    panel('Dark',.381,3.016,.028,.104,f+1.349,1.518)
    for i in range(5):
        a = .421+i*.51
        if i not in (1,2):
            panel('Window' if i else 'Dust',a,a+.474,.101,.114,f+.841,1.392)
        else:
            panel('Window',a,a+.474,.101,.114,f+1.38,1.392)
        panel('Oak',a-.04,a,.083,.173,f+1.345 if i==2 else f+.783,1.48)
    for h in (f+.77,f+1.341,1.03,1.36):
        panel('Oak',.375,3.015,.113,.18,h,h+.059)
    panel('Edge',.354,3.078,.065,.307,f+.755,f+.823)
    for i in range(3):
        panel('Paper' if i!=1 else 'Red',1.14+.019*i,1.53+.019*i,.149,.281,
              f+.823+i*.025,f+.846+i*.025)
    for u in (.565,.828,2.154,2.392,2.646,2.888):
        bar('Iron',(u,.193,f+.801),(u,.193,1.046),.011)
    panel('Sea',.361,3.046,.106,.201,1.142,1.467)
    for h in (1.151,1.439):
        panel('Sill',.385,3.019,.199,.205,h,h+.012)
    for x in (.394,3.001):
        bar('Zinc',(x,.19,1.299),(x,.214,1.299),.024)
    for j in range(5):
        a=1.024+j*.164
        panel('Edge',a,a+.07,-.564,-.559,f+.946,f+1.082)
        panel('Ink',a+.01,a+.06,-.559,-.555,f+.984,f+.993)
    # A folded-up service hatch reveals the depth of the packing bay.
    f = floors[1]
    panel('Lintel',3.393,6.479,-.843,-.798,f,1.61)
    panel('Brick',3.421,6.451,-.788,-.771,f+1.739,1.61)
    for i in range(9):
        u=3.529+i*.319
        panel('Paper' if i%3 else 'Ochre',u,u+.143,-.766,-.747,f+1.772+(i%4)*.028,f+1.942)
        panel('Iron',u+.053,u+.083,-.748,-.735,f+1.929,f+1.961)
    for u in (3.503,4.394,5.338,6.36):
        panel('Oak',u-.033,u+.033,-.801,-.503,f,1.531)
    for z in (f+.021,f+.493,f+.978,f+1.415):
        panel('Oak',3.505,6.361,-.804,-.452,z,z+.051)
    for j, n in enumerate((4,6,5)):
        for k in range(n):
            if (j,k) in ((1,3),(2,1),(2,2)):
                continue
            parcel(3.784+.429*k,-.47,f+.073+(.472,.957,1.394)[j],.386,.24+.034*((k*3+j)%5),
                   ('Edge','Green','Oak','Red')[(k+j*j)%4],j==2)
    for u in (3.554,5.123,6.284):
        for d in (-.29,.185):
            panel('Iron',u-.039,u+.039,d-.04,d+.04,f,f+.729)
    panel('Oak',3.468,6.36,-.341,.252,f+.707,f+.79)
    worktop('Edge',3.451,6.368,-.352,.261,f+.78,f+.821,35,8)
    for i,(u,w,h) in enumerate(((3.847,.491,.288),(4.317,.394,.423),(4.334,.39,.224))):
        parcel(u,.168-.023*i,f+.821+(.429 if i==2 else 0),w,h,('Straw','Edge','Green')[i],True)
    for j in range(5):
        panel('Paper' if j!=1 else 'Red',4.709+.013*j,5.106-.003*j,-.127,.194,
              f+.821+j*.016,f+.836+j*.016)
    bench_scale(5.765,f+.821)
    # The shutter is rolled high enough to reveal the last delivery.
    f = floors[2]
    panel('Lintel',6.689,9.664,-.856,-.796,f,1.607)
    for j in range(5):
        u = 7.027+j*.568
        for i in range((1,2,1,1,2)[j]):
            parcel(u,-.263,f+.005+i*.386,.544,.38,'Oak' if i else 'Edge',i==1)
    for j,u in enumerate((7.046,7.558,9.239)):
        sack(u,(.055,-.014,.08)[j],f+.006,(.54,3.61,1.66)[j],(.93,1.197,1.038)[j],(.924,.891,1.15)[j])
    # Slatted reusable crate and a different-coloured repair board.
    panel('Oak',8.091,8.812,-.171,.135,f+.006,f+.051)
    panel('Oak',8.068,8.847,-.19,-.156,f+.029,f+.421)
    for j in range(6):
        x=8.143+j*.118
        h=f+.384+(j*j%3)*.047
        bar('Green',(x,0,f+.049),(x,0,h),.052,7)
        bar('Sea',(x,0,h),(x,0,h+.09),.026,7)
        bar('Brass',(x,0,h+.087),(x,0,h+.114),.029,7)
    for u in (8.148,8.763):
        panel('Oak',u-.038,u+.038,-.182,.134,f+.006,f+.428)
    for i in range(3):
        panel('Edge' if i!=1 else 'Oak',8.072,8.852,.132,.157,f+.049+.134*i,f+.167+.134*i)
    panel('Paper',8.174,8.341,.156,.166,f+.104,f+.235)
    panel('Slat',6.734,9.604,-.17,-.113,f+1.016,1.52)
    panel('Rust',6.69,9.626,-.227,.038,1.237,1.518)
    for x in (6.799,7.167,9.143,9.513):
        bar('Iron',(x,.036,1.387),(x,.066,1.387),.027)
    # Metal catches and the sliding bolt meet the guide rails.
    for x in (6.986,9.35):
        h=f+1.167
        panel('Iron',x-.143,x+.143,-.12,-.093,h-.05,h+.06)
        for q in (x-.102,x+.102):
            bar('Zinc',(q,-.102,h),(q,-.021,h),.013)
        bar('Zinc',(x-.112,-.027,h),(x+.112,-.027,h),.014)
    panel('Rust',6.781,9.546,-.117,-.101,f+1.519,f+1.547)
    panel('Rust',6.781,9.546,-.117,-.101,f+1.572,f+1.587)
    panel('Iron',6.694,9.633,-.166,-.057,f+.97,f+1.036)
    for u in (6.731,9.576):
        panel('Iron',u-.048,u+.048,-.167,.049,f,1.461)
        for i in range(4):
            panel('Ochre',u-.044,u+.044,.046,.057,f+i*.236+.1,f+i*.236+.217)
    # The upper office has a different roof line from the steel transom
    # above the sorting floor. The latter lights the head of the hoist.
    panel('Brick',0,3.421,-.857,.073,1.526,4.486)
    panel('Lintel',-.021,3.466,-.893,.243,4.395,4.59)
    panel('Sill',.252,3.114,.048,.274,2.239,2.358)
    panel('Iron',.277,3.092,.062,.118,2.314,3.851)
    for j in range(3):
        a = .379+j*.89
        panel('Window' if j else 'Dust',a,a+.832,.112,.14,2.381,3.768)
        panel('Sea',a+.391,a+.437,.14,.191,2.377,3.791)
    panel('Sea',.309,3.041,.141,.192,3.304,3.379)
    panel('Sill',.2,3.191,.036,.477,3.876,3.96)
    panel('Salt',3.393,9.891,-.844,-.519,1.458,4.147)
    panel('Dark',3.517,9.696,-.536,-.389,2.105,3.665)
    for i in range(12):
        a = 3.611+i*.502
        panel('Window' if (i+1)%4 else 'Dust',a,a+.463,-.416,-.374,2.183,3.574)
        panel('Iron',a-.047,a,-.398,-.288,2.137,3.643)
        if i in (1,2,6,7,8):
            # Top-hung vents tilt outward above the truss.
            for u in (a+.031,a+.441):
                bar('Iron',(u,-.269,3.524),(u,-.016,3.073),.022)
            panel('Zinc',a,a+.468,-.091,.017,3.04,3.111)
    for h in (2.057,2.988,3.615):
        panel('Zinc',3.441,9.777,-.576,-.233,h,h+.083)
    panel('Rust',3.372,9.936,-1.121,-.076,4.113,4.257)
    # Pressed zinc roof. The braces meet the real pilasters. Its lowest
    # edge stays more than two metres above the highest point of the road.
    panel('Iron',-.031,9.944,-.774,.259,1.539,1.799)
    bar('Zinc',(.15,.283,1.478),(9.666,.283,1.478),.018)
    for u in (.226,3.334,6.558,9.619):
        panel('Iron',u-.052,u+.052,.236,.318,1.452,1.538)
    for x in (1.711,4.97,8.12):
        panel('Zinc',x-.512,x+.512,.411,.59,1.488,1.557)
        bar('Paper',(x-.462,.49,1.481),(x+.462,.49,1.481),.039,8)
        for u in (x-.498,x+.498):
            panel('Salt',u-.039,u+.039,.427,.558,1.436,1.494)
    for i in range(4):
        x = (.114,3.283,6.589,9.764)[i]
        bar('Iron',(x,.115,1.134),(x,1.291,1.532),.039)
        bar('Iron',(x,.115,1.782),(x,1.308,1.531),.052)
        bar('Rust',(x,.702,1.342),(x,.702,1.661),.023)
    g.loft('Zinc',[(28.638,11.995),(38.66,11.995),(38.66,13.152),(28.638,13.152)],
           1.548,[1.617,1.617,1.856,1.856])
    for i in range(31):
        x = -.015+i*.328
        bar('Zinc',(x,.192,1.855),(x,1.349,1.617),.021,5)
    bar('Rust',(-.09,1.32,1.559),(9.962,1.32,1.559),.074,8)
    bar('Rust',(9.739,1.32,1.536),(9.739,.219,1.161),.061)
    bar('Rust',(9.739,.219,1.17),(9.739,.219,f+.084),.061)
    # Both faces of the same shed share the baked vertex material.
    workshop(g,worktop)
    g.ZONE = previous

    vertices, polys, keys = [], [], []
    for name in list(g.parts):
        if not name.startswith('Freight_'):
            continue
        pts, faces = g.parts.pop(name)
        start = len(vertices)
        vertices.extend(pts)
        polys.extend(tuple(i+start for i in f) for f in faces)
        keys.extend([name.split('_')[1]]*len(faces))
    tree = BVHTree.FromPolygons(vertices, polys)
    # Keep the canopy, braces and gutter above a 2 m clearance envelope.
    for i in range(101):
        x = 28.71+9.89*i/100
        grade = -(x-18.6)*.084
        for d in (.36, .7, 1., 1.32):
            assert tree.ray_cast((x,13.32-d,grade+.01),(0,0,1),1.99)[0] is None, (x,d)
    g.put('Freight_Wood', vertices, polys)
    return contact_colours(tree, keys, PAINT, 'Freight')
