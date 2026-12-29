import numpy as np
from pycwr.io import read_auto

path = "Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin"
radar = read_auto(path)
rings = radar.retrieve_vad(sweeps=[0], max_range_km=60)
local = radar.retrieve_vvp(0, azimuth_step=8, range_step=6, max_range_km=60)
options = dict(sweeps=[0, 1, 2], max_range_km=60)
profile = radar.retrieve_vwp(**options)
radar.add_product_VWP(**options)

x = np.arange(-30000., 30001., 3000.)
y = np.arange(-24000., 24001., 3000.)
z = np.arange(500., 2001., 500.)
lon = np.linspace(118.5, 119.1, 21)
lat = np.linspace(31.8, 32.2, 17)
options.update(azimuth_step=15, range_step=8)
cartesian = radar.retrieve_wind_volume_xy(x, y, z, **options)
geographic = radar.retrieve_wind_volume_lonlat(lon, lat, z, **options)
radar.add_product_WIND_VOLUME_xy(x, y, z, **options)
radar.add_product_WIND_VOLUME_lonlat(lon, lat, z, **options)
for dataset in (rings, local, profile, cartesian, geographic):
    print(dataset.u.dims, dataset.u.shape, np.isfinite(dataset.u.values).sum())
