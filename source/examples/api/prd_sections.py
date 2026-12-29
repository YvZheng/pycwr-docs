import numpy as np
from pycwr.io import read_auto

path = "Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin"
radar = read_auto(path)
line = radar.extract_section((-60, 0), (60, 0), sample_spacing=1000)
geo = radar.extract_section_lonlat((118.2, 32.0), (119.4, 32.0))
cut = radar.extract_rhi(azimuth=45, field_name="reflectivity")
for section in (line, geo, cut):
    name = section.attrs["field_name"]
    assert name == "dBZ"
    print(section[name].shape, np.isfinite(section[name].values).sum())

distance, z, field = radar.get_vcs_data((-60000, 0), (60000, 0), "reflectivity")
np.testing.assert_equal(np.vstack(field), line.dBZ.values)
print(distance[0].shape, field[0].shape)
ground, z, field = radar.get_RHI_data(45, "reflectivity")
np.testing.assert_equal(np.vstack(field), cut.dBZ.values)
print(ground[0].shape, field[0].shape)
