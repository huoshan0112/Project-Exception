# Compare a static scene, then paired yaw samples in the middle camera's coordinates.
import argparse
from pathlib import Path
import numpy as np
views={'stop':-10,'arcade':-8,'shops':-14,'cafe':0,'fork':1,'hall':-18}
def pixel_map(pitch,angle):
    r=np.deg2rad(pitch)
    c,s=np.cos(r),np.sin(r)
    f=360/np.tan(np.deg2rad(59/2))
    y,x=np.mgrid[8:712,8:1272].astype('f')
    X,Y=(x-639.5)/f,(y-359.5)/f
    Z=s*Y+c
    r=np.deg2rad(angle)
    W=Z*np.cos(r)-X*np.sin(r)
    z=-s*(c*Y-s)+c*W
    u=((X*np.cos(r)+Z*np.sin(r))*f/z+639.5).astype('f')
    v=((c*(c*Y-s)+s*W)*f/z+359.5).astype('f')
    i,j=u.astype('i'),v.astype('i')
    return j*1280+i,u-i.astype('f'),v-j.astype('f')
def sample(a,m):
    k,x,y=m
    return (a[k]*(1-x)+a[k+1]*x)*(1-y)+(a[k+1280]*(1-x)+a[k+1281]*x)*y
def retaining_wall(frames):
    # Image/fork from IceMotionStudy: back-project the aligned, bottom-up
    # luma samples onto the exposed terrace below the top of the street.
    # Counts refer to pixel pairs, not distinct surface points.
    hits=np.zeros(2,dtype=np.int64)
    f=360/np.tan(np.deg2rad(59/2))
    p=np.deg2rad(views['fork'])
    c,s=np.cos(p),np.sin(p)
    for i,d in enumerate(frames):
        y,x=np.where(d>16)
        a=np.deg2rad(46+(i+.5)*.14)
        u,v=(x+8-639.5)/f,(y+8-359.5)/f
        depth=(13.32-11.08)/((c+v*s)*np.cos(a)-u*np.sin(a))
        east=16.47+depth*((c+v*s)*np.sin(a)+u*np.cos(a))
        height=1.63+depth*(v*c-s)
        on_wall=(east>18.6)&(east<28.71)&(height<0)&(height>-.084*(east-18.6))
        hits[0]+=np.count_nonzero(on_wall)
        hits[1]+=np.count_nonzero(on_wall&(d[y,x]>40))
    return hits
def assess(root,name,plus,minus):
    raw=np.memmap(root/(name+'.rgb'),'u1','r',shape=(24,720,1280,3))
    l=raw[:,:,:,1].astype('f')*.7152+raw[:,:,:,0]*np.float32(.2126)+raw[:,:,:,2]*np.float32(.0722)
    # per-pixel range over the stationary hold; exclude borders for both measures
    static=np.ptp(l[:12,8:-8,8:-8],axis=0)
    flat=l.reshape((24,-1))
    motion=np.stack([np.abs(sample(flat[i],plus)-sample(flat[i+1],minus)) for i in range(11,23)])
    if name=='fork':
        print('fork retaining wall',root.name,'yaw counts >16 / >40',*retaining_wall(motion))
    edges=np.abs(np.diff(l[11],axis=0)).mean()+np.abs(np.diff(l[11],axis=1)).mean()
    strength=np.sqrt(np.diff(l[11],axis=1).var()+np.diff(l[11],axis=0).var())
    stats=np.array([static.mean(),(static>24).mean()*100,(static>60).mean()*100,motion.mean(),(motion>16).mean()*100,(motion>40).mean()*100,edges,strength])
    return stats
def glide_log(folder):
    # A different frame index changes the temporal sampling pattern.
    log=Path(str(folder)+'.log').read_text(encoding='utf-8',errors='replace').splitlines()
    rows=[line.split() for line in log if line.startswith('ICE_GLIDE ')]
    expected=[(view,str(i)) for view in views for i in range(24)]
    if ('ICE_MOTION_OK 0' not in log or any(len(r)!=6 for r in rows)
        or [(r[1],r[2]) for r in rows]!=expected):
        raise ValueError(f'Incomplete glide route in {folder}.log')
    passes=[bin(int(r[3])).count('1') for r in rows]
    print(folder.name,'draws',sum(passes),'multi',sum(n>1 for n in passes),
          'pixels',sum(int(r[4]) for r in rows))
    return [int(r[5]) for r in rows]

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Read bottom-up RGB24 samples captured by review-ice-turns.ps1')
    parser.add_argument('folders',type=Path,nargs='+')
    comparison=parser.add_mutually_exclusive_group()
    comparison.add_argument('--glass',action='store_true',help='Compare the two Glass probes at identical poses')
    comparison.add_argument('--glide',action='store_true',help='Compare Glide probes with matching frame indices')
    args=parser.parse_args()
    if args.glass or args.glide:
        if len(args.folders)!=2:parser.error('Two capture folders required.')
        if args.glide:
            reference,run=map(glide_log,args.folders)
            if reference!=run:parser.error('Temporal phases differ between captures.')
        for view,label in zip(views,('street','window','door','mirror','inside','counter')):
            def take(folder):
                return np.memmap(folder/(view+'.rgb'),'u1','r',shape=(24,720,1280,3))
            left,right=map(take,args.folders)
            means=[]
            changed=[]
            for i in range(24):
                d=np.abs(left[i].astype('f')-right[i])
                means.append(d.mean())
                changed.append((d.max(axis=2)>18).mean()*100)
            print(label,'peak frame MAE',round(float(max(means)),4),'peak changed %',round(float(max(changed)),4))
        raise SystemExit(0)
    totals={}
    print('view / version : static range avg | >24 % | >60 % | yaw MAE | >16 % | >40 % | edge | rms grad')
    for name,pitch in views.items():
        plus,minus=pixel_map(pitch,.07),pixel_map(pitch,-.07)
        for folder in args.folders:
            row=assess(Path(folder),name,plus,minus)
            totals.setdefault(folder,[]).append(row)
            print(name,Path(folder).name,*np.round(row,3),flush=True)
    for folder,rows in totals.items():print('all',Path(folder).name,*np.round(np.mean(rows,axis=0),3))
