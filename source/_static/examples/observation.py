"""Plot the Nanjing radar observation from the PyCWR gallery."""
import numpy as np
import matplotlib.pyplot as plt
from pycwr import read_auto
from pycwr.draw import plot_ppi
from pycwr.draw.RadarPlot import CartesianReferenceOptions

radar = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
fig = plt.figure(figsize=(8, 8), facecolor="white")
ax = fig.add_axes([0.02, 0.115, 0.96, 0.86])
ppi = plot_ppi(radar, "dBZ", sweep=0, ax=ax, cbar=False, title="",
               range_mode="native", extent_km=[-490, 490, -490, 490],
               reference_options=CartesianReferenceOptions(visible=False))
ax.set_axis_off()
ink = "#364453"
for radius in (100, 200, 300, 400, 460):
    ax.add_patch(plt.Circle((0, 0), radius, fill=False, linewidth=0.8,
                            color=ink, alpha=0.55 if radius == 460 else 0.28))
    if radius == 400:
        ax.text(0, -radius, f"{radius} km", ha="center", va="center",
                fontsize=11, color=ink,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
for angle in np.arange(0, 360, 5):
    rad = np.deg2rad(angle)
    r = np.array([0 if angle % 30 == 0 else 460, 470 if angle % 30 == 0 else 465])
    ax.plot(r * np.sin(rad), r * np.cos(rad), color=ink, alpha=0.24, lw=0.8)
for x, y, direction in [(0, 483, "N"), (-483, 0, "W"), (483, 0, "E"), (0, -483, "S")]:
    ax.text(x, y, direction, color=ink, ha="center", va="center", fontsize=13)
ax.scatter([0], [0], s=35, color=ink, edgecolor="white", zorder=5)
bar = fig.colorbar(ppi.artist, cax=fig.add_axes([0.065, 0.053, 0.79, 0.034]),
                   orientation="horizontal", ticks=np.arange(5, 76, 10))
bar.set_ticklabels(["5", "15", "25", "35", "45", "55", "65", "≥75"])
bar.ax.tick_params(labelsize=13, length=0, colors=ink)
bar.ax.text(1.04, 0.5, "dBZ", transform=bar.ax.transAxes, color=ink,
            fontsize=14, va="center")
bar.outline.set_visible(False)
fig.savefig("observation.png", dpi=180)
plt.close(fig)
