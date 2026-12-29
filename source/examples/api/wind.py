"""Inspect horizontal wind diagnostics from a ZG170 volume."""

import numpy as np
from pycwr import read_auto, retrieve
from pycwr.retrieve.WindField import fit_vad_ring

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
name = retrieve.select_velocity_field(radar, sweep=0)
v = radar.get_sweep_field(0, name, sort_by_azimuth=True)
ring = v.sel(range=3000)
args = (ring.azimuth.values, ring.elevation.values, ring.values)
fit = fit_vad_ring(*args)
print(name, fit["valid_count"], round(fit["fit_rmse"], 2))
print(sorted(retrieve.WIND_REFERENCE_NOTES))

# Compare accepted rings, window centres and height bins.
vad = retrieve.retrieve_vad(radar, sweeps=[0], max_range_km=40)
vvp = retrieve.retrieve_vvp(
    radar, 0, azimuth_step=12, range_step=10, max_range_km=40
)
profile = retrieve.retrieve_vwp(
    radar, sweeps=[0, 1, 2], max_range_km=40,
    height_step=500, interpolate_gaps=False
)
print(int(vad.u.count()), int(vvp.u.count()), profile.sample_count.values)

# Sample the wind at two altitudes on small Cartesian and geographic grids.
options = dict(level_heights=[500, 1000], sweeps=[0, 1, 2],
               max_range_km=30, azimuth_step=12, range_step=10)
axis = np.arange(-10000, 10001, 2000)
xy = retrieve.retrieve_wind_volume_xy(radar, axis, axis, **options)
geo = retrieve.retrieve_wind_volume_lonlat(
    radar, np.linspace(112.91, 113.11, 11), np.linspace(23.04, 23.24, 11),
    **options
)
print(xy.u.shape, int(xy.u.count()), int(geo.u.count()))

# Compare the legacy names on a ring and a narrow annulus.
print(np.allclose(retrieve.vad(*args), retrieve.VAD(*args)))
window = (v.azimuth.values, v.elevation.values, v.values[:, 30:45], 91, 9)
u1, v1 = retrieve.vvp(*window)
u2, v2 = retrieve.VVP(*window)
print(np.allclose((u1, v1), (u2, v2)), int((u1 != -999).sum()))
