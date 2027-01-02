"""Check actual mesh clearance between the ferry staircase and the bridge."""
from pathlib import Path
import argparse
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from trace_edges import read_mesh


def check(folder):
    vertices, faces, _ = read_mesh(folder/"landing.bin")
    world = EmbreeScene()
    mesh = TriangleMesh(world, vertices[:,:3].copy(), faces)
    # Project the shoulder width at the entrance, cross the old glass line
    # and continue along the pre-existing bridge. Camera and route tests
    # cover the transparent shell and collision surfaces separately.
    spans = [((9.029,5.804),(6.612,6.691)), ((6.612,6.691),(6.612,9.55)),
             ((4.228,9.55),(9.056,9.55))]
    paths=[]
    for a,b in spans:
        delta=np.subtract(b,a)
        length=np.linalg.norm(delta)
        dx,dy=delta/length
        for step in (-.256,0,.256):
            for z in (6.758,7.167,7.691,8.34,8.56):
                paths.append(((a[0]-dy*step,a[1]+dx*step,z),(dx,dy,0),length))
    origins,dirs,lengths=zip(*paths)
    hits=world.run(np.float32(origins),np.float32(dirs),query="DISTANCE")
    bad=[origins[i] for i in np.flatnonzero(hits<lengths)]
    if bad:
        raise ValueError("Bridge approach obstruction "+str(bad[:4]))
    # Guard against accidentally deleting the bench, planter or roof.
    points=[(7.2,4.967,8.191),(5.52,6.694,7.125),(6.561,6.693,8.34)]
    probes=[[0,0,-1],[0,0,1],[0,0,1]]
    depth=world.run(np.float32(points),np.float32(probes),query="DISTANCE")
    if not (.998<depth[0]<1.018 and .046<depth[1]<.084 and .94<depth[2]<1.164):
        raise ValueError("Check bay seat, planter and headroom "+str(depth))
    print("clear sightlines",len(paths),"seat / planter / ceiling",depth.round(3))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    check(parser.parse_args().folder)
