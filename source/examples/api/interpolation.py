"""Interpolate one observed pair of rays around the centre of four gates."""
import numpy as np
from pycwr import read_auto
from pycwr.core import RadarGrid, RadarGridC

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
radar.get_vol_data("dBZ")
az, rg, el, data, h, lon, lat = radar.vol
ok = data[0] != -999.0
i, j = np.argwhere(ok[:-1, :-1] & ok[:-1, 1:] & ok[1:, :-1] & ok[1:, 1:])[0]
a0, a1 = az[0][i:i+2]
r0, r1 = rg[0][j:j+2]
a, r = (a0 + a1) / 2, (r0 + r1) / 2
block = data[0][i:i+2, j:j+2]
for backend in (RadarGrid, RadarGridC):
    x, y, z = backend.antenna_to_cartesian(r, a, el[0], h)
    np.testing.assert_allclose(backend.xy_to_azimuth(x, y), a)
    np.testing.assert_allclose(backend.cartesian_to_antenna(x, y, z, h),
                               [a, r, el[0]], atol=1e-4)
    np.testing.assert_allclose(backend.xye_to_antenna(x, y, el[0], h),
                               [a, r, z], atol=1e-4)
    edge = backend.interp_azimuth(a, a0, a1, *block[:, 0], -999.0)
    centre = backend.interp_ppi(a, r, a0, a1, r0, r1, *block.ravel(), -999.0)
    np.testing.assert_allclose([edge, centre], [block[:, 0].mean(), block.mean()])
print(edge, centre)
