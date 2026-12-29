"""Inspect the supplied FSM00 NetCDF file without assuming units or scan timing."""
from datetime import datetime, timezone

import matplotlib.pyplot as plt
import numpy as np
from netCDF4 import Dataset
from pycwr.io.util import radar_format

path = "Z_RADR_I_FSM00_20210902123230_O_DOR_ETW_CAP_FMT.nc"
print("PyCWR format:", radar_format(path))
with Dataset(path) as f:
    print(f.data_model, f.RadType, f.RadScan, f.TaskName)
    print("Unix seconds assumption:", datetime.fromtimestamp(int(f.RadTime), timezone.utc))
    for name in ("Dim1", "Dim2", "Dim3"):
        x = f[name][:]
        print(name, x.size, x[0], x[-1], getattr(f[name], "units", None))
    print(f["ref"].dimensions, f["ref"].shape)
    # Mask _FillValue, then count non-missing entries in each layer.
    counts = {}
    for key in ("ref", "vel", "wid", "zdr", "rhv", "pdp", "kdp"):
        counts[key] = np.array([np.ma.count(layer) for layer in f[key]])
        valid = np.flatnonzero(counts[key])
        np.testing.assert_array_equal(valid, np.arange(42))
        print(key, counts[key].sum(), valid[0], valid[-1])
    print("ref, layer 0:", counts["ref"][0])
    print("rhv > 1:", sum(np.count_nonzero(layer.compressed() > 1) for layer in f["rhv"]))
    print("rhv maximum:", max(float(layer.max()) for layer in f["rhv"] if layer.count()))
    times = {float(t) for layer in f["tim"] for t in np.unique(layer.compressed())}
    print("Distinct tim values:", sorted(times))

fig, ax = plt.subplots(figsize=(8, 3.5), layout="constrained")
ax.bar(np.arange(len(counts["ref"])), counts["ref"], width=0.85, color="#125c72")
ax.set(xlabel="Dim1 index (zero-based)", ylabel="Non-missing ref samples",
       title="FSM001    ETW / VPPI    2 Sep 2021 12:32:30 (file name)",
       xlim=(-1, 64), xticks=[0, 10, 20, 30, 40, 50, 60, 63])
fig.savefig("etw-counts.png", dpi=180)
