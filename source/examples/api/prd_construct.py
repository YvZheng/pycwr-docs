import numpy as np
from pycwr.core.NRadar import PRD
from pycwr.io import read_auto

volume = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
s = volume.fields[0]
info = volume.scan_info
n, m = s["dBZ"].shape
one = PRD(
    fields={"dBZ": s["dBZ"].values}, scan_type="ppi",
    time=s.time.values, range=s.range.values,
    azimuth=s.azimuth.values, elevation=s.elevation.values,
    latitude=info.latitude.item(), longitude=info.longitude.item(),
    altitude=info.altitude.item(), sweep_start_ray_index=np.array([0]),
    sweep_end_ray_index=np.array([n - 1]), fixed_angle=info.fixed_angle.values[:1],
    bins_per_sweep=np.array([m]), nyquist_velocity=info.nyquist_velocity.values[:1],
    frequency=info.frequency.item(), unambiguous_range=info.unambiguous_range.values[:1],
    nrays=n, nsweeps=1, sitename=volume.sitename,
)
print(one.nsweeps, one.nrays, one.available_fields())
