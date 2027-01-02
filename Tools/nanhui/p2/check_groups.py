"""Conservative main-camera frustum estimate, not a GPU measurement.

Compare the same walkable geometry before/after changing renderer boundaries.
No occlusion, shadows, antialias jitter or bounds padding is simulated.
"""
import math
from pathlib import Path
import struct
import sys

import numpy as np


def bounds(folder):
    rows=[]
    with (folder / 'landing.bin').open('rb') as f:
        magic,count=struct.unpack('<ii',f.read(8))
        if magic!=1805:
            raise ValueError('Unexpected mesh format')
        for _ in range(count):
            name=f.read(struct.unpack('<i',f.read(4))[0]).decode('ascii')
            kind,v,n=struct.unpack('<iii',f.read(12))
            stride=3 if kind==3 else 11
            p=np.fromfile(f,'<f4',stride*v).reshape(v,stride)[:,:3]
            f.seek(4*(n+(v if kind!=3 else 0)),1)
            if kind==3:
                continue
            lo,hi=p.min(axis=0),p.max(axis=0)
            rows.append((name,(lo+hi)*.5,(hi-lo)*.5,n//3))
        if f.read(1):
            raise ValueError('Trailing bytes')
    return rows


def visible(row, groups):
    x,y,h,yaw,pitch=map(float,row[1:])
    a,b=map(math.radians,(yaw,pitch))
    front=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),-math.sin(b)])
    right=np.array([math.cos(a),-math.sin(a),0])
    up=np.cross(right,front)
    t=math.tan(math.radians(34))
    planes=np.array([front,-front,front*t+up,front*t-up,
                     front*t*16/9+right,front*t*16/9-right])
    # Eye offset plus the small contact gap on level ground.
    eye=[x,y,h+1.62]
    def inside(c,r):
        return np.all(planes@(c-eye)+abs(planes)@r+[-.095,600,0,0,0,0]>=0)
    return sum(n for _,c,r,n in groups if inside(c,r))


def check(before, after):
    old,new=bounds(before),bounds(after)
    if sum(g[-1] for g in old)!=sum(g[-1] for g in new):
        raise ValueError('Use the same triangle budget for both inputs')
    manifest=(after/'frames.txt').read_bytes()
    if manifest!=(before/'frames.txt').read_bytes():
        raise ValueError('Viewpoint list changed')
    print('view,previous_triangles,repacked_triangles')
    for line in manifest.decode('utf-8-sig').splitlines():
        row=line.split()
        if row and not row[0].startswith('#'):
            print(row[0],visible(row,old),visible(row,new),sep=',')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
