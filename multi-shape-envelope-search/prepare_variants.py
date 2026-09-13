"""Change knot scale or transfer the improved cross's backtracking topology."""
from pathlib import Path
import numpy as np
import geometry as geo

ROOT=Path(__file__).resolve().parent
for name,m in (("rays3_modes12",96),("triangle_modes12",64),("square128_seed",64)):
    raw,z,f=geo.load(ROOT/f"{name}.json")
    n=int(raw.get("n_arms",raw.get("n_sides")));om=np.exp(-2j*np.pi/(n+1))
    old=np.linspace(0,1,len(z)+1);new=np.linspace(0,1,m+1)
    c=np.r_[z,om*z[0]]
    zz=np.interp(new,old,c.real)+1j*np.interp(new,old,c.imag)
    ff=np.interp(new,old,f)
    geo.save(ROOT/f"{name}_m{m}.json",raw,zz[:-1],ff,{"resampled_from":name})

_,cross_z,cross_f=geo.load(ROOT.parent/"n4-envelope-search"/"joint40_from20.json")
for n in (5,6):
    raw,z,f=geo.load(ROOT/f"rays{n}_seed.json")
    scale=abs(z[0])/abs(cross_z[0])
    zz=scale*np.abs(cross_z)*np.exp(1j*np.unwrap(np.angle(cross_z))*5/(n+1))
    geo.save(ROOT/f"rays{n}_crosswarp.json",raw,zz,cross_f,
             {"structural_seed":"polar-warped improved four-cross motion","center_scale":scale})
print("Prepared independent coarse-knot and cross-topology variants")
