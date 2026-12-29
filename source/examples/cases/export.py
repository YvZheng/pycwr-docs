from pathlib import Path
import numpy as np
import xarray as xr
from pycwr import read_auto

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
out = Path("ZG170-export")
out.mkdir()
path = radar.to_wsr98d(out / "ZG170-copy.bin.bz2", compresslevel=5)
again = read_auto(path)
assert (again.nsweeps, again.nrays) == (radar.nsweeps, radar.nrays)
for i in range(radar.nsweeps):
    for field in ("dBZ", "V"):
        before = radar.get_sweep_field(i, field, range_mode="native")
        after = again.get_sweep_field(i, field, range_mode="native")
        np.testing.assert_array_equal(after.range, before.range)
        np.testing.assert_array_equal(after.values, before.values)
print(again.nsweeps, again.nrays)

tree = radar.to_xradar(field_names=["dBZ", "V"])
tree.to_netcdf(out / "ZG170.nc")
for i in range(radar.nsweeps):
    with xr.open_dataset(out / "ZG170.nc", group=f"sweep_{i}") as ds:
        for field, code in (("dBZ", "DBZ"), ("V", "VR")):
            before = radar.get_sweep_field(i, field, range_mode="aligned")
            np.testing.assert_array_equal(ds.range, before.range)
            np.testing.assert_array_equal(ds[code].values, before.values)
        print(i, ds.DBZ.shape, ds.VR.shape)
