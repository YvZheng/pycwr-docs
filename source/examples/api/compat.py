from io import StringIO

import numpy as np
from pycwr.io import read_auto

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
volume = read_auto(path)
radar = volume.to_pyart_radar(use_external=False, field_names=["dBZ", "V"])
print(radar.nsweeps, radar.nrays, radar.ngates, sorted(radar.fields))
report = StringIO()
radar.info(level="compact", out=report)
assert "reflectivity" in report.getvalue()

name = "reflectivity"
radar.check_field_exists(name)
assert list(radar.iter_start_end()) == list(zip(radar.iter_start(), radar.iter_end()))
for i, section in enumerate(radar.iter_slice()):
    first, last = radar.get_start_end(i)
    assert (first, last) == (radar.get_start(i), radar.get_end(i))
    assert section == radar.get_slice(i) == slice(first, last + 1)
    print(i, first, last, radar.get_nyquist_vel(i))

sweeps = zip(radar.iter_field(name), radar.iter_azimuth(), radar.iter_elevation())
for i, (z, az, el) in enumerate(sweeps):
    np.testing.assert_equal(radar.get_azimuth(i), az)
    np.testing.assert_equal(radar.get_elevation(i), el)
    np.testing.assert_equal(radar.get_field(i, name, copy=True), z)
    np.testing.assert_equal(z.filled(np.nan), volume.fields[i].dBZ.values)
