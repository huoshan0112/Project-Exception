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
def assess(root,name,plus,minus):
    raw=np.memmap(root/(name+'.rgb'),'u1','r',shape=(24,720,1280,3))
    l=raw[:,:,:,1].astype('f')*.7152+raw[:,:,:,0]*np.float32(.2126)+raw[:,:,:,2]*np.float32(.0722)
    # per-pixel range over the stationary hold; exclude borders for both measures
    static=np.ptp(l[:12,8:-8,8:-8],axis=0)
    flat=l.reshape((24,-1))
    motion=np.stack([np.abs(sample(flat[i],plus)-sample(flat[i+1],minus)) for i in range(11,23)])
    edges=np.abs(np.diff(l[11],axis=0)).mean()+np.abs(np.diff(l[11],axis=1)).mean()
    strength=np.sqrt(np.diff(l[11],axis=1).var()+np.diff(l[11],axis=0).var())
    stats=np.array([static.mean(),(static>24).mean()*100,(static>60).mean()*100,motion.mean(),(motion>16).mean()*100,(motion>40).mean()*100,edges,strength])
    return stats
if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Read bottom-up RGB24 samples captured by review-ice-turns.ps1')
    parser.add_argument('folders',type=Path,nargs='+')
    parser.add_argument('--glass',action='store_true',help='Compare the two Glass probes at identical poses')
    args=parser.parse_args()
    if args.glass:
        if len(args.folders)!=2:parser.error('Glass expects FullTurn and adaptive directories.')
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
