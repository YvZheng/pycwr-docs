"""Check a 3132-byte SC volume. Place the original Z9240 file beside this script."""
import bz2
from pathlib import Path

import numpy as np
from pycwr import iter_sweeps, read_array, read_auto
from pycwr.io import read_SAB
from pycwr.io.BaseDataProtocol.SABProtocol import record_layout
from pycwr.io.util import radar_format

path = Path("Z_RADR_I_Z9240_20190703101340_O_DOR_SC_CAP.bin.bz2")
buf = bz2.decompress(path.read_bytes())
print(radar_format(str(path)), record_layout(len(buf), buf))
auto = read_auto(str(path))
fixed = read_SAB(str(path))
print(auto.nsweeps, auto.nrays, auto.fields[0].dBZ.shape)
print(np.unique(np.concatenate([s.time.values for s in auto.fields])))
print(auto.fields[0].range.values[[0, -1]])

# The sweeps in this file are not split. Compare them in acquisition order.
n = 0
for i, arrays in enumerate(iter_sweeps(str(path))):
    for field in ("dBZ", "V", "W"):
        values = auto.fields[i][field].values
        np.testing.assert_equal(values, fixed.fields[i][field].values)
        np.testing.assert_equal(values, arrays[field])
        n += values.size
assert i + 1 == auto.nsweeps
np.testing.assert_equal(read_array(str(path), "dBZ"), auto.fields[0].dBZ.values)
print(n)
