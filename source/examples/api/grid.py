"""Grid the ZG170 volume on both backends and integrate a reflectivity column."""
import numpy as np
from pycwr import read_auto
from pycwr.core import RadarGrid, RadarGridC, RadarProduct

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
missing = -999.0
radar.get_vol_data("dBZ", fillvalue=missing, range_mode="native")
az, rg, el, data, h, lon, lat = radar.vol
east = np.arange(-30000.0, 30001.0, 2000.0)
north = np.arange(-20000.0, 40001.0, 2000.0)
x, y = np.meshgrid(east, north, indexing="ij")
heights = np.arange(1000.0, 4001.0, 500.0)
fields = (az, rg, el, data)
volumes = []
for grid in (RadarGrid, RadarGridC):
    ppi = grid.ppi_to_grid(az[0], rg[0], el[0], data[0], h, x, y, missing)
    cr = grid.get_CR_xy(*fields, h, x, y, missing)
    plane = grid.get_CAPPI_xy(*fields, h, x, y, heights[0], missing)
    cube = grid.get_CAPPI_3d(*fields, h, x, y, heights, missing)
    np.testing.assert_allclose(plane, cube[0])
    # One site checks the offsets and dimensions of the mosaic operation.
    mosaic = grid.get_mosaic_CAPPI_3d(
        [az], [rg], [el], [data], np.array([0.]), np.array([0.]),
        np.array([h]), x, y, heights, missing,
    )
    np.testing.assert_allclose(mosaic, cube)
    volumes.append(cube)
np.testing.assert_allclose(*volumes, atol=1e-5)

linear = RadarProduct.dBZ_to_linear(plane[plane != missing])
composite = RadarProduct.derive_cr(cube)
vil = RadarProduct.derive_vil(cube, heights)
et, topped = RadarProduct.derive_et(cube, heights, return_topped=True)
print(cube.shape, linear.size, np.isfinite(composite).sum())
print(round(float(np.nanmax(vil)), 2), np.nanmax(et), topped.sum())
