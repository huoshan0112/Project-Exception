"""Verify the two new room openings and the assets in the exported player."""
from pathlib import Path
import argparse
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

from trace_edges import read_mesh


def inspect(folder):
    vertices,faces,names=read_mesh(folder/'landing.bin')
    world=EmbreeScene()
    mesh=TriangleMesh(world,vertices[:,:3].copy(),faces)
    def depth(x,X,y,h,H):
        origins=np.float32([(u,y,v) for u in np.linspace(x,X,13)
                          for v in np.linspace(h,H,11)])
        rays=np.tile(np.float32([0,-1,0]),(len(origins),1))
        return world.run(origins,rays,query='DISTANCE')
    # Stop at the first opaque triangle behind the glass in each opening.
    repair=depth(-22.16,-20.61,2.729,4.227,5.343)
    kitchen=depth(-30.33,-29.01,16.827,2.212,3.081)
    for label,values in [('boat repair',repair),('desk',kitchen)]:
        print(label, 'depth p10/50/90',np.percentile(values,[10,50,90]).round(3),
              'beyond 1.2m',int(np.sum(values>1.2)),'/',len(values))
    if np.median(repair)<1.35 or np.median(kitchen)<1.35:
        raise ValueError('A solid wall still covers a working opening')
    if max(repair.max(),kitchen.max())>4.0:
        raise ValueError('Back wall or window return missing')
    for slot in (16,17,18,19):
        idx=vertices[:,3]==slot
        # One unbroken slab has just four vertices. Measure area instead
        # of tying the paving check to a particular triangulation.
        triangles=vertices[faces[idx[faces].all(axis=1)],:3]
        a,b,c=triangles.transpose(1,0,2)
        area=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()
        print('surface',slot,'area',round(float(area),2),'m2')
        if not np.isfinite(area) or area<{16:115,17:17,18:.3,19:.3}[slot]:
            raise ValueError('Scan coverage lost: '+str(slot))
    # Check all four fixtures by the actual exported triangle groups,
    # and ensure both fern beds are present with a non-constant mask.
    for group,slot in (('Loggia',20),('HillCourt',20),('Shipwright',20),
                       ('DryGallery',20),('Fern-Tree',21),('Fern-Hill',21)):
        rows=[i for i in np.flatnonzero(vertices[faces[:,0],3]==slot) if names[i]==group or names[i].startswith(group+"-")]
        if len(rows)<350:
            raise ValueError('Missing fixture: '+group)
        print(group,len(rows),'triangles')
    with (folder/'coatings.bin').open('rb') as file:
        if tuple(np.fromfile(file,'<i4',2))!=(22,1024):
            raise ValueError('Unexpected surface array')
        file.seek(21*1024*1024*4,1)
        alpha=np.fromfile(file,'u1',4*1024*1024)[3::4]
        if not .01<(alpha>110).mean()<.95:
            raise ValueError('Lost fern cutout')
    if (folder/'daylight.bin').stat().st_size!=3072*3072*4:
        raise ValueError('Truncated or stale daylight atlas')
    atlas=np.memmap(folder/'daylight.bin',dtype='u1',mode='r',shape=(3072,3072,4))
    if not (atlas[:,:,3].max()==255 and np.any((atlas[:,:,3]>0)&(atlas[:,:,3]<255))):
        raise ValueError('Missing direct light')
    print('Passed both room cuts and four material slots')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    inspect(parser.parse_args().folder)
