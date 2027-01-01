"""Locate repeated still-frame luma jumps against the same P2 build's opaque mesh.

Input is Unity's -glint -trace capture, in authoring coordinates (X, depth, height).
This reports candidates, not cause. Transparent layers, backfaces, specular light,
temporal jitter and occlusion at subpixel edges can change what the player sees.
"""
import argparse
from pathlib import Path
import struct

import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from compare_edges import SITES, read_capture


def read_mesh(path):
    vertices, faces, groups = [], [], []
    base = visible = collider = 0
    with path.open("rb") as f:
        magic, count = struct.unpack("<ii", f.read(8))
        if magic != 1805:
            raise ValueError("Wrong landing mesh revision")
        for _ in range(count):
            length, = struct.unpack("<i", f.read(4))
            if not 0 < length <= 4096:
                raise ValueError("Invalid group name")
            name = f.read(length).decode("ascii")
            kind, n, m = struct.unpack("<iii", f.read(12))
            if kind not in range(4) or not 3 <= n <= 3000000 or not 3 <= m <= 9000000 or m % 3:
                raise ValueError(f"Bad mesh header for {name}")
            stride = 3 if kind == 3 else 11
            buf = np.fromfile(f, "<f4", n * stride).reshape(n, stride)
            # Last four bytes of a rendered vertex are packed tint, not a float.
            if not np.isfinite(buf[:, :10]).all():
                raise ValueError(f"Nonfinite attributes in {name}")
            if kind != 3:
                visible += m // 3
                f.seek(4 * n, 1)  # packed lightmap UV
            else:
                collider += m // 3
            idx = np.fromfile(f, "<i4", m).reshape(m // 3, 3)
            if idx.min() < 0 or idx.max() >= n:
                raise ValueError(f"Indices outside {name}")
            if kind == 0:
                vertices.append(buf[:, [0, 1, 2, 8]].copy())
                faces.append(idx + base)
                groups.extend([name] * len(idx))
                base += n
        if f.read(1) or not vertices:
            raise ValueError("Invalid landing mesh payload")
    print(f"visible={visible} collider={collider} opaque={len(groups)}")
    return np.vstack(vertices), np.vstack(faces), groups


def check_stair(world):
    """From outside the lane, a ray must hit a tread, rail or masonry within 21 cm."""
    origins = np.array([(-6.18, 11 + i * .30 + .15, .025 + a * (4.2 - (i + .5) * .168 - .03))
                        for i in range(24) for a in (.01, .25, .5, .75, .93)], "f")
    directions = np.tile(np.float32([-1, 0, 0]), (len(origins), 1))
    distances = world.run(origins, directions, query="DISTANCE")
    misses = np.count_nonzero(~np.isfinite(distances) | (distances > .21) | (distances < 0))
    print(f"open under stair: {misses} of {len(origins)}")
    if misses:
        raise ValueError("Exposed lane flight has an open side")


def check_arches(verts, tris, names):
    """A vault returns inside its tiled pier, with a visible reveal on each side."""
    faces = tris[np.asarray(names) == "Ice"]
    plaster = verts[faces[verts[faces[:, 0], 3] == 0], :3]
    # Sample the ends of the spring line. The plaster used to
    # share the same depth as the front of the glazed tile.
    y = plaster[:, :, 1]
    vertical = np.ptp(y, axis=1) < .0001
    at_pier = (plaster[:, :, 0].max(axis=1) > -4.85) & (plaster[:, :, 0].min(axis=1) < -4.73)
    at_spring = (plaster[:, :, 2].max(axis=1) > 6.55) & (plaster[:, :, 2].min(axis=1) < 6.6)
    planes = y[vertical & at_pier & at_spring, 0]
    failed = []
    for i in range(6):
        offsets = planes - (-20 + i*3.45)
        depths = offsets[(offsets > -.01) & (offsets < .404)]
        if (not len(depths) or depths.min() < .04 or depths.max() > .354 or
                abs(depths.max() - depths.min() - .309) > .001):
            failed.append(i)
    if failed:
        raise ValueError(f"Arcade pier faces missing or overlapping at {failed}")
    print("six arcade reveals clear")


def trace(landing, check, limit, stair=False, arches=False):
    report = read_capture(check)
    verts, tris, names = read_mesh(landing / "landing.bin")
    if arches:
        check_arches(verts, tris, names)
    world = EmbreeScene()
    mesh = TriangleMesh(world, verts[:, :3].copy(), tris)
    if stair:
        check_stair(world)
    for site in SITES:
        file = check / (site + "-rays.csv")
        if not file.stat().st_size:
            if float(report[site, "still"][-1]) > 0:
                raise ValueError(f"Missing rays at {site}")
            print(site, "no peaks")
            continue
        rays = np.loadtxt(file, dtype="f", delimiter=",", ndmin=2, encoding="utf-8-sig")
        if (rays.shape[1] != 9 or not np.isfinite(rays).all() or
                (rays[:, 2] < 1).any() or (rays[:, 2] > 20).any()):
            raise ValueError(f"Invalid trace at {site}")
        start, direction = rays[:, 3:6].copy(), rays[:, 6:].copy()
        hits = world.run(start, direction, output=1)
        print(site, len(rays), "traced pixels")
        for i, tri in enumerate(hits["primID"][:limit]):
            x, y, jumps = map(int, rays[i, :3])
            if not 0 <= tri < len(tris):
                print(x, y, jumps, "no opaque hit")
                continue
            point = start[i] + hits["tfar"][i] * direction[i]
            print(x, y, jumps, names[tri], int(verts[tris[tri, 0], 3]), point.round(3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("landing", type=Path)
    parser.add_argument("check", type=Path)
    parser.add_argument("--limit", type=int, default=4)
    parser.add_argument("--stair", action="store_true", help="Test the exposed side of the 05B lane stairs")
    parser.add_argument("--arches", action="store_true", help="Verify the six arch returns at the ice cafe")
    args = parser.parse_args()
    trace(args.landing, args.check, args.limit, args.stair, args.arches)
