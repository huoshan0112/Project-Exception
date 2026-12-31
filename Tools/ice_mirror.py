"""Measure mirror motion from paired IceRoom captures. No image rewriting."""
from pathlib import Path
import argparse
import numpy as np
from PIL import Image

# Keep the mirror frame out of the reflected content samples. The frame is
# geometry in the main view and should not lose sharpness with the new filter.
BOXES = (
    ((373, 269, 925, 455), (338, 466, 956, 488)),
    ((576, 328, 1035, 458), (551, 302, 567, 480)),
)


def read(root, view, mode):
    frames = []
    for i in range(15):
        with Image.open(root / f"edge-{view}-{mode}-{i:02}.png") as img:
            if img.size != (1280, 720):
                raise ValueError("Expected 720p input")
            frames.append(np.array(img.convert("L"), dtype=np.float32))
    return frames


def sample(img, x, y, step):
    # Eye pitches up 13 degrees. Undo the pitch, rotate in world space,
    # restore pitch, and project pixel centres to the moving camera.
    f = 360 / np.tan(np.deg2rad(59 / 2))
    u, v = (x-639.5)/f, (359.5-y)/f
    a = np.deg2rad(-13)
    c, s = np.cos(a), np.sin(a)
    wy, wz = c*v-s, s*v+c
    b = np.deg2rad(step*.06)
    bx = np.cos(b)*u - np.sin(b)*wz
    bz = np.sin(b)*u + np.cos(b)*wz
    depth = c*bz-s*wy
    px = 639.5 + f*bx/depth
    py = 359.5 - f*(c*wy+s*bz)/depth
    j, i = np.floor(py).astype(int), np.floor(px).astype(int)
    dx, dy = px-i, py-j
    return ((1-dy)*((1-dx)*img[j, i]+dx*img[j, i+1])
            + dy*((1-dx)*img[j+1, i]+dx*img[j+1, i+1]))


def compare(root, view):
    sweep = read(root, view, "sweep")
    travel = read(root, view, "travel")
    values = []
    for x0, y0, x1, y1 in BOXES[view]:
        y, x = np.mgrid[y0:y1, x0:x1]
        aligned = [sample(im, x, y, i-7) for i, im in enumerate(sweep)]
        change = np.array([im[y, x] for im in travel])
        if np.array_equal(change[0], change[-1]) or np.array_equal(sweep[0], sweep[-1]):
            raise ValueError("Frozen view")
        image = sweep[7][y, x]
        contrast = sum(np.abs(np.diff(image, axis=a)).mean() for a in (0, 1))
        # Travel has parallax, so report its second differences separately.
        # They include real edge movement and are not a flicker measurement.
        values.append((np.std(aligned, axis=0).mean(), contrast,
                       np.abs(np.diff(change, n=2, axis=0)).mean()))
    return np.array(values)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("raw", type=Path)
    parser.add_argument("filtered", type=Path)
    args = parser.parse_args()
    print("view region     luminance SD / edge contrast / moving second difference")
    for view in range(2):
        raw = compare(args.raw, view)
        current = compare(args.filtered, view)
        for i, region in enumerate(("glass", "frame")):
            print(view, region, raw[i].round(3), current[i].round(3), (current[i]/raw[i]).round(3))
        if current[0, 0] >= raw[0, 0] or current[0, 1] < raw[0, 1]*.88:
            raise SystemExit("Reflection movement or detail regression")
        if current[1, 1] < raw[1, 1]*.92 or current[1, 0] > raw[1, 0]*1.05:
            raise SystemExit("Frame movement or detail regression")
        if view == 0 and current[1, 0] > raw[1, 0]*.60:
            raise SystemExit("Bottom edge still unstable")
    print("ICE_MIRROR_OK")
