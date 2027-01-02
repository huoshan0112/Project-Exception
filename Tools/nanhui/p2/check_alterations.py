"""Check physically clear paths, pattern sampling and sun direction in the P2F export."""
import argparse
from pathlib import Path
import re
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from trace_edges import read_mesh
from daylight import SUN


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def fabrics(folder):
    with (folder/"coatings.bin").open("rb") as f:
        n, size = np.fromfile(f, "<i4", 2)
        require((n, size) == (16, 1024), "P2 scan atlas format")
        f.seek(4*1024*1024, 1)
        values = np.fromfile(f, "u1", 4*4*1024*1024).reshape(4, -1, 4)[:,:,3]
        require(np.all(values.std(axis=1) > 5), "Missing fabric pattern")
        require(len(np.unique(values[:,::31], axis=0))==4, "Repeated dye field")
    print("four fabric masks", values.std(axis=1).round(2))


def check_sun():
    src = Path(__file__).resolve().parents[3]/"Game/Assets/IceRoom/JiangwanLanding.cs"
    match = re.search(r"sun\.transform\.rotation=Quaternion\.LookRotation\(new Vector3\(([^)]+)\)",
                      src.read_text(encoding="utf-8"))
    require(match, "Find runtime sun")
    beam = -np.array([float(c.strip().rstrip("f")) for c in match[1].split(",")])[[0,2,1]]
    require(np.allclose(beam/np.linalg.norm(beam), SUN, atol=.00001), "Baked sun and runtime disagree")
    print("sun matched", SUN.round(4))


def passages(folder):
    points, indices, names = read_mesh(folder/"landing.bin")
    scene = EmbreeScene()
    mesh = TriangleMesh(scene, points[:,:3].copy(), indices)
    # Test the rendered mesh too. A collider-only check misses shutters and pipes.
    origins, directions, distances = [], [], []
    for y in (3.049,3.357,3.611):
        for z in (3.756,4.54,5.319,5.514):
            origins.append((-8.577,y,z))
            directions.append((-1,0,0))
            distances.append(2.08)
    # Empty space around the cutting island, from eye level down to the shins.
    corners=[(-10.692,3.372),(-13.497,3.372),(-13.497,1.094),(-10.692,1.094)]
    for a,b in zip(corners, corners[1:]+corners[:1]):
        d = np.subtract(b,a)
        length = np.linalg.norm(d)
        for z in (3.92,4.549,5.31):
            origins.append((*a,z))
            directions.append((*d/length,0))
            distances.append(length)
    hits = scene.run(np.float32(origins), np.float32(directions), query="DISTANCE")
    bad = [origins[i] for i in np.nonzero(hits<distances)[0]]
    require(not bad, "Blocked doorway or workbench aisle "+str(bad))
    # Confirm a tangible worktop and padded form, not only unobstructed aisles.
    tests=[(-12.457,2.174,5.122), (-9.98,2.32,5.534)]
    hits=scene.run(np.float32(tests),np.float32([[0,0,-1]]*2),query="DISTANCE")
    require(.48 < hits[0] < .55 and .24 < hits[1] < .28, "Missing work island or dress stand")
    print("clear rays",len(origins),"worktop / form",hits.round(3))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("folder",type=Path)
    folder=p.parse_args().folder
    check_sun()
    passages(folder)
    fabrics(folder)
