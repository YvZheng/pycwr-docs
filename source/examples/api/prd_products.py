import numpy as np
from pycwr.core.NRadar import grid_3d_network_xy
from pycwr.io import read_auto

path = "Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin"
radar = read_auto(path)
x = np.arange(-60000., 60001., 2000.)
y = np.arange(-50000., 50001., 2000.)
z = np.arange(1000., 12001., 500.)
# Refine both horizontal grids from 4 km to 2 km.
for step in (2, 1):
    east, north = x[::step], y[::step]
    radar.add_product_CR_xy(east, north)
    radar.add_product_CAPPI_xy(east, north, 2000)
    assert radar.product.CR_native.shape == (east.size, north.size)
    assert radar.product.CAPPI_2000_native.shape == (east.size, north.size)
radar.add_product_CAPPI_3d_xy(x, y, z)
radar.add_product_VIL_xy(x, y, z)
radar.add_product_ET_xy(x, y, z)

lon = np.linspace(118.2, 119.4, 61)
lat = np.linspace(31.5, 32.5, 51)
radar.add_product_CR_lonlat(lon, lat)
radar.add_product_CAPPI_lonlat(lon, lat, 2000)
radar.add_product_VIL_lonlat(lon, lat, z)
radar.add_product_ET_lonlat(lon, lat, z)
for name, field in radar.product.data_vars.items():
    print(name, field.shape, np.isfinite(field.values).sum())

grid = grid_3d_network_xy([radar], x, y, z)
print(grid.network_3d.dims, grid.network_3d.shape)
