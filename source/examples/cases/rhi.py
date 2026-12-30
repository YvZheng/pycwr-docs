import matplotlib.pyplot as plt
import numpy as np
import pyart
from pycwr.core.NRadar import PRD
from pycwr.draw import Graph, plot_rhi

src = pyart.io.read_mdv(pyart.testing.MDV_RHI_FILE)
elevation = src.elevation["data"]
keep = elevation <= 90
dbz = src.fields["reflectivity"]["data"][keep].filled(np.nan)
n, m = dbz.shape
params = src.instrument_parameters
time = np.array(pyart.util.datetime_utils.datetimes_from_radar(src), dtype="datetime64[ms]")
radar = PRD(
    fields={"dBZ": dbz}, scan_type="rhi", time=time[keep],
    range=src.range["data"], azimuth=src.azimuth["data"][keep],
    elevation=elevation[keep], latitude=src.latitude["data"][0],
    longitude=src.longitude["data"][0], altitude=src.altitude["data"][0],
    sweep_start_ray_index=np.array([0]), sweep_end_ray_index=np.array([n - 1]),
    fixed_angle=src.fixed_angle["data"], bins_per_sweep=[m],
    nyquist_velocity=params["nyquist_velocity"]["data"][:1],
    unambiguous_range=params["unambiguous_range"]["data"][:1],
    frequency=np.nan, nrays=n, nsweeps=1, sitename="ARM SGP C-SAPR",
)

section = radar.extract_rhi()
np.testing.assert_array_equal(section.dBZ.values, dbz)
print(section.dBZ.shape, round(float(section.dBZ.max()), 2))
result = plot_rhi(
    radar, height_km=(0, 16), figsize=(8, 6.5),
    title="ARM SGP C-SAPR    20 May 2011  11:00 UTC    Reflectivity   189°",
    labels=("Ground range (km)", "Altitude MSL (km)"),
)
result.ax.set_xlim(0, 15)
result.fig.savefig("rhi.png", dpi=180, bbox_inches="tight")

# With existing axes, select the measured RHI sweep by index.
fig, ax = plt.subplots()
mesh = Graph(radar).plot_rhi(ax, 0, "dBZ", height_km=(0, 16))
fig.canvas.draw()
print(mesh.get_array().size)
plt.close(fig)
