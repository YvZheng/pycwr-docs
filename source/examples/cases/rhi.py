import numpy as np
import xarray as xr
from pycwr.core.NRadar import PRD
from pycwr.draw import Graph, plot_rhi
import matplotlib.pyplot as plt

file = "cfrad.20211011_201733.023_to_20211011_201745.299_DOW8_RHI.nc"
with xr.open_dataset(file) as ds:
    # Exclude antenna transitions and the three rays below the horizon.
    keep = (ds.antenna_transition == 0) & (ds.elevation >= 0)
    scan = ds.isel(time=keep)
    dbz = scan.DBZHC.values
    n, m = dbz.shape
    radar = PRD(
        fields={"dBZ": dbz}, scan_type="rhi",
        time=scan.time.values, range=scan.range.values,
        azimuth=scan.azimuth.values, elevation=scan.elevation.values,
        latitude=scan.latitude.median().item(),
        longitude=scan.longitude.median().item(),
        altitude=scan.altitude.median().item(),
        sweep_start_ray_index=np.array([0]),
        sweep_end_ray_index=np.array([n - 1]),
        fixed_angle=scan.fixed_angle.values, bins_per_sweep=[m],
        nyquist_velocity=scan.nyquist_velocity.values[:1],
        unambiguous_range=scan.unambiguous_range.values[:1],
        frequency=scan.frequency.item() / 1e9,
        nrays=n, nsweeps=1, sitename="DOW8",
    )

section = radar.extract_rhi()
np.testing.assert_array_equal(section.dBZ.values, dbz)
print(section.dBZ.shape, round(float(section.dBZ.max()), 2))
result = plot_rhi(
    radar, height_km=(0, 14), figsize=(9, 4.6),
    title="DOW8    11 Oct 2021  20:17 UTC    Reflectivity   030°",
    labels=("Ground range (km)", "Altitude MSL (km)"),
)
result.ax.set_xlim(0, 70)
result.fig.savefig("rhi.png", dpi=180, bbox_inches="tight")

# With existing axes, select the measured RHI sweep by index.
fig, ax = plt.subplots()
mesh = Graph(radar).plot_rhi(ax, 0, "dBZ", height_km=(0, 14))
fig.canvas.draw()
print(mesh.get_array().size)
plt.close(fig)
