"""Compare fixed and range-dependent interpolation on observed ZG170 gates."""
import numpy as np
from pycwr import read_auto
from pycwr.interp import RadarInterp as ri

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
s = radar.fields[0]
points = (s.x.values.ravel(), s.y.values.ravel())
values = s.dBZ.values.ravel()
axis = np.arange(-10000.0, 10001.0, 1000.0)
target = np.meshgrid(axis, axis)
weights = ri.get_weight(np.array([0., 500., 1000.]), 1000.)
print(weights.round(3))
fixed = ri.radar_interp2d(points, values, tuple(target), around_r=1000.)
adaptive = ri.radar_interp2d_var(points, values, tuple(target), bandwidth=1.)
print(np.isfinite(fixed).sum(), np.isfinite(adaptive).sum())
