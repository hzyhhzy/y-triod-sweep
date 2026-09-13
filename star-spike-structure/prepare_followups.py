"""Exact motion subdivision seeds for the five-ray cross-checks."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import limit_search as ls

for n in (3,4,6):
    src=HERE/'five-ray-results'/f'from{n}_m16_reverse0'/'best.json'
    raw,z,f=ls.geo.load(src)
    zz,ff=ls.diag.midpoint_split(z,f,6)
    ls.geo.save(HERE/'five-ray-followups'/f'from{n}_seed32.json',raw,zz,ff,
                {'research_only':True,'source':str(src.relative_to(HERE))})
