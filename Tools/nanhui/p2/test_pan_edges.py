"""Synthetic motion checks. Run with python Tools/nanhui/p2/test_pan_edges.py."""
import csv
from pathlib import Path
import tempfile
import unittest

import numpy as np

from pan_edges import SITES, N, envelope, excess, footprint, read_poses


class TestReprojection(unittest.TestCase):
    def setUp(self):
        h, w = 37, 60
        y, x = np.ogrid[:h, :w]
        self.x, self.y = x-(w-1)/2, y-(h-1)/2
        self.w, self.h = w, h
        self.eye = np.eye(3)
        self.focal = 32.
        self.plain = np.full((h, w), 100, dtype="u1")

    def shifted(self, frame, angle):
        a, b = np.cos(angle), np.sin(angle)
        basis = np.array([[a, 0, -b], [0, 1, 0], [b, 0, a]])
        area = footprint(self.eye, basis, self.x, self.y, self.focal, self.w, self.h)
        return envelope(frame, area)

    def test_pan_over_a_sharp_stationary_edge(self):
        # A 1.25 pixel apparent translation is a normal edge crossing.
        def render(angle):
            rays = np.arctan(self.x/self.focal) + angle
            return (self.plain + np.uint8(rays > .18)*120).astype("u1")
        a = .039
        current = render(0)
        self.assertTrue(np.any(render(a) != current))
        d, mask = excess(current, self.shifted(render(-a), -a), self.shifted(render(a), a))
        self.assertEqual(d.max(), 0)
        self.assertFalse(mask[15, 0])
        self.assertTrue(mask[15, self.w//2])

    def test_both_light_and_dark_flashes_are_counted(self):
        image = self.plain.copy()
        image[17, 21:23] = [156, 4]
        d, _ = excess(image, self.shifted(self.plain, -.001), self.shifted(self.plain, .001))
        self.assertEqual(np.count_nonzero(d > 32), 2)
        self.assertEqual(tuple(d[17, 21:23]), (56, 96))

    def test_persistent_change_is_not_a_one_frame_flash(self):
        image = self.plain + 40
        d, _ = excess(image, self.shifted(self.plain, -.01), self.shifted(image, .01))
        self.assertFalse(np.any(d > 12))

    def test_camera_translation_is_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            with (root / "poses.csv").open("w", newline="") as f:
                rows = csv.writer(f)
                rows.writerow(("view,index,x,y,z,rightX,rightY,rightZ,upX,upY,upZ,"
                               "forwardX,forwardY,forwardZ,fov").split(","))
                for site in SITES:
                    for i in range(N):
                        angle = np.radians(.025*i)
                        a, b = np.cos(angle), np.sin(angle)
                        rows.writerow([site, i, i*.001, 1.62, 0, a, 0, -b, 0, 1, 0, b, 0, a, 68])
            with self.assertRaisesRegex(ValueError, "translation"):
                read_poses(root)

    def test_a_missing_neighbour_cannot_vote(self):
        current = self.plain.copy()
        current[14, 0] = 255
        d, mask = excess(current, self.shifted(self.plain, -.04), self.shifted(self.plain, .04))
        self.assertFalse(mask[14, 0])
        self.assertFalse(np.any(d > 12))


if __name__ == "__main__":
    unittest.main()
