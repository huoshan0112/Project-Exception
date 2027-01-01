"""P2 counter, repair booth, bindery and sunroom. Use only the five named sets."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import library

if __name__=="__main__":
    library.SLOTS={
        "tea_set_01":"03 tea service",
        "hamburger_buns":"03 breakfast display rolls",
        "vintage_electric_kettle":"03 breakfast counter",
        "alarm_clock_01":"03 watch repair bench",
        "potted_plant_04":"05B sunroom and bookbinder"
    }
    library.MODELS=set(library.SLOTS)
    library.LOCK=Path(__file__).with_name("counter-assets.json")
    library.main()
