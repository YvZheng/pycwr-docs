import numpy as np
from pycwr.io import read_auto

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
radar = read_auto(path).to_pyart_radar(use_external=False, field_names=["dBZ"])
radar.init_rays_per_sweep()
radar.init_gate_x_y_z()
radar.init_gate_longitude_latitude()
radar.init_gate_altitude()

x, y, z = radar.get_gate_x_y_z(0)
xe, ye, ze = radar.get_gate_x_y_z(0, edges=True)
lat, lon, alt = radar.get_gate_lat_lon_alt(0, reset_gate_coords=True)
print(radar.rays_per_sweep["data"], x.shape, xe.shape)
print(lat[0, 0], lon[0, 0], alt[0, 0])
np.testing.assert_allclose(alt, z + radar.altitude["data"][0])
for key, values in zip(("x", "y", "z", "latitude", "longitude", "altitude"),
                       (x, y, z, lat, lon, alt)):
    full = getattr(radar, "gate_" + key)["data"]
    np.testing.assert_allclose(full[radar.get_slice(0)], values)
