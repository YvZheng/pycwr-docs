"""Check signed velocity colours at the breakpoints, then map a real sweep."""
import numpy as np
from pycwr import read_auto
from pycwr.draw import get_color_scale

scale = get_color_scale("V", missing_color="transparent", under_color="black")
test = np.array([-5, -1, 0, 1, 5, np.nan, np.nan, np.nan])
colors = scale.rgba(test, below_threshold=np.arange(test.size) == 6,
                    range_folded=np.arange(test.size) == 7, bytes=True)
print(colors.tolist())
assert (colors[1:4, :3] == 224).all()

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
v = radar.get_sweep_field(0, "V", range_mode="native")
rgba = scale.rgba(v.values, bytes=True)
print(scale.ticks, rgba.shape, rgba.dtype)
