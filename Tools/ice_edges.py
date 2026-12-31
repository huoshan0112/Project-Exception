"""Compare an IceRoom -iceReview -iceEdges capture. Requires NumPy and Pillow."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image


# Coordinates in the central frame. Keep in sync with IceRoomWalk.Edges.
REGIONS = (
    {"grille": (830, 165, 904, 248), "spokes": (1037, 428, 1214, 594),
     "board": (483, 437, 598, 588), "wire": (246, 58, 797, 180)},
    {"menu": (340, 107, 964, 245), "tins": (516, 282, 912, 365),
     "machine": (682, 345, 928, 451), "fridge": (26, 294, 178, 584),
     "pastry": (225, 310, 504, 462)},
)
MODES = ("spatial", "previous", "current")


def read(path, scale=1):
    with Image.open(path) as image:
        if image.size != (1280 * scale, 720 * scale):
            raise ValueError(f"Incorrect capture size for {path}")
        return np.asarray(image.convert("L"), dtype=np.float32)


def align(image, x, y, step):
    # Pure yaw about the pupil. Transform centre-of-pixel rays into each view.
    f = 360 / np.tan(np.deg2rad(59 / 2))
    u, v = (x - 639.5) / f, (y - 359.5) / f
    theta = np.deg2rad(step * 0.06)
    sn, cs = np.sin(theta), np.cos(theta)
    z = u * sn + cs
    px = f * (u * cs - sn) / z + 639.5
    py = f * v / z + 359.5
    i, j = np.floor(px).astype(int), np.floor(py).astype(int)
    a, b = px - i, py - j
    return ((1 - b) * ((1 - a) * image[j, i] + a * image[j, i+1])
            + b * ((1 - a) * image[j+1, i] + a * image[j+1, i+1]))


def contrast(pixels):
    return sum(np.abs(np.diff(pixels, axis=axis)).mean() for axis in (0, 1))


def compare(root):
    values = []
    for view, boxes in enumerate(REGIONS):
        ref = read(root / f"edge-{view}-reference-07.png", 2)
        ref = ref.reshape(720, 2, 1280, 2).mean((1, 3))
        series = {mode: [read(root / f"edge-{view}-{mode}-{i:02}.png")
                         for i in range(15)] for mode in MODES}
        for name, (x0, y0, x1, y1) in boxes.items():
            y, x = np.mgrid[y0:y1, x0:x1]
            truth = ref[y, x]
            row = []
            for mode, frames in series.items():
                aligned = [align(frame, x, y, i-7) for i, frame in enumerate(frames)]
                if np.array_equal(frames[0][y, x], frames[-1][y, x]):
                    raise ValueError(f"Frozen sweep for {name} / {mode}")
                centre = frames[7][y, x]
                row.append([np.std(aligned, axis=0).mean(), np.mean(np.abs(np.asarray(aligned)-truth)),
                            contrast(centre) / contrast(truth)])
            values.append(row)
            print(f"{name:9}", np.array(row).T.flatten().round(3))
    return np.mean(values, axis=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print("Mean temporal stddev | Mean aligned MAE | Contrast ratio. Each in order:", *MODES)
    mean = compare(args.directory)
    print("ROI mean ", mean.T.flatten().round(3))
    # Motion must improve without buying the result by blurring features.
    spatial, previous, current = mean
    if (current[0] >= min(previous[0], spatial[0]) or current[1] > previous[1]*1.03
            or abs(current[2]-1) > abs(previous[2]-1)):
        raise SystemExit("Inspect moving edges, temporal error and local contrast")
    print("ICE_EDGES_PASS")
