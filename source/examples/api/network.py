"""Select one ZG170 volume, grid it and check the NetCDF round trip."""
import json
from pathlib import Path

import numpy as np
import xarray as xr
from pycwr import interp

name = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
target = interp.parse_radar_time_from_filename(name)
files = interp.discover_radar_files(["."], pattern=name)
selected = interp.select_radar_files(["."], target, pattern=name)
assert sum(map(len, files.values())) == 1
print(selected[0]["scan_time"], selected[0]["delta_seconds"])

config = dict(lon_min=112.8, lon_max=113.3, lat_min=22.9, lat_max=23.4,
              lon_res_deg=0.01, lat_res_deg=0.01)
lon, lat, glon, glat = interp.build_latlon_grid(**config)
path = Path("grid.json")
path.write_text(json.dumps(config), encoding="utf-8")
assert interp.load_network_config(path) == config

ds = interp.run_radar_network_3d(
    target_time=target, radar_dirs=["."], pattern=name, config_path=path,
    level_heights=[1000, 3000, 5000, 7000], field_names=["dBZ"],
    output_products=["CR", "VIL", "ET"], parallel=False, plot=False,
)
print(ds.dBZ.shape, int(ds.CR.count()))
np.testing.assert_allclose(ds.lon, lon)
np.testing.assert_allclose(ds.lat, lat)
output = interp.radar_network_3d_to_netcdf(ds, "mosaic.nc")
with xr.open_dataset(output) as saved:
    xr.testing.assert_allclose(saved.dBZ, ds.dBZ)
