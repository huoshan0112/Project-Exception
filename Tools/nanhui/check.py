"""Offline acceptance checks for the Jiangwan art handoff."""
import argparse, csv, json
from pathlib import Path
from xml.etree import ElementTree as ET

def check(ok,why):
    if not ok:
        raise ValueError(why)

def layout(svg):
    tree=ET.parse(svg)
    edges=[p.attrib["id"].split("-") for p in tree.findall(".//{*}path[@id]")]
    nodes={p.attrib["id"] for p in tree.findall(".//{*}g[@id]")}
    links={frozenset(e) for e in edges}
    check(len(links)==len(edges)==24 and len(nodes)==20,"Expected CITY-16 nodes and links")
    seen={"stop"}
    for i in range(20):
        for a,b in edges:
            if a in seen or b in seen:
                seen.update((a,b))
    check(nodes==seen,"Disconnected route")
    for route in ["stop arcade tea fig pier hall quay lower stair fig","tea walk store studio home market lane arcade","home roof yard tea","fig upper house lower","walk pier"]:
        seq=route.split()
        for pair in zip(seq,seq[1:]):
            check(frozenset(pair) in links,pair)
    print("CITY-16: 20 locations, 24 links, connected; not a walk test")

def bay(root):
    model=root/"08_GameReady"
    info=json.loads((model/"Service.json").read_text())
    with (root/"09_Preview/P0-Import/import.csv").open(encoding="utf-8-sig") as f:
        results={r["FBX"]:r for r in csv.DictReader(f)}
    for k,name in zip(("near","far","ground","detail","lite"),("Service_LOD0","Service_LOD1","Pavement","CounterProps","CounterLite")):
        row=results[name]
        spec=info[k]
        check(int(row["faces"])==spec["triangles"] and int(row["slots"])==len(spec["slots"]),name+" geometry")
        check(row["uv2"]=="yes" and abs(float(row["width_m"])-spec["metres"][0])<.01 and
              abs(float(row["height_m"])-spec["metres"][2])<.01,name+" scale/UV")
        check((model/(name+".fbx")).stat().st_size>500,name)
    check(info["lite"]["triangles"]<=6500 and info["far"]["triangles"]<=200,"Investigate proxy cost")
    check((root/"09_Preview/Service.png").is_file(),"No preview")
    print("Blender -> Unity: five meshes, scale, triangles, slots, UV2")

def concepts(root):
    from PIL import Image
    names="district arrival arcade banyan steps ferry hall tea studio store court quay".split()
    import hashlib
    hashes=set()
    files=["jiangwan-%02d-%s.png"%(i,s) for i,s in enumerate(names,1)]
    files[4]="jiangwan-05b-interlock.png"
    files.append("jiangwan-05-steps.png")
    for slug in files:
        p=root/"01_Concepts"/slug
        with Image.open(p) as im:
            check(im.width>=1280 and im.width>im.height,slug)
            im.verify()
        check(len(Path(str(p)+".txt").read_text(encoding="utf8"))>120,slug)
        hashes.add(hashlib.sha256(p.read_bytes()).hexdigest())
    check(len(hashes)==len(files),"Duplicate image")
    print("12 active landscape PNGs plus the 05 comparison, all distinct with prompts; composition reviewed separately")

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--root",type=Path,default=Path("D:/NanhuiArt"))
    for key in ("map","bay","concepts"):
        a.add_argument("--"+key,action="store_true")
    a.add_argument("--svg",type=Path,default=Path("docs/ice-review/jiangwan-five.svg"))
    args=a.parse_args()
    if not any((args.map,args.bay,args.concepts)):
        a.error("Select --map, --bay or --concepts")
    if args.map: layout(args.svg)
    if args.bay: bay(args.root)
    if args.concepts: concepts(args.root)
