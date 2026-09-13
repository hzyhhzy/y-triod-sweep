"""A finer independent floating outer cover for the spiky five-ray branch."""
import json
from pathlib import Path
import time
from threadpoolctl import threadpool_limits
from verify_five_ray import geo,chord_hull_cover

threadpool_limits(1)
HERE=Path(__file__).resolve().parent
raw,z,f=geo.load(HERE/'five-ray-followups/from4_best32.json')
started=time.perf_counter()
result=chord_hull_cover(raw,z,f,2048)
result['seconds']=time.perf_counter()-started
result['source']='five-ray-followups/from4_best32.json'
(HERE/'five-ray-followups/extra_direct_check.json').write_text(
    json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result),flush=True)
