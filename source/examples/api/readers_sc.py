import numpy as np
from pycwr.io.SABFile import SABBaseData, SAB2NRadar

path = "Z_RADR_I_Z9240_20190703101340_O_DOR_SC_CAP.bin.bz2"
raw = SABBaseData(path)
print(raw.Type, raw.RadialNum, raw.nrays, np.unique(raw.get_scan_time()))
assert (raw.Type, raw.RadialNum) == ("SC", 3132)
print(raw.radial[0]["URange"], np.unique(raw.get_unambiguous_range()))

data = SAB2NRadar(raw)
volume = data.to_prd()
reported_m = volume.scan_info.unambiguous_range.values
np.testing.assert_allclose(reported_m, 1000 * data.get_nradar_unambiguous_range())
for i, count in enumerate(data.get_nbins_per_sweep()):
    centres = data.get_range_per_radial(count, sweep=i)
    np.testing.assert_equal(centres, volume.fields[i].range.values)
    print(i, reported_m[i], centres[0], centres[-1])
