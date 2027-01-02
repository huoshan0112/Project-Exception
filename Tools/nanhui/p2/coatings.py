"""Pack the P0 Poly Haven scans for GPU sampling. No source images are rewritten."""
from pathlib import Path
import numpy as np
from PIL import Image
import argparse,struct

scans="rough_plaster_03 red_brick_03 concrete_pavement_02 wood_table_worn green_metal_rust painted_concrete_02 worn_asphalt cobblestone_pavement chinese_hackberry_bark wooden_crate_01 caged_hanging_light tea_set_01 hamburger_buns vintage_electric_kettle alarm_clock_01 potted_plant_04".split()

def print_alpha():
    # New single-channel material mask in the previously unused alpha plane.
    # Original lettering from the shop signs, no installed fonts or downloads.
    from PIL import ImageDraw
    from street import glyph
    import random
    rng=random.Random(306)
    sheet=Image.new("L",(1024,1024))
    for k in range(12):
        page=Image.new("L",(256,336))
        g=ImageDraw.Draw(page)
        title=("江湾报","渡口","南湾","北站","岭南","江湾")[k%6]
        def label(word,x,y,s,value):
            for i,c in enumerate(word):
                for code in glyph[c].split():
                    pts=[(x+s*(i+.091*int(a)),y+s*.091*int(b)) for a,b in zip(code[::2],code[1::2])]
                    g.line(pts,fill=value,width=max(2,round(s*.069)))
        # A small monochrome woodcut with a skyline, a steamer or a sunrise.
        if k%3!=1:
            g.rectangle((11,11,244,78),fill=249)
            label(title,20,21,53,0)
        else:
            label(title,17,17,65,255)
            g.line((15,82,240,82),fill=255,width=5)
        g.line((17,90,240,90),fill=196,width=2)
        for i in range(3):
            x=16+77*i
            for j in range(31):
                y=102+7*j
                g.line((x,y,x+rng.randrange(37,69),y),fill=rng.randrange(131,233),width=3)
        x=13+(k%2)*75
        w=151 if k%4 else 227
        if w==227:x=13
        top=96+29*(k%3)
        g.rectangle((x,top,x+w,top+123),fill=39)
        g.ellipse((x+.53*w,top+7,x+.53*w+49,top+56),fill=200)
        for j in range(w//15):
            a=x+j*15
            h=top+rng.randrange(34,78)
            g.rectangle((a,h,a+14,top+86),fill=rng.randrange(110,253))
            for r in range(h+4,top+82,8):g.line((a+2,r,a+10,r),fill=38,width=3)
        g.rectangle((x,top+86,x+w,top+121),fill=120)
        if not k%2:
            g.polygon([(x+17,top+88),(x+134,top+88),(x+109,top+109),(x+32,top+109)],fill=251)
            g.rectangle((x+32,top+68,x+106,top+86),fill=0)
            for j in range(8):
                t=x+36+8*j
                g.rectangle((t,top+71,t+5,top+80),fill=215)
        for j in range(24):
            a=x+rng.randrange(0,w-17)
            y=top+rng.randrange(91,119)
            g.line((a,y,a+14,y),fill=56,width=2)
        sheet.paste(page,(256*(k%4),1024-336*(1+k//4)))
    return np.asarray(sheet)[::-1]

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
                if name==scans[0] and not relief:
                    raw[:,:,3]=print_alpha()
                f.write(raw.tobytes())
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path);p.add_argument("destination",type=Path)
    a=p.parse_args()
    a.destination.mkdir(exist_ok=True,parents=True)
    pack(a.root,a.destination/"coatings.bin")
