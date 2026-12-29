import numpy as np
from pycwr.io import read_auto

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
radar = read_auto(path)
print(sorted(radar.below_threshold), sorted(radar.range_folded))
options = {"range_mode": "aligned", "sort_by_azimuth": True}
v = radar.get_sweep_field(0, "V", **options)
low = radar.get_below_threshold(0, "V", **options)
folded = radar.get_range_folded(0, "V", **options)
unscanned = radar.get_gate_mask(0, "V", 2, **options)
print(v.shape, low.sum(), folded.sum(), unscanned.sum())
assert np.isnan(v.values[low | folded | unscanned]).all()

view = radar.ordered_az()
np.testing.assert_equal(view.fields[0].V.values, v.values)
assert (np.diff(view.fields[0].azimuth.values) >= 0).all()
assert view.scan_info.identical(radar.scan_info)
assert view.effective_earth_radius == radar.effective_earth_radius
print(sorted(view.metadata), sorted(view.gate_flags), list(view.product.data_vars))
assert np.array_equal(view.get_below_threshold(0, "V"), low)
assert np.array_equal(view.get_range_folded(0, "V"), folded)
assert np.array_equal(view.get_gate_mask(0, "V", 2), unscanned)
