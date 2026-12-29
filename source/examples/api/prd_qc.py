import numpy as np
from pycwr.io import read_auto

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
radar = read_auto(path)
qc = radar.apply_dualpol_qc(sweeps=[0], band="X")
result = qc.classify_hydrometeors(sweeps=[0], band="X")
print(result.fields[0]["HCL"].shape)
qc.add_hydrometeor_classification(sweeps=[0], band="X")
np.testing.assert_equal(qc.fields[0].HCL.values, result.fields[0].HCL.values)
