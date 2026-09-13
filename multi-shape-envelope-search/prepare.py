"""Export new experiments without modifying any input repository/archive."""
import json
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
import geometry as geo

ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent
threadpool_limits(1)
for n in (3,5,6):
    source=WORK/"y-triod-sweep"/"regular-stars"/f"n{n}"/"candidate_unit_rays.json"
    raw,z,f=geo.load(source)
    geo.save(ROOT/f"rays{n}_seed.json",raw,z,f,{"kind":"rays","source":str(source)})

source=WORK/"polygon-sweep-study"/"continued-optimization"/"solid"/"n3_modes19_highq.json"
d=json.loads(source.read_text(encoding="utf-8"))
for m in (64,128):
    s=np.linspace(0,1,m+1)
    phi=s*np.pi/2
    z=np.exp(1j*phi[:-1,None]*np.asarray(d["signed_modes"])[None,:])@np.asarray(d["amplitudes"])
    raw={"kind":"solid","n_sides":3,"circumradius":1.,"symmetry_order":4,"vertex_phase":0.,"source":str(source)}
    geo.save(ROOT/f"triangle{m}_seed.json",raw,z,s)

source=WORK/"polygon-sweep-study"/"archive-audit"/"square"/"baseline_square_project"/"runtime"/"work"/"iteration_008"
sys.path.insert(0,str(source))
from final_candidate import world_center
for m in (64,128):
    s=np.linspace(0,1,m+1)
    centres=np.sqrt(2)*np.asarray(world_center(s[:-1]*np.pi/10))
    z=centres[:,0]+1j*centres[:,1]
    raw={"kind":"solid","n_sides":4,"circumradius":1.,"symmetry_order":5,"vertex_phase":np.pi/4,"source":str(source)}
    geo.save(ROOT/f"square{m}_seed.json",raw,z,s)
print("Prepared 3 ray-star seeds and 4 filled-polygon PL seeds.")
