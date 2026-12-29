import cartopy.crs as ccrs
import numpy as np
from pycwr import read_auto
from pycwr.core.transforms import geographic_to_cartesian_aeqd
from pycwr.draw import MapOptions, plot_ppi_map

radar = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
dbz = radar.get_sweep_field(0, "dBZ", range_mode="native")
i, j = np.unravel_index(np.nanargmax(dbz.values), dbz.shape)
peak = dbz[i, j]
lon0 = radar.scan_info.longitude.item()
lat0 = radar.scan_info.latitude.item()
lon, lat = peak.lon.item(), peak.lat.item()
x, y = geographic_to_cartesian_aeqd(lon, lat, lon0, lat0)
print(peak.item(), peak.range.item(), peak.z.item())
print(f"{lon:.3f} {lat:.3f} {x.item():.0f} {y.item():.0f}")

options = MapOptions(add_land=False, add_ocean=False, add_lakes=False,
                     add_rivers=False, tick_step_degrees=1)
plot = plot_ppi_map(
    radar, field="dBZ", sweep=0, range_mode="native",
    projection=ccrs.Mercator(), map_options=options,
    extent=(117.0, 120.5, 31.0, 33.5), figsize=(8.5, 6.7),
    title="Nanjing   1 Jul 2016   00:10 UTC   Reflectivity   0.5°",
)
plot.ax.plot(lon0, lat0, "k^", transform=ccrs.PlateCarree(), zorder=21)
plot.ax.plot(lon, lat, "ko", mfc="none", ms=10, mew=1.5,
             transform=ccrs.PlateCarree(), zorder=21)
plot.fig.savefig("peak.png", dpi=180, bbox_inches="tight")
