"""Check transient brightness peaks during a pure camera rotation.

Read actual camera bases and bottom-up luma exported by JiangwanLanding. A
pixel is marked only when it lies outside the range of all four neighbouring
samples in BOTH adjacent frames, after projecting its ray into each frame.
This is deliberately conservative at edges. Moving water, TAA sample shifts
and specular glints can also produce peaks. This cannot certify absence of
visible shimmer or compensate a translating camera.
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from compare_edges import SITES, read_capture

W, H = 1280, 720
N = 21


def read_poses(folder):
    poses = {site: [] for site in SITES}
    with (folder / "poses.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        if next(rows) != ("view,index,x,y,z,rightX,rightY,rightZ,upX,upY,upZ,"
                          "forwardX,forwardY,forwardZ,fov").split(","):
            raise ValueError("Unexpected camera header")
        for site, index, *values in rows:
            v = np.asarray(values, dtype=float)
            if len(v) != 13 or not np.isfinite(v).all() or len(poses[site]) != int(index):
                raise ValueError(f"Bad pose {site} {index}")
            axes = v[3:12].reshape(3, 3)
            if not np.allclose(axes @ axes.T, np.eye(3), atol=2e-6) or abs(v[-1]-68) > 1e-4:
                raise ValueError("Invalid basis or FOV")
            poses[site].append((v[:3], axes, v[-1]))
    for site, run in poses.items():
        if len(run) != N:
            raise ValueError(f"Missing poses at {site}")
        for i, (origin, basis, fov) in enumerate(run):
            if np.linalg.norm(origin - run[0][0]) > 1e-5:
                raise ValueError("Camera translation requires depth")
            angle = np.radians(i * .025)
            a, b = np.cos(angle), np.sin(angle)
            yaw = np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]])
            if not np.allclose(basis, run[0][1] @ yaw.T, atol=7e-6, rtol=0):
                raise ValueError(f"Unexpected turn at {site} {i}")
    return poses


def footprint(source, target, x, y, focal, width, height):
    # Column rays are in local right/up/forward coordinates. A pixel centre
    # is at index + .5. Pixel rows increase upwards in the player's buffer.
    rot = target @ source.T
    den = rot[2, 0]*x + rot[2, 1]*y + rot[2, 2]*focal
    if den.min() <= 0:
        raise ValueError("Point behind camera")
    u = (width-1)/2 + focal * (rot[0, 0]*x + rot[0, 1]*y + rot[0, 2]*focal) / den
    v = (height-1)/2 + focal * (rot[1, 0]*x + rot[1, 1]*y + rot[1, 2]*focal) / den
    a, b = np.floor(u).astype("i"), np.floor(v).astype("i")
    inside = (a >= 0) & (a < width-1) & (b >= 0) & (b < height-1)
    start = np.where(inside, b*width + a, 0)
    return start, inside


def envelope(frame, footprint):
    start, inside = footprint
    a = frame.ravel()
    width = frame.shape[1]
    lo, hi = a[start], a[start]
    for offset in (1, width, width+1):
        sample = a[start+offset]
        lo = np.minimum(lo, sample)
        hi = np.maximum(hi, sample)
    return lo, hi, inside


def excess(current, prev, following):
    lo = np.minimum(prev[0], following[0]).astype("i2")
    hi = np.maximum(prev[1], following[1]).astype("i2")
    mask = prev[2] & following[2]
    return np.where(mask, np.maximum(current-hi, lo-current), 0), mask


def read_frames(folder, site):
    for i in range(N):
        path = folder / f"{site}-{i:02}.luma"
        data = np.fromfile(path, dtype="u1")
        if data.size != W*H or data.mean() < 1:
            raise ValueError(f"Bad frame {path}")
        yield data.reshape(H, W)

def locate(landing):
    # Keep Embree optional for reading the brightness reports alone.
    from trace_edges import read_mesh, TriangleMesh, EmbreeScene
    from contextlib import redirect_stdout
    with redirect_stdout(sys.stderr):
        points, tris, names = read_mesh(landing / "landing.bin")
    world = EmbreeScene()
    mesh = TriangleMesh(world, points[:, :3].copy(), tris)

    def report(site, candidates):
        if not candidates:
            return
        # Unity uses Y up. The construction files and Embree use Z up.
        rays = np.vstack(candidates).astype("f")
        start, direction = rays[:, [0, 2, 1]].copy(), rays[:, [3, 5, 4]].copy()
        hits = world.run(start, direction, output=1)
        summary = Counter()
        for i, tri in enumerate(hits["primID"]):
            if not 0 <= tri < len(tris):
                summary["sky"] += 1
                continue
            key = names[tri], int(points[tris[tri, 0], 3])
            summary[key] += 1
        print(site, "opaque candidates", summary.most_common(8), file=sys.stderr)

    return report


def inspect(folder, site, run, metrics, locate_hits=None):
    frames = list(read_frames(folder, site))
    delta = np.abs(np.diff(np.stack(frames).astype("i2"), axis=0))
    # The saved bytes must reproduce this player's original unaligned pan report.
    values = [delta.mean(), 100*(delta > 12).mean(), 100*(delta > 32).mean()]
    if not np.allclose(values, list(map(float, metrics[-3:])), rtol=0, atol=.000006):
        raise ValueError(f"Mismatched frames and report at {site}")
    del delta
    y, x = np.ogrid[:H, :W]
    x, y = x-(W-1)/2, y-(H-1)/2
    focal = .5*H / np.tan(np.radians(.5*run[0][2]))
    samples = over = large = 0
    peaks, candidates = [], []
    for i in range(1, N-1):
        def adjacent(j):
            area = footprint(run[i][1], run[j][1], x, y, focal, W, H)
            return envelope(frames[j], area)
        d, valid = excess(frames[i], adjacent(i-1), adjacent(i+1))
        samples += np.count_nonzero(valid)
        over += np.count_nonzero(d > 12)
        large += np.count_nonzero(d > 32)
        if locate_hits:
            yy, xx = np.nonzero(d > 32)
            if len(xx):
                rays = np.column_stack((xx-(W-1)/2, yy-(H-1)/2, np.full(len(xx), focal))) @ run[i][1]
                rays /= np.linalg.norm(rays, axis=1, keepdims=True)
                candidates.append(np.column_stack((np.broadcast_to(run[i][0], rays.shape), rays)))
        row, col = np.unravel_index(d.argmax(), d.shape)
        peaks.append((int(d[row, col]), i, int(col), int(H-1-row)))
    if samples < .99*(N-2)*W*H:
        raise ValueError("Insufficient common view")
    if locate_hits:
        locate_hits(site, candidates)
    return [site, N-2, samples, over, large, *max(peaks)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--locate-after", type=Path, help="Landing directory of the second capture")
    args = parser.parse_args()
    rows = []
    for label, folder in (("before", args.before), ("after", args.after)):
        report = read_capture(folder)
        poses = read_poses(folder)
        report_hits = None
        if label == "before":
            baseline = poses
        elif args.locate_after:
            report_hits = locate(args.locate_after)
        for site in SITES:
            if not np.allclose(poses[site][0][0], baseline[site][0][0], atol=.001, rtol=0):
                raise ValueError(f"Different camera origin at {site}")
            if not np.allclose(poses[site][0][1], baseline[site][0][1], atol=.00001, rtol=0):
                raise ValueError(f"Different camera angles at {site}")
        for site in SITES:
            rows.append([label] + inspect(folder, site, poses[site], report[site, "pan"], report_hits))
    print("run,view,triplets,samples,excess_gt12,excess_gt32,peak,frame,x,y_from_top")
    for row in rows:
        print(",".join(map(str, row)))


if __name__ == "__main__":
    main()
