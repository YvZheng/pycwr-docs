"""Check the file cache and inspect the discrete velocity style."""
from pycwr.GraphicalInterface.web_app import RadarFileCache
from pycwr.GraphicalInterface.web_colors import (
    PALETTES, SPECIAL_COLORS, FieldPalette, build_web_style, get_palette,
)

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
cache = RadarFileCache(max_items=2)
r = cache.get(path)
assert cache.get(path) is r
v = r.get_sweep_field(0, "V", range_mode="native")
style = build_web_style(r, 0, "V", v, range_mode="native", source_gates=True)
print(style.colorbar.ticks, SPECIAL_COLORS["Ring"])
p = get_palette("dBZ")
assert p is PALETTES["dBZ"]
copy = FieldPalette(p.levels, p.labels, p.colors)
print(copy.boundaries(), copy.discrete_cmap("dBZ").N)
print(copy.continuous_cmap("dBZ").name)
