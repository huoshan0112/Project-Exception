"""Inspect the delivered P2 materials and eye-height openings, independently of Unity."""
from pathlib import Path
import argparse
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

from trace_edges import read_mesh


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(folder):
    river = np.fromfile(folder/"river.bin", "u1")
    split = 2048*512*4
    require(len(river) == split+256*256*4, "River atlas length")
    atlas = river[:split].reshape(512, 2048, 4)
    for name, band in zip(("skyline", "launch", "wall"), np.split(atlas, [256,384])):
        coverage = (band[:, :, 3] != 0).mean()
        require(.01 < coverage < .99, "Missing sky or foreground in "+name)
        print(name, round(coverage, 3))
    waves = river[split:].reshape(-1, 4)
    require(np.all(abs(waves.mean(axis=0)-127.5) < 2), "Biased wave normals")
    require(np.all(waves.std(axis=0) > 20), "Missing wave band")
    with (folder/"coatings.bin").open("rb") as f:
        require(tuple(np.fromfile(f, "<i4", 2)) == (22,1024), "Material count")
        masks = np.fromfile(f, "u1", 1024*1024*4).reshape(1024,1024,4)[:,:,3]
    tiles = masks[:1008].reshape(3,336,4,256).transpose(0,2,1,3).reshape(12,-1)
    require(np.all(tiles.std(axis=1)>45), "Empty edition")
    require(len(np.unique(tiles, axis=0)) == 12, "Duplicate edition")


def openings(folder):
    v, tri, names = read_mesh(folder/"landing.bin")
    is_leaf = np.array([s.startswith("Leaves-") for s in names])
    require(is_leaf.any() and np.array_equal(is_leaf, v[tri[:,0],3]==-4),
            "Leaves must use the double-sided material exclusively")
    print("single-sheet leaf triangles", is_leaf.sum())
    # Compare generated triangles, not just the authored constants. A
    # coincident trim can look clean at rest, then swap colours in a pan.
    def wall_faces(group, slot, axis):
        idx = [j for j, name in enumerate(names) if name == group]
        a = v[tri[idx]]
        a = a[(a[:,0,3] == slot) & (np.ptp(a[:,:,axis],axis=1) < .0001)]
        return a[:,:,:3]
    end = wall_faces("QuayPaper", 3, 0)
    backing = end[(np.abs(end[:,0,0]-3.18)<.0001) & (end[:,:,1].mean(1)>16.7)
                  & (end[:,:,1].mean(1)<18.9)]
    stop = backing[:,:,2].max()
    rows = wall_faces("Ticket", 2, 1)
    points = rows.mean(1)
    lettering = points[(points[:,0]>18.22) & (points[:,0]<19.8) &
                       (points[:,2]>1.31) & (points[:,2]<1.7) & (points[:,1]>13.21)]
    front = lettering[:,1].max()
    print("backing top / notice front", round(float(stop),3), round(float(front),3))
    require(stop <= 2.5641 and front > 13.267, "Overlap at soffit or ticket mullion")
    world = EmbreeScene()
    mesh = TriangleMesh(world, v[:,:3].copy(), tri)
    # Ignore transparent glazing. A ray through the newsstand should reach
    # the water side. The new side window should reveal the store beyond.
    tests = [
        ("counter", (1.54,16.12,1.56), (0,1,0), 6.0, np.inf),
        ("hatch", (-1.25,17.25,1.45), (-1,0,0), 1.39, 4.65),
        # Five millimetres above three finished treads under the projecting slab.
        *[("stair %d" % i, (-9.245, y, top+.005), (0,0,1), 2.2, 2.7)
          for i, (y, top) in enumerate(((17.857,.420),(18.115,.252),(18.361,.084)))],
    ]
    rays = np.array([row[2] for row in tests], "f")
    dist = world.run(np.array([row[1] for row in tests], "f"), rays, query="DISTANCE")
    for d, (name, _, _, low, high) in zip(dist, tests):
        print(name, float(d))
        require(low < d <= high, "Unexpected obstruction or missing structure at "+name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    fields(folder)
    openings(folder)
