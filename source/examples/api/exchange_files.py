from pathlib import Path

import numpy as np
from pycwr.io import read_auto, write_sab, write_wsr98d

xband = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
nanjing = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
wsr = write_wsr98d(xband, "ZG170-export.bin.bz2", compresslevel=5)
sab = write_sab(nanjing, "Z9250-export.bin.bz2", radar_type="SA")
for volume, output in [(xband, wsr), (nanjing, sab)]:
    check = read_auto(output)
    assert check.nsweeps == volume.nsweeps
    for i in range(volume.nsweeps):
        for name in ("dBZ", "V", "W"):
            a = volume.get_native_sweep_field(i, name)
            b = check.get_native_sweep_field(i, name)
            np.testing.assert_equal(a.range.values, b.range.values)
            np.testing.assert_allclose(a.values, b.values, equal_nan=True)
    print(Path(output).name, check.nsweeps, check.nrays)

xband.to_wsr98d("ZG170-reflectivity.bin", field_names=["dBZ"])
nanjing.to_sab("Z9250-reflectivity.bin", field_names=["dBZ"])
