import numpy as np
from pycwr.io import radar_format, read_auto, read_CC
from pycwr.io.CCFile import CCBaseData, CC2NRadar

path = "2023072515C.06V"
assert radar_format(path) == "CC"
volume = read_auto(path)
z = volume.fields[0]["dBZ"].values
print(volume.nsweeps, volume.nrays, volume.scan_info.fixed_angle.values[0])
print(z.shape, np.isfinite(z).sum(), round(float(np.nanmax(z)), 1))
np.testing.assert_equal(z, read_CC(path).fields[0]["dBZ"].values)

# Compare the header, individual rays and the converted volume.
raw = CCBaseData(path)
data = CC2NRadar(raw)
print(raw.get_sitename(), raw.get_scan_type())
print(raw.get_latitude_longitude_altitude_frequency())
print(raw.get_scan_time()[[0, -1]])
for reader in (raw, data):
    start = reader.get_sweep_start_ray_index()
    end = reader.get_sweep_end_ray_index()
    counts = reader.get_rays_per_sweep()
    np.testing.assert_equal(counts, end - start + 1)
    np.testing.assert_equal(reader.get_scan_time(), data.get_scan_time())
    np.testing.assert_equal(reader.get_azimuth(), data.azimuth)
    np.testing.assert_equal(reader.get_elevation(), data.elevation)
    np.testing.assert_equal(reader.get_unambiguous_range()[start],
                            data.get_nradar_unambiguous_range())
    np.testing.assert_allclose(reader.get_nyquist_velocity()[start],
                               data.get_nradar_nyquist_speed())

np.testing.assert_equal(data.get_fixed_angle(), volume.scan_info.fixed_angle.values)
np.testing.assert_equal(data.get_NRadar_nyquist_speed(), data.get_nradar_nyquist_speed())
np.testing.assert_equal(data.get_NRadar_unambiguous_range(),
                        data.get_nradar_unambiguous_range())
for i, count in enumerate(data.get_nbins_per_sweep()):
    sweep = volume.fields[i]
    np.testing.assert_equal(data.get_range_per_radial(count), sweep.range.values)
    for name in ("dBZ", "V", "W"):
        rays = raw.radial[start[i]:end[i] + 1]
        values = np.vstack([ray["fields"][name] for ray in rays])
        np.testing.assert_equal(values, sweep[name].values)

for convert in (data.to_prd, data.ToPRD):
    np.testing.assert_equal(convert().fields[0]["dBZ"].values, z)
for convert in (data.to_pyart_radar, data.ToPyartRadar):
    radar = convert(use_external=False)
    np.testing.assert_equal(radar.get_field(0, "reflectivity").filled(np.nan), z)
