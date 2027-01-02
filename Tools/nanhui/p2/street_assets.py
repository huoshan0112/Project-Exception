"""Fixtures and shade plants. Keep original meshes and sources on the asset drive."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import library

if __name__ == "__main__":
    library.SLOTS={
        "power_box_01":"05B distribution cabinet at printworks passage",
        "chinese_stool":"Carved wooden stool in the hillside courtyard",
        "metal_toolbox":"Boat repair hatch, hand tools",
        "ceiling_fan":"Tropical ceiling fan below the arcade",
        "fern_02":"Shady planting under the banyan and along the winding lane",
    }
    library.MODELS=set(library.SLOTS)
    library.LOCK=Path(__file__).with_name("street-assets.json")
    library.main()
