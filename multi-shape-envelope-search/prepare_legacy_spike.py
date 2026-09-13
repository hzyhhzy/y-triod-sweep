from pathlib import Path
import geometry as geo

root=Path(__file__).resolve().parent
source=root.parent/"parity_optimized"/"n6_m24_spiky_coord_q1_s5.json"
raw,z,f=geo.load(source)
factor=1/float(raw["arm_length"])
raw.update(arm_length=1.,kind="rays",source=str(source))
geo.save(root/"rays6_legacy_spike_seed.json",raw,z*factor,f,
         {"note":"Historical spiky branch rescaled from arm length 0.5 to 1"})
