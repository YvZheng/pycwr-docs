from pycwr import read_auto
from pycwr.draw import plot_ppi

radar = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
stamp = "Nanjing    1 Jul 2016    00:10 UTC"
plot_ppi(radar, field="dBZ", sweep=0, range_mode="native",
         title=f"{stamp}    Reflectivity    0.5°", save="reflectivity.png")

# Doppler
plot_ppi(radar, field="V", sweep=0, range_mode="native",
         title="Nanjing    1 Jul 2016    00:10–00:11 UTC    Radial velocity    0.5°",
         save="velocity.png")

# Transect
from pycwr.draw import plot_section

plot_section(radar, field="dBZ", start=(-130, -80), end=(130, 80),
             point_units="km", range_mode="native",
             title="Nanjing    1 Jul 2016    00:10–00:16 UTC    SW to NE",
             labels=("Distance from start (km)", "Altitude MSL (km)"),
             save="transect.png")

# CAPPI
import numpy as np
import matplotlib.pyplot as plt
from pycwr.draw.RadarPlot import plot_xy

axis = np.arange(-150_000, 150_001, 1_000)
radar.add_product_CAPPI_xy(axis, axis, level_height=3000, range_mode="native")
data = radar.product["CAPPI_3000_native"]
x, y = np.meshgrid(axis, axis, indexing="ij")
fig, ax = plt.subplots(figsize=(7, 7))
plot_xy(ax, x, y, data, extent_km=[-150, 150, -150, 150])
ax.set_title("Nanjing    1 Jul 2016    00:10–00:16 UTC    CAPPI 3 km MSL")
fig.savefig("nanjing-cappi-3km.png", dpi=150, bbox_inches="tight")
plt.close(fig)
print(data.shape, int(data.count()), float(data.max()))
