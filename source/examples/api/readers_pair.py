import numpy as np
from pycwr.io.SABFile import SABBaseData, SAB2NRadar

raw = SABBaseData("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
paired = SAB2NRadar(raw)
src, dst = paired.dBZ_index_alone[0], paired.v_index_alone[0]
paired.interp_dBZ(src, dst)
ray = raw.radial[raw.sweep_start_ray_index[dst]]
print(src, dst, ray["fields"]["dBZ"].size)
assert np.isfinite(ray["fields"]["dBZ"]).any()
