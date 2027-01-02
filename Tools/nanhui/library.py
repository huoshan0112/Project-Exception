"""Lock the selected Poly Haven files, reuse verified originals, then work offline."""
import argparse, hashlib, json, shutil, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor

SLOTS = {
    "rough_plaster_03": "P0/06 recessed window reveals",
    "green_metal_rust": "P0/06 repaired steel frame",
    "concrete_pavement_02": "P0/05 plinth and steps",
    "cobblestone_pavement": "P0/05 service alley",
    "wood_table_worn": "P0/08 wooden ledge",
    "red_brick_03": "P0/11 side wall and dormitory",
    "painted_concrete_02": "P0/07 lintel",
    "chinese_hackberry_bark": "04 bark study only, not tree species",
    "worn_asphalt": "02 bus lane",
    "wooden_crate_01": "P0/12 freight",
    "caged_hanging_light": "P0/07 covered ticket counter",
}
MODELS = {"wooden_crate_01", "caged_hanging_light"}
LOCK = Path(__file__).with_name("polyhaven.json")
LICENSE = "https://polyhaven.com/license"

def retrieve(url):
    if urlsplit(url).hostname not in {"api.polyhaven.com","dl.polyhaven.org","dl.polyhaven.com"} or not url.startswith("https://"):
        raise ValueError(url)
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent":"NanhuiArt/1.0 (project asset evaluation)"}),timeout=35) as r:
                return r.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 + attempt)

def record(key):
    api = "https://api.polyhaven.com/"
    files = json.loads(retrieve(api+"files/"+key))
    meta = json.loads(retrieve(api+"info/"+key))
    selected = {}
    if key in MODELS:
        item = files["gltf"]["1k"]["gltf"]
        selected[key+".gltf"] = item
        selected.update(item["include"])
        # glTF ships the fern's diffuse as JPEG, without the cut-out mask.
        if key=="fern_02":
            selected["textures/fern_02_alpha_1k.png"]=files["Alpha"]["1k"]["png"]
    else:
        for kind in ("Diffuse", "nor_gl", "Rough"):
            selected[key+"_"+kind+".jpg"] = files[kind]["1k"]["jpg"]
    return key, dict(slot=SLOTS[key], authors=sorted(meta["authors"]), source="https://polyhaven.com/a/"+key,
                     license="CC0-1.0", proof=LICENSE,
                     files={k:{s:v[s] for s in ("size","md5","url")} for k,v in sorted(selected.items())})

def verified(data, f):
    return len(data)==f["size"] and hashlib.md5(data,usedforsecurity=False).hexdigest()==f["md5"]

def restore(root, local, key, name, spec, fetch):
    target = (root/key/name).resolve()
    if not target.is_relative_to(root.resolve()) or Path(name).is_absolute() or ".." in Path(name).parts:
        raise ValueError(name)
    method = "cached"
    if target.exists():
        data = target.read_bytes()
    elif not fetch:
        raise FileNotFoundError(target)
    else:
        old = local/name if local else None
        data = old.read_bytes() if old and old.is_file() else b""
        method = "reuse"
        if not verified(data,spec):
            data = retrieve(spec["url"])
            method = "fetch"
    if not verified(data,spec):
        raise ValueError("Unexpected data, original preserved: "+name)
    if method != "cached":
        target.parent.mkdir(exist_ok=True,parents=True)
        with target.open("xb") as f:
            f.write(data)
    return method

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=Path("D:/NanhuiArt"))
    parser.add_argument("--reuse",type=Path)
    parser.add_argument("--fetch",action="store_true")
    parser.add_argument("--new-lock",action="store_true",help="Only for a new, reviewed selection")
    args=parser.parse_args()
    base=args.root/"02_AssetLibrary/PolyHaven"
    with ThreadPoolExecutor(3) as pool:
        if args.new_lock:
            if LOCK.exists():
                raise FileExistsError(LOCK)
            data=dict(pool.map(record,SLOTS))
            LOCK.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        entries=json.loads(LOCK.read_text(encoding="utf8"))
        if set(entries)!=set(SLOTS):
            raise ValueError("Asset selection does not match lock")
        tasks=[]
        for key,entry in entries.items():
            if entry["license"]!="CC0-1.0" or entry["proof"]!=LICENSE or not entry["authors"]:
                raise ValueError(key)
            for name,spec in entry["files"].items():
                tasks.append(pool.submit(restore,base,args.reuse,key,name,spec,args.fetch))
        status=[t.result() for t in tasks]
    for key in MODELS:
        model=base/key/(key+".gltf")
        data=json.loads(model.read_bytes())
        for obj in data["buffers"]+data["images"]:
            if obj["uri"] not in entries[key]["files"]:
                raise ValueError(obj["uri"])
    out=args.root/"10_Licenses"
    out.mkdir(exist_ok=True,parents=True)
    if LOCK.resolve()!=(out/LOCK.name).resolve():
        shutil.copyfile(LOCK,out/LOCK.name)
    print("Poly Haven CC0",len(entries),"assets",len(status),"files",{v:status.count(v) for v in set(status)})

if __name__ == "__main__":
    main()
