"""Build a static three-depth reflection field plus tileable linear wave slopes.

World coordinates are x, depth along the river sightline, and height above
the quay. Water level is -1.02 m. Sky is left transparent for the player
shader. No screen-space history, camera texture or per-frame CPU updates.
"""
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

from daylight import SUN
from geometry import groups


def waves():
    rng = np.random.default_rng(1917)
    v, u = np.meshgrid(np.fft.fftfreq(256)*256, np.fft.fftfreq(256)*256, indexing="ij")
    bands = []
    for angle, width, mean in ((.47, .47, 10), (-.41, .69, 16)):
        along = v*np.cos(angle) + u*np.sin(angle)
        side = u*np.cos(angle) - v*np.sin(angle)
        k = np.hypot(along, side/width)
        power = np.exp(-.5*((k-mean)/(.61*mean))**2) / (1+.011*k*k)
        field = np.fft.fft2(rng.standard_normal(u.shape))*power
        for axis in (u, v):
            slope = np.fft.ifft2(field*axis*1j).real
            bands.append(slope*(.158/slope.std())+.5)
    return np.uint8(np.clip(np.stack(bands, axis=2), 0, 1)*255+.5)


def capture(names, origins, rays, distant=False):
    pos, faces, tints = [], [], []
    base = 0
    for (name, kind), (p, n, attrs, idx) in groups.items():
        if kind or not names(name):
            continue
        pts = np.array(p, "f")
        ff = np.array(idx, "i").reshape(-1, 3)
        normals = np.array(n, "f")[ff[:, 0]]
        mat = np.array(attrs, "f")[ff[:, 0]]
        value = (mat[:, 4:7]/255)**2.2
        cosine = np.clip(normals @ SUN, 0, 1)
        value *= (.33 + 1.54*cosine[:, None])
        value[mat[:, 2] == -5] *= 2.2
        if distant:
            value = .85*value + np.float32([.054, .074, .092])
        pos.append(pts)
        tints.append(value)
        faces.append(ff+base)
        base += len(pts)
    colors = np.zeros((len(rays), 4), dtype="f")
    if not pos:
        return colors
    world = EmbreeScene()
    mesh = TriangleMesh(world, np.vstack(pos), np.vstack(faces))
    hits = world.run(origins, rays)
    selected = hits >= 0
    colors[selected, :3] = np.vstack(tints)[hits[selected]]
    colors[selected, 3] = 1
    return colors


def bake(folder):
    v, u = np.mgrid[:256, :2048].astype("f")
    angle = ((u+.5)/2048-.5)*(2*np.pi)
    rays = np.dstack((np.sin(angle), np.cos(angle), (v+.5)*(.6/256))).reshape(-1, 3)
    origins = np.broadcast_to(np.float32([5, 33, -1.02]), rays.shape).copy()
    bank = capture(lambda k: k.startswith("Far"), origins, rays, True)

    def plane(take, left, extent, start, direction, height):
        v, u = np.mgrid[:128, :2048].astype("f")
        positions = np.dstack((left+extent*(u+.5)/2048, np.full_like(u, start),
                               height*(v+.5)/128-1.02)).reshape(-1, 3)
        return capture(take, positions, np.broadcast_to(
            np.float32([0, direction, 0]), positions.shape).copy())

    launch = plane(lambda k: k == "Launch", -13, 34, 48, 1, 9)
    wall = plane(lambda k: not k.startswith("Far") and k != "Launch", -23, 53, 29.8, -1, 17)
    atlas = np.vstack((bank, launch, wall))
    atlas[:, :3] = np.sqrt(atlas[:, :3]/2.5)
    with (folder / "river.bin").open("wb") as file:
        file.write(np.uint8(np.clip(atlas, 0, 1)*255+.5).tobytes())
        file.write(waves().tobytes())
    print("River coverage", *(round(float(a[:, 3].mean()), 3) for a in (bank, launch, wall)))
