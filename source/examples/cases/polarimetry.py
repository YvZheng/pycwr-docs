import numpy as np
from pycwr import read_auto
from pycwr.draw import plot_ppi
from pycwr.retrieve import HYDROMETEOR_CLASSES

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
print(f"{radar.scan_info.frequency.item():.3f} GHz")
qc = radar.apply_dualpol_qc(sweeps=[0], inplace=False, band="X")
s = qc.fields[0]
print(int(s.dBZ.count()), int(s.QC_MASK.sum()), int(s.PIA.count()))
print(f"{s.PIA.median().item():.2f} dB")
unadjusted = s.PIA.isnull() & s.Zc.notnull()
print(int(unadjusted.sum()), int(((s.CC > 1) & s.QC_MASK).sum()))
np.testing.assert_array_equal(s.Zc.values[unadjusted], s.dBZ.values[unadjusted])

classified = qc.classify_hydrometeors(
    sweeps=[0], band="X", confidence_field="HCL_CONF", inplace=False
)
h = classified.fields[0]
codes, counts = np.unique(h.HCL.values[np.isfinite(h.HCL)], return_counts=True)
for code, count in zip(codes, counts):
    print(int(code), int(count))

names = [f"{i} {name}" for i, name in enumerate(HYDROMETEOR_CLASSES, 1)]
plot_ppi(classified, field="HCL", sweep=0, extent_km=[-45, 15, -15, 45],
         cbar_ticklabels=names, clabel="Hydrometeor class",
         title="ZG170   29 Mar 2026   06:48 UTC   1.8°",
         save="classification.png")
