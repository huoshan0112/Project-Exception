"""Draw plan and section linework by slicing the shipped FBXs in Blender 4.5.

Run in a clean background session with -- <destination>.  Metres, Blender
X/Y height Z, corresponding to Unity X/Z height Y. No game assets are edited.
"""
import sys
from collections import defaultdict
from html import escape
from pathlib import Path

import bpy
import numpy as np

assets = Path(__file__).resolve().parents[1]/'Game'/'Assets'
out = Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(parents=True, exist_ok=True)

# These five meshes replace the corresponding walls in IceTeaRoom.cs.
renewed = {'Shell_'+name for name in ('Paint','Glaze','Jade','Tile','Dark')}
ink, stone, sea, red = '#142f35', '#466565', '#02766d', '#ad4b28'


def models(tea):
    if tea:
        files = ['IceRoom','TeaShell','JiangwanTea','JiangwanHouse','StudioStreet']
    else:
        files = ['JiangwanFerry']
    for asset in files:
        path = assets/('IceRoom' if asset=='IceRoom' else 'Resources')/(asset+'.fbx')
        bpy.ops.wm.read_factory_settings(use_empty=True)
        result = bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False,use_custom_normals=False)
        assert 'FINISHED' in result, asset
        bpy.context.view_layer.update()
        for o in bpy.context.scene.objects:
            name = o.name
            zone = name.split('_')[0]
            if o.type!='MESH' or 'Collision' in name: continue
            if asset=='IceRoom' and (name in renewed or zone in
                    ('Frontage','Pavement','Tenants','Trees','Fascia','FarBlocks',
                     'StreetBackdrop','Cycle','Waiting','Laundry','Lighting','Cloth')): continue
            if asset=='TeaShell' and name not in renewed: continue
            if asset=='StudioStreet' and zone!='Fascia': continue
            if asset=='JiangwanFerry' and zone in ('Fig','PierTenancies','LowerOffice','Incline'): continue
            if name.endswith(('_Glass','_Glaze')): group='window'
            elif zone in ('PassengerHall','TeaShell','Shell','UpperTea','Bow','WestPlatform',
                          'CurvedSteps','TeaStair','InnerStair','Square','Arcade','House',
                          'FerryTrim','Clock','HighStreet','LowerMarket','Floor'): group='shell'
            else: group='detail'
            m=o.data
            coords=np.empty(len(m.vertices)*3,np.float32)
            m.vertices.foreach_get('co',coords)
            trans=np.asarray(o.matrix_world)
            xyz=coords.reshape(-1,3) @ trans[:3,:3].T + trans[:3,3]
            m.calc_loop_triangles()
            indices=np.empty(len(m.loop_triangles)*3,np.int32)
            m.loop_triangles.foreach_get('vertices',indices)
            yield group,zone,xyz[indices.reshape(-1,3)]


def trace(tri,axis,level):
    """Intersect triangles with a plane, counting coplanar edges once."""
    height=tri[:,:,axis]-level
    active=(height.min(axis=1)<0) & (height.max(axis=1)>=0)
    h=height[active]
    if not len(h): return ()
    pts=tri[active]
    a,b=np.where((h<0)!=np.roll(h<0,-1,axis=1))
    c=(b+1)%3
    t=h[a,b]/(h[a,b]-h[a,c])
    return (pts[a,b]+(pts[a,c]-pts[a,b])*t[:,None]).reshape(-1,2,3)


def line(x0,y0,x1,y1,col=stone,w=1,extra=''):
    return f'<path d="M{x0:g} {y0:g}L{x1:g} {y1:g}" stroke="{col}" stroke-width="{w}" {extra}/>'


def label(x,y,s,size=17,col=ink,weight=400,anchor='start'):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{col}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')


def short_paths(data):
    # Quantise to a tenth of a page pixel. Segment pairs in wall faces
    # become one line. Avoid a pile of overlapping strokes on cornices.
    horizontal, vertical=defaultdict(list),defaultdict(list)
    segments=set()
    for x,y,u,v in data:
        if y==v: horizontal[y].append(sorted((x,u)))
        elif x==u: vertical[x].append(sorted((y,v)))
        else: segments.add((x,y,u,v) if x<u else (u,v,x,y))
    for flip,rows in enumerate((horizontal,vertical)):
        for pos,pairs in rows.items():
            ordered=sorted(pairs)
            start,end=ordered[0]
            for a,b in ordered[1:]:
                if a<=end+1:
                    end=max(end,b)
                else:
                    segments.add((pos,start,pos,end) if flip else (start,pos,end,pos))
                    start,end=a,b
            segments.add((pos,start,pos,end) if flip else (start,pos,end,pos))
    return ''.join(f'M{x} {y}L{u} {v}' for x,y,u,v in sorted(segments) if abs(u-x)+abs(v-y)>3)


class Cut:
    def __init__(self,n,title,subtitle,axis,level,ax,ay,center,height,scale,flip=False):
        self.n,self.title,self.subtitle=n,title,subtitle
        self.axis,self.level=axis,level
        self.ax,self.ay=ax,ay
        self.center,self.height=center,height
        self.scale,self.flip=scale,flip
        self.data=defaultdict(set)
        self.x=64+822*(n%2)
        self.y=170+535*(n//2)
        self.middle=self.x+390,self.y+263

    def project(self,u,v):
        x,y=self.middle
        return x+(u-self.center)*self.scale,y+(v-self.height)*self.scale*(1 if self.flip else -1)

    def add(self,key,tri,at=None):
        seg=trace(tri,self.axis,self.level if at is None else at)
        if not len(seg):return
        xs,ys=self.project(seg[:,:,self.ax],seg[:,:,self.ay])
        x,y=self.middle
        inside=(xs.max(axis=1)>x-380)&(xs.min(axis=1)<x+380)&(ys.max(axis=1)>y-180)&(ys.min(axis=1)<y+180)
        arr=np.stack((xs,ys),axis=2)[inside].reshape(-1,4)
        self.data[key].update(map(tuple,np.rint(arr*10).astype(int).tolist()))

    def draw(self,tea):
        x,y=self.x,self.y
        assert len(self.data['shell'])>12,(self.title,self.data.keys())
        view=f'cut{self.n}'
        body=[line(x,y,x+782,y,ink,1.6),label(x,y+39,f'0{self.n+1}',24,red,700),
              label(x+56,y+39,self.title,24,ink,700),
              label(x+781,y+39,('↑  +Z' if tea else '→  +Z') if self.n<2 else '地坪标高  /  m',16,stone,400,'end'),
              f'<clipPath id="{view}"><rect x="{x+10}" y="{y+83}" width="760" height="360"/></clipPath>',
              f'<g clip-path="url(#{view})">']
        for i in range(-40,65,2):
            a,b=self.project(i,i)
            if x<a<x+780:body.append(line(a,y+82,a,y+444,'#d6ded6',.65))
            if y+82<b<y+444:body.append(line(x,b,x+780,b,'#d6ded6',.65))
        for key,col,w in [('deck','#73a69b',20),('furniture','#879696',8),('detail',stone,8),('shell',ink,15),('window',sea,20)]:
            d=short_paths(self.data[key])
            if d:body.append(f'<path transform="scale(.1)" d="{d}" fill="none" stroke="{col}" stroke-width="{w}"/>')
        guide='stroke-dasharray="9 5 2 5"'
        if self.n<2:
            # Reference the actual section cuts in both floor plans.
            sx,sy=self.project(-9,5.64) if tea else self.project(39.52,24.6)
            body += [line(x+28,sy,x+746,sy,red,1.1,guide),
                     line(sx,y+108,sx,y+425,red,1.1,guide)]
            if tea:
                u,v=self.project(-8.995,8.575)
                body.append(f'<rect x="{u-36:g}" y="{v-34:g}" width="72" height="68" fill="#1a9e8b" opacity=".1"/>')
                body.append(label(u,v+5,'天井',15,sea,700,'middle'))
            elif self.n==1:
                u,v=self.project(44.34,24.55)
                body.append(label(u,v-18,'挑空',16,sea,700,'middle'))
            body.append('</g>')
            for u,v,reference in [(x+21,sy,'03'),(x+760,sy,'03'),(sx,y+90,'04'),(sx,y+441,'04')]:
                body += [f'<circle cx="{u:g}" cy="{v:g}" r="14" fill="{red}"/>',
                         label(u,v+5,reference,13,'#ffffff',700,'middle')]
        else:
            for z in ((0,4.06) if tea else (-3.36,0)):
                _,sy=self.project(0,z)
                body.append(line(x+10,sy,x+770,sy,red,.9,guide))
                body.append(f'<rect x="{x+14}" y="{sy-21:g}" width="61" height="20" fill="#f7f6ee"/>')
                body.append(label(x+18,sy-6,'±0.00' if z==0 else f'{z:+.2f}',15,red,700))
            body.append('</g>')
        body.append(label(x,y+484,self.subtitle,17,stone))
        for i in range(5):
            body.append(line(x+781-(5-i)*self.scale,y+478,x+781-(4-i)*self.scale,
                             y+478,ink if i%2==0 else '#a7b5af',7))
        body.append(label(x+770-5*self.scale,y+484,'5 m',14,stone,400,'end'))
        return '\n'.join(body)


def sheet(tea):
    if tea:
        slug='tea'
        title='岭南冰室'
        caption='旧宅沿街开店，过侧门见天井。楼上回廊挑在送货巷上方。'
        notes='平面向上为场景 +Z　·　首层地坪 ±0.00 m　·　二层 +4.06 m　·　天井净开口 3.31 × 3.11 m'
        cuts=[
            Cut(0,'首层平面   /   +1.22 m','右侧为临街餐厅，左侧为围井后翼。侧门在两厅之间。',2,1.22,0,1,-6.4,4.76,23),
            Cut(1,'二层平面   /   +5.38 m','旧客房面向骑楼。西侧折返楼梯连到环廊。',2,5.38,0,1,-6.4,4.76,23),
            Cut(2,'穿过侧门   /   Z = 5.64 m','左为后翼，右为旧餐厅。两层跨过同一条墙线。',1,5.64,0,2,-6.4,4.94,32),
            Cut(3,'纵切天井   /   X = −9.00 m','向右深入后巷。天井贯穿两层，中间保留露天采光。',0,-9,1,2,8.43,3.93,39)]
    else:
        slug='ferry'
        title='江湾旧轮渡大楼'
        caption='乘客从上街平进二楼。弧梯顺着楼身下街，推车从缓坡绕行。'
        notes='平面向右为场景 +Z　·　下街 −3.36 m　·　上街 ±0.00 m　·　剖面中两层之间为候船厅挑空'
        cuts=[
            Cut(0,'下街平面   /   −2.02 m','左为弧梯和下街，右侧为候船区及码头方向。',2,-2.02,1,0,38.58,24.62,22,True),
            Cut(1,'上街平面   /   +1.32 m','上方为西廊。弧窗后可沿二楼廊道折入大厅。',2,1.32,1,0,38.58,24.62,22,True),
            Cut(2,'纵切钟座   /   X = 24.60 m','从左至右为阶脚、钟座、候船厅及临江窗。',0,24.6,1,2,38.24,1.87,25),
            Cut(3,'横切上街入口   /   Z = 39.52 m','从左至右为西廊、上层入口、内楼梯及下街铺面。',1,39.52,0,2,24.71,1.94,28)]
    for group,zone,tri in models(tea):
        for cut in cuts:
            cut.add(group,tri)
            if cut.n==1 and zone in ('TeaShell','UpperTea','Bow','PassengerHall'):
                cut.add('deck',tri,3.937 if tea else -.128)
            if cut.n==0 and (zone.startswith('Table') or zone in ('FamilyRoom','Seating','TicketOffice')):
                cut.add('furniture',tri,.729 if tea else -2.935)
    board=['<svg xmlns="http://www.w3.org/2000/svg" width="1732" height="1350" viewBox="0 0 1732 1350">',
           f'<title>{title} · 江湾旧城模型实切</title>',
           '<rect width="1732" height="1350" fill="#f7f6ee"/>',
           '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">',
           label(64,55,'未至之日    /    江湾旧城    　     建筑实切图',18,sea,700),
           label(64,119,title,42,ink,700),label(1667,57,'JW4    /    01' if tea else 'JW4    /    02',18,sea,700,'end'),
           label(1667,114,caption,22,ink,400,'end')]
    for cut in cuts:board.append(cut.draw(tea))
    board.extend([line(64,1238,1668,1238,ink,1.5),label(64,1278,notes,18,ink,700),
                  label(64,1314,'从 FBX 可见网格切取，网格间距 2 m。浅绿线补示上层楼板，灰线含低处家具。省略部分环境与运行时物件。可见线不等于通行边界。',16,stone),
                  line(1337,1283,1374,1283,ink,3),label(1383,1289,'主体',16),
                  line(1451,1283,1488,1283,sea,3),label(1497,1289,'玻璃与釉面',16),
                  '</g></svg>'])
    (out/('jiangwan-'+slug+'-cuts.svg')).write_text('\n'.join(board)+'\n',encoding='utf-8',newline='\n')
    print('SECTIONS',slug,[sum(len(v) for v in c.data.values()) for c in cuts])


if __name__=='__main__':
    sheet(True)
    sheet(False)
