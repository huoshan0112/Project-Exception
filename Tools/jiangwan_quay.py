"""Four households on the lower quay. Local s runs along each shop,
d towards the street, h above the lower pavement. Metres, Blender 4.5.
The old wall line and collision come from QUAY_HOMES in jiangwan_ferry.
"""
from math import cos, sin, pi
from mathutils.bvhtree import BVHTree
from jiangwan_daylight import contact_colours

paints={
    'clay':('9d614c',.898),'oxide':('773a31',.56),'pine':('815339',.548),
    'oak':('58372a',.53),'pearl':('e6ddc4',.764),'wash':('d0b78c',.811),
    'sand':('b7a588',.756),'slate':('56636a',.49),'tin':('859592',.43),
    'oil':('2f504d',.48),'iron':('313d3e',.395),'indigo':('4b6573',.566),
    'sea':('72948f',.655),'cream':('c8b8a0',.655),'umber':('aa7650',.789),
    'shut':('657b80',.641),'canvas':('c39468',.805),'strip':('376459',.714),
    'air':('b6afa0',.445),'ink':('222626',.534),'moss':('576b34',.752),
    'shoot':('94a84c',.812),'bloom':('bc534c',.783),'paper':('d9caa1',.781),
    'blue':('778a9b',.817),'brass':('b5874f',.361),'rose':('b27e74',.811),
    'glass':('293b40',.193),'sky':('495d60',.199),'linen':('aa926f',.66),
    'blueglass':('425465',.208),'amber':('865f3e',.217)
}


class Face:
    def __init__(self,g,x,y,normal):
        self.g=g
        self.x,self.y=x,y
        self.dx,self.dy=normal

    def at(self,s,d,h):
        return (self.x+s*self.dy+d*self.dx,self.y-s*self.dx+d*self.dy,self.g.LOW+h)

    def panel(self,m,a,b,d,e,z,h):
        x,y,k=self.at(a,d,z)
        u,v,t=self.at(b,e,h)
        self.g.box(m,min(u,x),max(u,x),min(v,y),max(v,y),k,t)

    def rod(self,m,p,q,r=.018,n=6):
        self.g.bar(m,self.at(*p),self.at(*q),r,n)

    def quad(self,m,points):
        vs=[self.at(*p) for p in points]
        self.g.put('Quay_'+m,vs+vs,[(0,1,2,3),(7,6,5,4)])

    def light(self,c,h,w,height,n,frame='oil',through=False,guard=False):
        # Recessed casements. Vary the drawn curtains by actual pane.
        p=self.panel
        a,b=c-w*.5,c+w*.5
        p('ink',a-.046,b+.046,.006,.072,h-.03,h+height+.055)
        pitch=w/n
        for j in range(n):
            x=a+j*pitch
            mat=('sky','glass','blueglass','glass')[(j+int(3*h))%4]
            if through and j==1:mat='amber'
            p(mat,x+.014,x+pitch-.014,.073,.082,h+.02,h+height-.018)
            p(frame,x-.023,x+.023,.072,.134,h,h+height)
        p(frame,b-.023,b+.023,.072,.134,h,h+height)
        for z in (h,h+height*.712,h+height):
            p(frame,a-.03,b+.03,.065,.137,z-.026,z+.026)
        p('pearl',a-.113,b+.113,-.012,.252,h-.106,h-.008)
        p('sand',a-.083,b+.083,-.012,.201,h-.148,h-.1)
        if guard:
            for i in range(n*2+1):
                s=a+i*pitch*.5
                self.rod('iron',(s,.183,h),(s,.183,h+height*.718),.012,5)
            for z in (.012,.478,.722):
                p('iron',a-.057,b+.057,.146,.207,h+z*height,h+z*height+.032)

    def louvre(self,c,h,w,height,m='pine'):
        p=self.panel
        a,b=c-w*.5,c+w*.5
        p('ink',a,b,.013,.047,h,h+height)
        n=max(4,round(height/.138))
        for j in range(n):
            t=h+j*height/n
            p(m,a,b,.05,.118,t+.003,t+height/n-.029)
            p(m,a,b,.106,.144,t+.009,t+.034)
        for x in (a,b):p('oak' if m=='pine' else 'iron',x-.025,x+.025,.036,.16,h-.011,h+height+.026)

    def roof(self,a,b,h,reach,m):
        p=self.panel
        k=h-.193*reach
        # Real inclined roof with folded front edge and diagonal struts.
        count=round((b-a)/.274)
        for j in range(count):
            x=a+(b-a)*j/count
            y=a+(b-a)*(j+1)/count
            mat='paper' if m=='strip' and j%2 else m
            self.quad(mat,[(x,.014,h),(x,reach,k),(y,reach,k),(y,.014,h)])
            p(mat,x,y,reach-.038,reach,k-.127,k)
            if j%2==0:self.rod('tin',(x,.023,h+.008),(x,reach,k+.008),.012,5)
        for x in (a+.088,b-.088):
            self.rod('iron',(x,0,h-.526),(x,reach-.068,k-.043),.021)
        self.rod('iron',(a,reach-.091,k-.032),(b,reach-.091,k-.032),.027)

    def pipe(self,c,H):
        self.rod('slate',(c,.093,.041),(c,.093,H),.052,8)
        for h in (.384,2.071,3.11,H-.36):
            self.rod('iron',(c,.093,h),(c,.093,h+.073),.064,8)
            self.panel('tin',c-.031,c+.031,.005,.118,h+.031,h+.068)

    def balcony(self,a,b,h,d,posts,m):
        p=self.panel
        p('sand',a,b,-.021,d,h-.132,h)
        p('pearl',a-.02,b+.02,d-.053,d+.027,h-.113,h-.026)
        for i in range(posts+1):
            x=a+.05+(b-a-.1)*i/posts
            p(m,x-.014,x+.014,d-.068,d-.028,h,h+.94)
        for z in (.122,.651,.925):
            p(m,a+.021,b-.021,d-.084,d-.017,h+z,h+z+.041)
        for x in (a+.044,b-.044):
            p(m,x-.02,x+.02,.014,d-.036,h+.923,h+.962)
            self.rod('iron',(x,.014,h-.494),(x,d-.095,h-.134),.023)

    def laundry(self,a,b,h,d):
        def pos(x):
            return h-.079*sin((x-a)*pi/(b-a))
        for x in (a,b):
            self.rod('tin',(x,.019,h-.035),(x,d+.032,h),.021)
        for i in range(10):
            x=a+(b-a)*i/10
            y=a+(b-a)*(i+1)/10
            self.rod('ink',(x,d,pos(x)),(y,d,pos(y)),.009,4)
        for i,(t,length,m) in enumerate(((.096,.733,'blue'),(.334,.494,'paper'),(.571,.824,'rose'),(.756,.52,'linen'))):
            x=a+(b-a)*t
            w=.47 if i!=2 else .36
            def fold(j,end):
                s=x+w*j/9
                return s,d+.043*cos(j*1.9)+end*.075,pos(s)+.012-end*(length+.024*sin(j+3*i))
            for j in range(9):
                self.quad(m,[fold(j,0),fold(j,1),fold(j+1,1),fold(j+1,0)])
            for s in (x+.041,x+w-.042):
                self.rod('pine',(s,d+.02,pos(s)-.064),(s,d+.046,pos(s)+.066),.013,4)

    def pots(self,c,h,d):
        for j in range(3):
            x=c+(j-1)*.314
            self.rod('oxide',(x,d,h),(x,d,h+.198),.124,10)
            self.rod('clay',(x,d,h+.171),(x,d,h+.217),.142,10)
            for k in range(9):
                a=j*1.34+2.399*k
                u,v=cos(a),sin(a)
                z=h+.385+.093*sin(k*4+j)
                self.quad('shoot' if k%3 else 'moss',[(x,d,h+.188),
                    (x+.14*u-.056*v,d+.14*v+.056*u,z),(x+.257*u,d+.257*v,z-.094),
                    (x+.14*u+.056*v,d+.14*v-.056*u,z)])
                if (k+j)%4==1:
                    self.rod('bloom',(x+.16*u,d+.16*v,z),(x+.16*u,d+.16*v,z+.061),.044,6)

    def cooler(self,s,h):
        self.panel('air',s-.433,s+.433,.074,.484,h,h+.556)
        for i in range(2):
            m='ink' if i==0 else 'tin'
            r=.228 if i==0 else .064
            self.rod(m,(s-.115,.477,h+.276),(s-.115,.499+i*.024,h+.276),r,20)
        for j in range(-5,6):
            y=j*.038
            w=(.228**2-y*y)**.5
            self.rod('air',(s-.115-w,.512,h+.276+y),(s-.115+w,.512,h+.276+y),.009,4)
        for j in range(6):
            self.panel('slate',s+.184,s+.371,.477,.492,h+.081+j*.047,h+.104+j*.047)
        for x in (s-.307,s+.307):
            self.panel('iron',x-.029,x+.029,.005,.519,h-.054,h)
            self.rod('iron',(x,.006,h-.316),(x,.446,h-.054),.019)


def street(g):
    g.ZONE='Quay'
    for x,a,b,levels,i in g.QUAY_HOMES:
        f=Face(g,x,a,(-1,0))
        side=Face(g,x,b,(0,1))
        w=b-a
        finish=('clay','sea','wash','cream')[i-1]
        height=(5.924 if levels==2 else 8.781)
        g.box(finish,x,43.1,a,b,g.LOW-.27,g.LOW+height)
        p=f.panel
        p('slate',0,w,.001,.087,0,.228)
        p('pearl',-.016,w+.017,-.114,.237,height-.14,height+.036)
        side.panel('pearl',0,43.114-x,.001,.119,height-.14,height+.036)
        side.panel('slate',0,43.11-x,.002,.044,0,.235)
        if i==1:
            # Timber shutters below a covered room for drying nets.
            p('oak',.117,w-.127,.008,.041,.088,2.719)
            for j in range(5):
                u=.17+j*.56
                p('pine',u,u+.514,.038,.153,.156,2.176)
                p('oak',u+.048,u+.462,.146,.169,.257,.867)
                for z in (1.021,1.967):
                    p('brass',u+.043,u+.466,.15,.179,z,z+.031)
            f.louvre(1.55,2.212,2.758,.548,'oil')
            f.roof(.065,3.089,2.918,.844,'slate')
            f.light(1.58,3.768,1.542,1.468,3,'pine')
            for u in (.504,2.662):f.louvre(u,3.76,.446,1.499,'oil')
            f.roof(.07,w-.066,5.606,.49,'tin')
            side.light(.522,3.844,.554,1.138,1,'pine',False,True)
            # Return facing the bend in the delivery lane.
            end=Face(g,43.1,a,(0,-1))
            end.light(4.803,3.739,2.28,1.465,4,'pine',False,True)
            end.light(1.771,4.235,1.101,.944,2)
            end.roof(3.383,6.137,5.441,.67,'tin')
            end.louvre(5.071,1.031,1.211,1.071,'pine')
        elif i==2:
            # A later enamel refit, narrow door and a small service window.
            p('oil',.141,1.139,.002,.038,.051,2.669)
            f.light(.641,1.064,.764,1.366,2,'pine',True,True)
            f.light(2.122,1.048,1.582,1.399,3,'iron',True)
            f.roof(.041,w-.061,2.89,1.051,'strip')
            f.light(1.553,3.493,2.351,1.813,5,'pearl',False,True)
            f.balcony(.069,w-.074,3.094,.68,13,'iron')
            f.pots(1.908,3.105,.391)
            side.louvre(.571,1.647,.598,.683,'oil')
            side.cooler(.554,4.334)
        elif i==3:
            # The old shop has turned into a residence. A covered timber
            # gallery now carries brass rails and folded bamboo screens.
            f.light(1.096,.888,1.441,1.538,3,'oak',True,True)
            # A worn beam just above the pane carries the bamboo roll.
            p('oak',.123,3.761,.003,.174,2.671,2.825)
            p('oxide',2.134,3.527,.005,.035,.042,2.684)
            for u in (2.49,3.164):
                f.louvre(u,1.008,.554,1.417)
                p('oak',u-.262,u+.261,.036,.151,.115,.939)
                pull=u+(.217 if u<2.8 else -.217)
                f.rod('brass',(pull,.184,.853),(pull,.184,1.163),.022)
                for z in (.88,1.128):
                    f.rod('brass',(pull,.084,z),(pull,.199,z),.016)
            f.balcony(.061,w-.094,3.036,.816,15,'oak')
            f.light(1.912,3.447,2.986,1.845,6,'oak',True)
            for u in (.241,1.936,3.612):
                p('oak',u-.048,u+.048,.686,.782,3.017,5.824)
            f.roof(.006,w-.022,5.964,1.018,'pine')
            for j,end in enumerate((4.141,4.841)):
                u=.323+j*1.693
                p('canvas',u,u+1.524,.754,.8,end,5.61)
                f.rod('oak',(u,.8,end),(u+1.523,.8,end),.032)
                for s in (u+.148,u+1.375):
                    p('pine',s,s+.018,.796,.816,end,5.65)
            for c in (1.051,2.817):
                f.light(c,6.618,1.245,1.554,2,'oil',False,True)
            side.pipe(.272,height)
            for h in (1.739,4.304,7.144):
                side.louvre(.726,h,.459,.729,'oil')
        else:
            # River corner. Short return balcony, patched shutter, a blue
            # stair enclosure and hooked laundry pole open to the wind.
            p('shut',.233,2.349,.011,.111,.022,2.592)
            p('indigo',.174,2.426,.101,.161,2.46,2.764)
            for s in (.191,2.387):
                p('iron',s-.057,s+.056,.082,.162,.018,2.566)
            p('iron',.236,2.342,.088,.141,.093,.144)
            p('indigo',2.519,3.754,.003,.029,.022,2.756)
            f.light(3.144,.922,.924,1.635,2,'iron',False,True)
            f.balcony(.016,w+.025,3.058,.841,15,'oil')
            f.light(1.954,3.568,3.03,1.826,6,'oil')
            f.laundry(.286,3.616,4.867,.788)
            f.light(1.091,6.528,1.392,1.541,3,'tin',False,True)
            f.light(2.716,6.86,.871,1.191,2,'tin')
            f.cooler(2.65,5.97)
            f.roof(.164,3.634,8.393,.674,'tin')
            side.light(1.635,1.143,2.406,1.306,4,'iron',True,True)
            side.light(1.605,3.612,2.357,1.534,4,'oil')
            side.balcony(.018,3.221,3.06,.581,12,'oil')
            side.pots(1.187,3.069,.29)
            side.louvre(2.371,6.722,.978,1.241,'oil')
            side.light(.943,6.587,1.069,1.497,2,'tin')
            side.pipe(3.198,height)
            side.roof(.166,3.118,8.264,.616,'slate')
            p('indigo',2.066,3.745,-2.877,-.524,8.76,9.879)
            p('sand',1.922,3.907,-3.031,-.344,9.821,9.939)
        f.pipe(.094 if i!=1 else 3.044,height-.019)
        # A flush drainage strip catches runoff along each setback.
        p('slate',.04,w-.04,.083,.328,-.032,.009)
        p('sand',.03,w-.03,.325,.388,-.024,.014)
        for j in range(5):
            t=.047+(w-.094)*j/5
            p('sand',t,t+.014,.087,.325,.008,.011)
        for j in range(9):
            t=.146+j*.041
            p('ink',t,t+.024,.113,.302,.008,.013)
    # The exposed end wall at the turn is shared with the old loading
    # lane. Keep the clearance for carts at its foot and along the return.
    corner=Face(g,34.4,33.32,(0,1))
    c=corner.panel
    c('cream',.006,4.195,.002,.026,.021,8.825)
    c('slate',.004,4.199,.009,.099,0,.279)
    c('oil',.26,1.718,.026,.098,.033,2.516)
    corner.louvre(.984,1.661,1.213,.752,'pine')
    corner.light(2.846,.962,1.301,1.38,3,'iron',False,True)
    corner.roof(.046,4.137,2.992,.694,'slate')
    corner.light(2.046,3.61,3.082,1.607,6,'oil',False,True)
    corner.roof(.214,3.779,5.547,.582,'strip')
    corner.light(1.194,6.572,1.016,1.517,2,'pine')
    corner.louvre(2.991,6.781,1.016,1.318,'oil')
    corner.cooler(1.173,5.83)
    corner.pipe(3.954,8.753)
    c('pearl',-.012,4.218,.006,.227,8.633,8.851)
    points,polys,keys=[],[],[]
    for name in list(g.parts):
        if not name.startswith('Quay_'):continue
        vs,fs=g.parts.pop(name)
        offset=len(points)
        points.extend(vs)
        polys.extend(tuple(k+offset for k in face) for face in fs)
        keys.extend([name.split('_')[1]]*len(fs))
    tree=BVHTree.FromPolygons(points,polys)
    for x,a,b,n,style in g.QUAY_HOMES:
        assert all(tree.ray_cast((x-.98,t,g.LOW+1.62),(1,0,0),1.1)[0]
                   for t in (a+.12,(a+b)*.5,b-.12))
    g.put('Quay_Wood',points,polys)
    return contact_colours(tree,keys,paints,'Quay')
