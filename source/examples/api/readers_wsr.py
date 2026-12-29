import numpy as np
from pycwr.io.WSR98DFile import WSR98DBaseData, WSR98D2NRadar

path = "Z_RADR_I_Z9290_20230816035137_O_DOR_CB_CAP_FMT.bin.bz2"
raw = WSR98DBaseData(path)
data = WSR98D2NRadar(raw)
src, dst = data.get_dbz_idx(), data.get_v_idx()
print(raw.nsweeps, raw.nrays, data.nsweeps, data.nrays)
print(src, dst)
np.testing.assert_equal(src, [0, 2])
np.testing.assert_equal(dst, [1, 3])

# These two compatibility methods change the in-memory raw records.
data.interp_dBZ(src[0], dst[0])
data.interp_VCP26(src[1:], dst[1:])
az = raw.get_azimuth()
start, end = raw.get_sweep_start_ray_index(), raw.get_sweep_end_ray_index()
for s, t in zip(src, dst):
    source_angles = az[start[s]:end[s] + 1]
    for j in range(start[t], end[t] + 1):
        distance = np.abs((source_angles - az[j] + 180) % 360 - 180)
        i = start[s] + distance.argmin()
        np.testing.assert_equal(raw.radial[j]["fields"]["dBZ"],
                                raw.radial[i]["fields"]["dBZ"])
    print(s, t, end[t] - start[t] + 1)
