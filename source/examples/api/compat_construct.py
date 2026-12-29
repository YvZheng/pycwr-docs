import numpy as np
from pycwr.core.PyartRadar import Radar
from pycwr.io import read_auto

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
radar = read_auto(path).to_pyart_radar(use_external=False, field_names=["dBZ"])
s = radar.extract_sweeps([1, 3])
print(s.sweep_number["data"], s.nrays, s.get_slice(1))

# Start with the coordinates of two observed sweeps and an empty field mapping.
out = Radar(s.time, s.range, {}, s.metadata, s.scan_type,
            s.latitude, s.longitude, s.altitude, s.sweep_number, s.sweep_mode,
            s.fixed_angle, s.sweep_start_ray_index, s.sweep_end_ray_index,
            s.azimuth, s.elevation, instrument_parameters=s.instrument_parameters)
field = s.fields["reflectivity"]
out.add_field("reflectivity", field)
out.add_field_like("reflectivity", "z_copy", field["data"].copy())
np.testing.assert_equal(out.get_field(0, "z_copy"), radar.get_field(1, "reflectivity"))
assert not np.shares_memory(field["data"], out.fields["z_copy"]["data"])
