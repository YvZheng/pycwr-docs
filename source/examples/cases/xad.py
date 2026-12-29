"""Read the supplied ZSE01 XAD volume. The offsets below apply to this file only."""
import bz2
import struct

import matplotlib.pyplot as plt
import numpy as np
from pycwr import iter_sweeps, read_array
from pycwr.draw.RadarPlot import plot_az_ranges

path = "Z_RADR_I_ZSE01_20220810080115_O_DOR_XAD_CAR.bin.bz2"
z = read_array(path, field="dBZ", sweep=0, max_range_km=43.2)
counts = []
for i, row in enumerate(iter_sweeps(path, fields="dBZ")):
    full = row["dBZ"]
    assert full.shape == (400, 14400)
    if i == 0:
        np.testing.assert_equal(z, full[:, :1440])
    assert np.isnan(full[:, 1440:]).all()
    counts.append(np.isfinite(full).sum())
print(z.shape, len(counts), counts[0], sum(counts))

# The array reader returns values only. Read the measured pointing angles.
with bz2.open(path, "rb") as f:
    header = f.read(3488)
    assert header[32:37] == b"NADPA"
    step, = struct.unpack_from("<i", header, 416 + 44)
    angles = [struct.unpack_from("<ff", f.read(317216), 20) for _ in range(400)]
az, el = np.asarray(angles).T
ranges = step * np.arange(1, z.shape[1] + 1)
fig, ax = plt.subplots(figsize=(8, 7), layout="constrained")
plot_az_ranges(ax, ranges, az, el, z, field_name="dBZ", clabel="dBZ",
               extent_km=(-44, 44, -44, 44), labels=("East (km)", "North (km)"))
ax.set_title(f"ZSE01    Reflectivity    {el[0]:.2f}°\n10 Aug 2022 08:01:15 (file name)")
fig.savefig("xad-ppi.png", dpi=180)
