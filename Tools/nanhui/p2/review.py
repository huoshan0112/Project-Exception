"""Validate the controller, foreground camera and timing evidence of a P2 player."""
from pathlib import Path
import argparse
import csv
from collections import defaultdict
from itertools import groupby
import math
from statistics import mean
import sys

here=Path(__file__).resolve().parent

def names(name):
    rows=(s.split() for s in (here/(name+".txt")).read_text(encoding="utf-8").splitlines())
    return [s for s in rows if s and not s[0].startswith("#")]

def require(ok,text):
    if not ok:
        raise ValueError(text)

def player(folder,kind):
    log=(folder/"player.log").read_text(encoding="utf-8",errors="replace")
    require("LANDING_LOADED " in log and " 1280x720 " in log and
            "LANDING_DONE "+kind in log and " errors=0 " in log and
            not any(s in log for s in ("Exception","Shader error","is not supported on this GPU")),folder)
    return (folder/(kind+".csv")).read_text(encoding="utf-8-sig").splitlines()

def timing(folder,label):
    segments=defaultdict(list)
    for row in csv.reader(player(folder,"measure")):
        require(len(row)==12,row)
        s=row[0]
        a=list(map(float,row[1:]))
        require(all(math.isfinite(v) for v in a) and a[1]>0 and a[0]==len(segments[s]),row)
        require(a[2]==1 and a[6]==1,"Focus, window size or camera failed "+str(row))
        segments[s].append(a)
    spec=names("measure")
    require(list(segments)==[s[0] for s in spec],folder)
    for s in spec:
        frames=segments[s[0]]
        require(len(frames)==int(s[6]),s[0])
        require(math.dist(frames[-1][3:6],list(map(float,s[7:10])))<.135,"Missed endpoint "+s[0])
    segments["all"]=[a for rows in segments.values() for a in rows]
    ok=True
    for seg,rows in segments.items():
        t=[a[1] for a in rows]
        ts=sorted(t)
        def q(p):
            return ts[math.ceil(p*len(ts))-1]
        def average(index):
            values=[a[index] for a in rows if a[index]>0]
            return round(mean(values),3) if values else ""
        streak=max([sum(1 for _ in g) for high,g in groupby(t,lambda v:v>1000/30) if high] or [0])
        good=mean(t)<=18 and q(.95)<=20 and q(.99)<=25 and ts[-1]<=1000/30
        ok &= good
        print(",".join(map(str,[label,seg,len(rows),round(mean(t),3),q(.5),q(.95),q(.99),ts[-1],
            t.index(ts[-1]),sum(v>1000/30 for v in t),sum(v>50 for v in t),streak,
            int(sum(a[7] for a in rows)),average(8),average(9),average(10),"pass" if good else "review"])))
    return ok

def check(base, single=False):
    routes=player(base/"release-routes","routes")
    require(routes==["PASS "+s[0] for s in names("routes")],routes)
    frames=player(base/"release","frames")
    require([s.split()[0] for s in frames]==[s[0] for s in names("frames")],"Missing camera")
    frame_names=[s[0].casefold() for s in names("frames")]
    require(len(frame_names)==len(set(frame_names)),"Duplicate camera name would overwrite a PNG")
    for s in names("frames"):
        file=base/"release"/(s[0]+".png")
        with file.open("rb") as f:
            header=f.read(24)
        require(header[:8]==bytes.fromhex("89504e470d0a1a0a") and
                header[16:24]==bytes.fromhex("00000500000002d0"),file)
    print("run,section,frames,mean_ms,p50,p95,p99,max_ms,peak_index,over33,over50,streak,gc,cpu_ms,gpu_ms,present_wait_ms,state")
    # A focused art check has its own label. Never inherit an earlier second
    # run from a reused output directory or silently downgrade the full gate.
    if single:
        results=[timing(base/"release-first","single")]
    else:
        results=[timing(base/("release-"+k),k) for k in ("first","hot")]
    print(len(routes),"routes and",len(frames),"cameras validated",file=sys.stderr)
    return all(results)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("checks",type=Path)
    parser.add_argument("--single-run", action="store_true", help="One measured process for a local art revision")
    args=parser.parse_args()
    sys.exit(0 if check(args.checks, args.single_run) else 1)
