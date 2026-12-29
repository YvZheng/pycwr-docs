"""Plot one sweep from Cartesian coordinates and from polar coordinates."""
import matplotlib.pyplot as plt
from pycwr import read_auto
from pycwr.draw.RadarPlot import (
    ColorbarOptions, PlotStyle, add_rings, plot_az_ranges, plot_xy,
)
from pycwr.draw.colormap.cm import revcmap

r = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
z = r.get_sweep_field(0, "dBZ", sort_by_azimuth=True)
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 5), layout="constrained")
plot_xy(a, z.x, z.y, z)
add_rings(a, [10, 20, 30])
plot_az_ranges(b, z.range, z.azimuth, z.elevation, z)
fig.savefig("coordinates.png")

# These records describe a style. They do not render it.
style = PlotStyle(cmap="viridis", colorbar=ColorbarOptions(label="dBZ"))
print(style.colorbar.label)
channel = {"red": [(0.0, 0.0, 0.0), (1.0, 1.0, 1.0)]}
print(revcmap(channel)["red"])
