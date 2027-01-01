"""Pack the P0 Poly Haven scans for GPU sampling. No source images are rewritten."""
from pathlib import Path
import numpy as np
from PIL import Image
import argparse,struct

scans="rough_plaster_03 red_brick_03 concrete_pavement_02 wood_table_worn green_metal_rust painted_concrete_02 worn_asphalt cobblestone_pavement chinese_hackberry_bark wooden_crate_01 caged_hanging_light tea_set_01 hamburger_buns vintage_electric_kettle alarm_clock_01 potted_plant_04".split()

def pack(root,out):
    def read(key,channel):
        if key in scans[9:]:
            ext=dict(Diffuse="diff",Rough="arm",nor_gl="nor_gl")[channel]
            path=key+"/textures/"+key+"_"+ext+"_1k.jpg"
        else:
            path=key+"/"+key+"_"+channel+".jpg"
        with Image.open(root/"02_AssetLibrary/PolyHaven"/path) as img:
            if img.size==(1024,2048):return np.asarray(img.convert("RGB"))[::-2]
            if img.size!=(1024,1024):raise ValueError(key)
            return np.asarray(img.convert("RGB"))[::-1]
    with out.open("wb") as f:
        f.write(struct.pack("<ii",len(scans),1024))
        for relief in (False,True):
            for name in scans:
                raw=np.empty((1024,1024,4),dtype=np.uint8)
                raw[:,:,:3]=read(name,"nor_gl" if relief else "Diffuse")
                raw[:,:,3]=read(name,"Rough")[:,:,1] if relief else 255
                f.write(raw.tobytes())
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path);p.add_argument("destination",type=Path)
    a=p.parse_args()
    a.destination.mkdir(exist_ok=True,parents=True)
    pack(a.root,a.destination/"coatings.bin")
