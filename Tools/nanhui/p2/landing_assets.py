"""The four extra resources for the P2I landing. Same integrity checks as P0."""
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import library

if __name__ == "__main__":
    library.SLOTS={
        "granite_tile_04":"05B stepped granite paving and quay stoops",
        "granite_tile_03":"05B roughcast gate piers and concrete nosings",
        "potted_plant_01":"05B bookbinder door and west stair",
        "potted_plant_02":"05B sunroom and open porch",
    }
    library.MODELS={"potted_plant_01","potted_plant_02"}
    library.LOCK=Path(__file__).with_name("landing-assets.json")
    library.main()
