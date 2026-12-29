import numpy as np
import matplotlib.pyplot as plt
from pycwr import read_auto

radar = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
vad = radar.retrieve_vad(sweeps=[0], field_name="V", max_range_km=40)
field = radar.get_sweep_field(0, "V", sort_by_azimuth=True)
ring = field.sel(range=20000)
j = np.flatnonzero(vad.range[0].values == 20000)[0]
fit = vad.isel(sweep=0, gate=j)
print(int(fit.valid_count), f"{fit.azimuth_coverage_deg.item():.1f}°")
print(f"{fit.u.item():.2f} {fit.v.item():.2f} {fit.fit_rmse.item():.2f}")

az = np.deg2rad(ring.azimuth.values)
el = np.deg2rad(ring.elevation.values)
model = ((fit.u.item() * np.sin(az) + fit.v.item() * np.cos(az))
         * np.cos(el) + fit.radial_offset.item())
rmse = np.sqrt(np.nanmean((ring.values - model) ** 2))
np.testing.assert_allclose(rmse, fit.fit_rmse.item())
fig, ax = plt.subplots(figsize=(8, 4))
ax.scatter(ring.azimuth, ring, s=7, c="#155e75", label="Observed")
ax.plot(ring.azimuth, model, color="#b44313", lw=2, label="VAD")
ax.axhline(0, lw=0.7, color="0.65")
ax.set(xlim=(0, 360), xticks=range(0, 361, 60),
       xlabel="Azimuth (°)", ylabel="Radial velocity (m/s)",
       title="Nanjing   1 Jul 2016   00:10–00:11 UTC   0.5°   20 km")
ax.legend(frameon=False)
fig.savefig("vad.png", dpi=180, bbox_inches="tight")
