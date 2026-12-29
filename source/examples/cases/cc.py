"""Check the model field, an observed CC radial and the first PPI."""
from pathlib import Path
import numpy as np
from pycwr import read_auto
from pycwr.io import radar_format
from pycwr.draw import plot_ppi

path = Path("2023072515C.06V")
with path.open("rb") as stream:
    header = stream.read(1024)
    print(header[116:136].split(b"\0")[0].decode("ascii"), radar_format(path))
    # The first 500 signed words are reflectivity on this particular radial.
    codes = np.frombuffer(stream.read(1000), dtype="<i2")

volume = read_auto(path)
z = volume.fields[0].dBZ
expected = np.where(codes == -32768, np.nan, codes / 10).astype("float32")
np.testing.assert_equal(z.values[0], expected)
print(volume.nsweeps, volume.nrays, z.shape, int(z.count()), round(float(z.max()), 1))
print(z.range.values[[0, -1]])
plot_ppi(volume, field="dBZ", sweep=0, save="cc.png",
         title="Aksu   Z9997   25 Jul 2023   15:06 file time   0.5°")
