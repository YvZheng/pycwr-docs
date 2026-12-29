from pycwr.configure.pyart_lazydict import LazyLoadDict
from pycwr.io import read_array

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
field = LazyLoadDict({"units": "dBZ"})
field.set_lazy("data", lambda: read_array(path, "dBZ", sweep=0))
other = field.copy()
print(list(other))
z = field["data"]
assert field.has_key("data") and field["data"] is z
print(z.shape, field["units"])
