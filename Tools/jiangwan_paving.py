"""Bake the ferry streets in metres. Run from jiangwan_ferry in Blender.

The plan gets one continuous chart, so the granite does not restart at a
landing or on a ramp. Separate vertical charts follow the curved stair.
No light direction, pedestrians, vehicles or reflection is baked.
"""
from math import sin, cos, pi, atan2, hypot, sqrt
import numpy as np
from mathutils.bvhtree import BVHTree

SIZE = 2048
PLAN = 1232
DENSITY = 41
OX, OY = 14.2, 7.4
STONE = ('HighStreet_Stone', 'LowerMarket_Stone', 'CurvedSteps_Stone')
WALL, STAIR = 1248, 1696
SCALE = 87
ARC = 7*pi


def coords(name, face, p):
    x, y, z = p
    a, b, h = face.normal
    if name == STONE[2]:
        dx, dy = x - 24.6, 34 - y
        theta = atan2(dx, dy) + pi/2
        if abs(h) > .8:
            # The procession winds around a half circle. Each flight starts
            # on the same radial line as its handrail.
            return STAIR+19+(hypot(dx, dy)-5)*151, 48+theta*7*SCALE
        if abs(dx*a-dy*b) > 2.5:
            return WALL+(z+3.82)*100, 48+theta*7*SCALE
        return WALL+(z+3.82)*100, 48+hypot(dx, dy)*SCALE
    if abs(h) > .8:
        return (x-OX)*DENSITY, (y-OY)*DENSITY
    # Dressed stone under the upper lane and the riverside railing.
    # Keep full scale along the exposed 13 m east face of the high street.
    # The chart has 22 m of run. Longer, mostly buried faces use the full
    # available strip so that all vertices stay clear of the neighbouring UVs.
    if name == STONE[0] and abs(a) > .8:
        length = (y-12 if face.center.y < 34 else y-32)
        if face.center.y < 13.32:
            length = y-8
        run = 48+length*SCALE
    elif name == STONE[0]:
        run = 48+(x-14)*SCALE
    elif abs(a) > .8:
        run = 48+(y-8)*39
    else:
        run = 48+(x-14)*64
    return WALL+(z+3.94)*89, run


def chart(mesh):
    uv = mesh.uv_layers.active.data
    for face in mesh.polygons:
        for i in face.loop_indices:
            v = mesh.vertices[mesh.loops[i].vertex_index].co
            x, y = coords(mesh.name, face, v)
            assert 4 < x < SIZE-4 and 4 < y < SIZE-4, (mesh.name, v, x, y)
            uv[i].uv = (x/SIZE, y/SIZE)


def grid(w, h, step=1):
    return np.meshgrid(np.arange(.5, w, step, dtype=np.float32),
                       np.arange(.5, h, step, dtype=np.float32))


def interpolate(field, x, y):
    i, j = x.astype(int), y.astype(int)
    fx, fy = x-i, y-j
    return ((1-fy)*((1-fx)*field[j, i]+fx*field[j, i+1])+
            fy*((1-fx)*field[j+1, i]+fx*field[j+1, i+1])).astype(np.float32)


def noise(rng, px, py, width, height=None):
    x, y = px/width, py/(height or width)
    a = rng.standard_normal((int(y.max())+2, int(x.max())+2), dtype=np.float32)
    return interpolate(a, x, y)


def exposure(g, x, y):
    # Sample at ~14.6 cm intervals. Eight oblique rays and four upward rays
    # reach at most 1.24 m. Use the actual static furniture and architecture.
    vertices, faces = [], []
    for key, (vs, fs) in g.parts.items():
        if key == g.SOLID or key.endswith(('_Glass', '_Leaf')):
            continue
        start = len(vertices)
        vertices.extend(vs)
        faces.extend(tuple(k+start for k in f) for f in fs)
    tree = BVHTree.FromPolygons(vertices, faces)
    rays = []
    for i in range(12):
        a = 2*pi*i/8 if i < 8 else .33+2*pi*i/4
        h = .36 if i < 8 else .78
        r = sqrt(1-h*h)
        rays.append((cos(a)*r, sin(a)*r, h))
    px, py = grid(PLAN+12, SIZE+12, 6)
    def probe(u, v):
        if v < 13.32:
            z = -min(20, max(0, u-18.6))*.084
        elif u >= 38.6 and v < 33.32:
            z = -1.68-(v-13.32)*.084
        elif ((u < 17.6 and v < 52) or (u < 19.6 and 34 <= v < 52)
              or (u < 28.71 and v < 15.26)
              or (v < 21 and u < 25.123-(v-15.26)*1.759/5.74)):
            z = 0.
        else:
            z = g.LOW
        occlusion = 0.
        for direction in rays:
            d = tree.ray_cast((u, v, z+.043), direction, 1.24)[-1]
            if d is not None:
                occlusion += (1-d/1.24)**1.3
        return 1-.084*occlusion
    values = np.fromiter((probe(OX+a/DENSITY, OY+b/DENSITY)
                          for a, b in zip(px.flat, py.flat)), np.float32).reshape(px.shape)
    assert values.min() < .68 and values.max() > .98
    return np.clip(interpolate(values, (x-.5)/6, (y-.5)/6), .38, 1)


def paint(base, value, rust):
    # Inputs are sRGB. Save through Blender's Standard transform.
    rgb = np.stack([value+base[0]+rust, value+base[1]+rust*.33,
                    value+base[2]-rust*.82], axis=-1)
    return (np.clip(rgb, 8., 235.)/255.)**2.2


def stones(rng, x, y, width, height, joint):
    # Staggered courses, local chips and two different ends of the bevel.
    row = np.floor(y/height).astype(int)
    # Lay alternating courses, including cut blocks from the previous row.
    drift = rng.uniform(-.105, .105, 311).astype(np.float32)[row % 311]
    span = width*(1+drift)
    u = x/span+.5*(row % 2)+drift
    col = np.floor(u).astype(int)
    du, dv = (u-col)*span, y-row*height
    score = np.minimum(np.minimum(du, span-du), np.minimum(dv, height-dv))
    join = np.clip((joint+.011-score)/.023, 0, 1)
    rim = np.clip(1-np.abs(score-joint-.018)/.018, 0, 1)
    field = rng.uniform(-1, 1, (311, 271)).astype(np.float32)
    variation = field[row % 311, col % 271]
    tone = variation*8 - join*39 + rim*np.where(dv < height*.5, 9., 3.)
    return tone, field[(row+11) % 311, (col+6) % 271]*3.2


def flagstones(g, rng):
    px, py = grid(PLAN, SIZE)
    light = exposure(g, px, py)
    u, v = OX+px/DENSITY, OY+py/DENSITY
    grain = noise(rng, px, py, 1)
    uneven = noise(rng, px, py, 5)
    soak = noise(rng, px, py, 32)
    # Carts run lengthwise down both ramps. At the elbow and in front
    # of the clock the slabs run across the direction of travel.
    turn = (v < 13.32) | (v > 52)
    x, y = np.where(turn, u, v), np.where(turn, v, u)
    across = np.where(turn, v-11.07, np.where(u > 38.6, u-40.85, u-24.6))
    pitch = .41
    warp = uneven*.0032+grain*.0023
    value, rust = stones(rng, x+warp, across+warp+.205, .823, pitch, .009)
    # A dark trim band, paired worn wheel tracks and iron drain covers.
    lane = np.where(turn, v < 13.32, (u >= 38.6) & (v < 33.32))
    margin = np.abs(across)
    band = (margin > 1.435) & (margin < 1.845) & lane
    value[band] -= 21
    value += lane*(6*np.exp(-((margin-.45)/.097)**2)+3*soak)
    channel = lane & (margin > 1.921) & (margin < 2.084)
    value[channel] -= 25
    cover = channel & ((x+1.31) % 3.294 < .595)
    value[cover] = -57+np.where(x[cover] % .089 < .05, -21, 7)
    # Preserve a ring of narrow radial setts at the base of the bow.
    dx, dy = u-24.6, 34-v
    dist = np.hypot(dx, dy)
    apron = (dist < 7.57) & (v < 34)
    arc = np.arctan2(dx[apron], dy[apron])*7.27
    value[apron], rust[apron] = stones(rng, arc, dist[apron]-7, .163, .28, .009)
    value[apron] -= 15
    # One run of dressed kerbstones between the four houses and stalls.
    for front, start, end, _, _ in g.QUAY_HOMES:
        lip = (u > front-.553) & (v >= start) & (v < end) & (u < front)
        value[lip], rust[lip] = stones(rng, v[lip], front-u[lip], .744, .544, .012)
        value[lip] += 10
        edge = (np.abs(u-front+.573) < .028) & (v >= start) & (v < end)
        value[edge] -= 44
    grime = np.clip((1-light)*3+soak*.12-.12, 0, .87)
    value += uneven*3+grain*6+soak*3-19*grime
    rgb = paint((148, 139, 124), value, rust+grime*4)
    # Both trees use the same UV scale as the surrounding paving. The
    # root collars stay flush with the footpath. Do not bake sun direction.
    for index,(cx,cy,rx,ry,grade,n) in enumerate(g.FIG_BEDS):
        sel=(np.abs(u-cx)<rx*1.51)&(np.abs(v-cy)<ry*1.51)
        a=(u[sel]-cx)/rx
        b=(v[sel]-cy)/ry
        angle=np.arctan2(b,a)
        chips=grain[sel]
        patch=uneven[sel]
        r=np.hypot(a,b)+.012*patch+.005*chips
        # Pointing, loose hairline cracks and old stone lifted by roots.
        joint=np.abs(np.sin(n*.5*angle))
        apron=-8+6*np.sin(5*angle)+8*patch+9*chips-49*np.exp(-(joint/.155)**2)
        apron-=40*np.exp(-((r-.804)/.025)**2)+29*np.exp(-((r-1)/.025)**2)
        soil=(r<.797+patch*.013)
        cobbles=(r>=.797+patch*.013)&(r<1.014)
        damp=np.clip((1.249+.047*patch-r)*3.78,0,1)
        old=rgb[sel]
        apron_color=paint((158,144,119),apron,patch*5)
        earth=paint((118,92,65),16*chips+11*patch-12*(r<.531),4*chips)
        moss=np.clip(.211+.258*patch+.217*chips-.141*index,0,.779)*damp
        inside=np.where(soil[:,None],earth,np.where(cobbles[:,None],apron_color,old))
        inside*=1-damp[:,None]*np.where(cobbles,.103,.359)[:,None]
        inside=inside*(1-moss[:,None])+moss[:,None]*np.array([.063,.076,.021])
        assert soil.sum()>1400 and cobbles.sum()>750
        # Cracks start in a failed joint and fade out in the next course.
        for k in ((4,8,16) if index else (0,11,15,19)):
            t=2*pi*k/n
            along=a*np.cos(t)+b*np.sin(t)-.939
            sideways=b*np.cos(t)-a*np.sin(t)+.032*np.sin(along*15)+.008*chips
            line=np.clip(1-np.abs(sideways)/.022,0,1)*np.clip(1-along*1.78,0,1)*(along>=0)
            inside*=1-.559*line[:,None]
        rgb[sel]=inside
    return rgb*light[:, :, None]


def arch(rng):
    # Fourteen centimetres per step. Each pair of risers corresponds to
    # one course. The face continues across the 48 angular mesh slices.
    u, v = grid(STAIR-WALL, SIZE)
    h, s = u/100-.46, (v-48)/SCALE
    grit = noise(rng, u, v, 1)
    chips = noise(rng, u, v, 4)
    wash = noise(rng, u, v, 51, 8)
    stain = noise(rng, u, v, 107, 28)
    value, rust = stones(rng, s+chips*.005, h+grit*.002+chips*.003, .658, .28, .012)
    tide = np.clip(1-h*1.96+stain*.148+chips*.036, 0, 1)
    veils = np.maximum(0, wash+stain*.62-.23)
    value += grit*10+chips*4-31*tide-13*veils
    return paint((144, 134, 117), value, rust-4*tide+stain*3)


def treads(rng):
    u, v = grid(SIZE-STAIR, SIZE)
    w, row = (u-19)/151, (v-48)*48/(SCALE*ARC)
    seam = np.clip(1-np.abs(row-np.rint(row))/.037, 0, 1)
    grime = np.clip(1-np.minimum(w-.02, 2-w)*3, 0, 1)
    grain = noise(rng, u, v, 1)
    grit = noise(rng, u, v, 5)
    travel = 11*np.exp(-((w-1)/.54)**2)
    value = grain*8+grit*4+noise(rng, u, v, 23)*3+travel-grime*43-seam*44
    return paint((158, 151, 139), value, grit*3)


def bake(g, folder):
    import bpy
    folder.mkdir(parents=True, exist_ok=True)
    assert g.LOW == -3.36 and all(k in g.parts for k in STONE)
    rng = np.random.default_rng(96381)
    pixels = np.ones((SIZE, SIZE, 4), dtype=np.float32)
    pixels[:, :PLAN, :3] = flagstones(g, rng)
    pixels[:, PLAN:WALL, :3] = pixels[:, PLAN-1:PLAN, :3]
    pixels[:, WALL:STAIR, :3] = arch(rng)
    pixels[:, STAIR:, :3] = treads(rng)
    assert np.isfinite(pixels).all()
    image = bpy.data.images.new('Quay paving', width=SIZE, height=SIZE, alpha=False, float_buffer=True)
    image.pixels.foreach_set(pixels.ravel())
    scene = bpy.context.scene
    scene.view_settings.view_transform = 'Standard'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.color_depth = '8'
    scene.render.dither_intensity = 0
    image.save_render(filepath=str((folder/'JiangwanPaving.png').resolve()), scene=scene)
    return {key: chart for key in STONE}
