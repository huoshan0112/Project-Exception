"""Trace the shipped lane surface at foot and shoulder width, independent of collisions."""
from pathlib import Path
import sys

import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

import hillside as hill
from trace_edges import read_mesh


def check(folder):
    vertices, faces, _ = read_mesh(folder / 'landing.bin')
    world = EmbreeScene()
    mesh = TriangleMesh(world, vertices[:, :3].copy(), faces)
    stations = np.linspace(.08, hill.length-.08, 239)
    probes = np.float32([hill.at(s, r) for s in stations for r in (-.30, 0, .30)])

    def trace(h, direction):
        src = probes + np.float32([0, 0, h])
        rays = np.tile(np.float32([0, 0, direction]), (len(src), 1))
        return world.run(src, rays, query='DISTANCE')

    # Opaque, drawn surfaces only. Route tests use the actual controller.
    delta = abs(trace(.43, -1)-.43)
    overhead = trace(.25, 1)+.25
    bad = ~np.isfinite(delta) | (delta > .035) | (overhead < 1.98) | np.isnan(overhead)
    print('points=%d max_dz=%.5f min_head=%.4f wrong=%d' %
          (len(probes), delta.max(), overhead.min(), bad.sum()))
    if bad.any():
        raise ValueError('Visible road or obstruction near '+str(probes[bad][:4]))
    grade = -np.diff(hill.levels)/np.diff(hill.grid)
    widths = [hill.width(s)*2 for s in stations]
    print('length=%.3f fall=%.3f peak=%.4f width=%.3f..%.3f court=%.4f' %
          (hill.length, hill.height(0), grade.max(), min(widths), max(widths), hill.deck))
    if (grade.min() < -1.e-7 or grade.max() > .09 or min(widths)<2.25 or
            abs(hill.height(hill.gate0)-hill.height(hill.gate1)) > 1.e-5):
        raise ValueError('Grade, width or court changed')
    routes = (folder / 'routes.txt').read_text(encoding='utf-8-sig').splitlines()
    if any(routes.count(s)!=1 for s in hill.names()):
        raise ValueError('Shipped routes do not follow this version of the road')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
