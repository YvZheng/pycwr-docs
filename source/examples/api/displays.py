"""Plot ZG170 sweep data, products and wind diagnostics on existing axes."""
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
from pycwr import read_auto
from pycwr.draw import Graph, GraphMap, MapOptions, RadarDisplay, RadarMapDisplay
from pycwr.draw.RadarPlot import CartesianReferenceOptions

r = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
g = Graph(r)
assert RadarDisplay(r).Radar is r

fig, axes = plt.subplots(2, 2, figsize=(12, 9), layout="constrained")
a, b, c, d = axes.flat
g.plot_ppi(a, 0, "dBZ", reference_options=CartesianReferenceOptions(visible=False))
g.add_rings(a, [10, 20, 30])
g.add_lines(a, (-20, 0), (20, 0))
g.plot_vcs(b, (-20, 0), (20, 0), "dBZ", height_km=(0, 5))
g.plot_crf(c)
g.plot_cappi(d, level_height=1000)
fig.savefig("products.png")
plt.close(fig)

fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
g.plot_vvp(a, 0, azimuth_step=12, range_step=10, max_range_km=40)
g.plot_wind_profile(b, sweeps=[0, 1, 2], height_step=500, max_range_km=40)
fig.savefig("winds.png")
plt.close(fig)

crs = ccrs.PlateCarree()
m = GraphMap(r, crs)
assert RadarMapDisplay(r, crs).transform is crs
opts = MapOptions(data_crs=crs, add_land=False, add_ocean=False,
                  add_lakes=False, add_rivers=False, add_province_outline=False)
view = dict(extend=(112.7, 113.3, 22.85, 23.45), map_options=opts)
line = ((112.88, 23.14), (113.14, 23.14))
fig = plt.figure(figsize=(13, 9), layout="constrained")
a, b, c = [fig.add_subplot(2, 2, i, projection=crs) for i in (1, 2, 3)]
m.plot_ppi_map(a, 0, "dBZ", **view)
m.add_lines_map(a, *line)
m.plot_crf_map(b, **view)
m.plot_cappi_map(c, 1000, **view)
m.plot_vcs_map(fig.add_subplot(224), *line, "dBZ", height_km=(0, 5))
fig.savefig("geographic.png")
plt.close(fig)
