import numpy as np
import matplotlib.pyplot as plt
import pyart
from pycwr.core.transforms import geographic_to_cartesian_aeqd
from pycwr.draw.RadarPlot import CartesianReferenceOptions, plot_xy
from pycwr.interp import compose_network_volume

files = ["KBMX20220330_235713_V06", "KGWX20220330_235959_V06"]
lat0, lon0 = 33.5, -87.55
volumes, sites = [], []
for file in files:
    radar = pyart.io.read_nexrad_archive(file, include_fields=["reflectivity"])
    x, y = geographic_to_cartesian_aeqd(
        radar.longitude["data"], radar.latitude["data"], lon0, lat0
    )
    sites.append((x.item(), y.item()))
    grid = pyart.map.grid_from_radars(
        (radar,), grid_shape=(3, 121, 151),
        grid_limits=((2000, 6000), (-120000, 120000), (-150000, 150000)),
        grid_origin=(lat0, lon0), grid_origin_alt=0,
        fields=["reflectivity"], roi_func="constant", constant_roi=1500,
        weighting_function="Barnes2",
    )
    volumes.append(grid.fields["reflectivity"]["data"].filled(np.nan))

gx, gy = np.meshgrid(grid.x["data"], grid.y["data"])
mosaic, count = compose_network_volume(
    volumes, sites, gx, gy, method="nearest", fillvalue=np.nan
)
print(mosaic.shape, int((count[0] == 2).sum()))
print(np.nanmax(mosaic, axis=(1, 2)).round(1))
overlap = count[0] == 2
difference = np.abs(volumes[0][0] - volumes[1][0])
print(f"{np.median(difference[overlap]):.1f} dB")

fig, ax = plt.subplots(figsize=(8.4, 5.6))
plot_xy(ax, gx, gy, mosaic[0], extent_km=[-150, 150, -120, 120],
        reference_options=CartesianReferenceOptions(visible=False),
        labels=("East (km)", "North (km)"), clabel="dBZ")
for name, (x, y) in zip(files, sites):
    ax.plot(x / 1000, y / 1000, "k^")
    ax.annotate(name[:4], (x / 1000, y / 1000), xytext=(6, -4),
                textcoords="offset points", backgroundcolor="white")
ax.set_title("Reflectivity    30 Mar 2022   23:57 / 23:59 UTC    2 km MSL")
fig.savefig("network.png", dpi=180, bbox_inches="tight")
