"""Check a 1024 + N × 4000 byte SC/CD volume against its ray records."""
from argparse import ArgumentParser

import numpy as np
from pycwr.io import read_SC
from pycwr.io.SCFile import SCBaseData, SC2NRadar

parser = ArgumentParser(description=__doc__)
parser.add_argument("path", nargs="?", default="sc_cd.bin")
parser.add_argument("--pyart", action="store_true", help="check a shared range grid")
args = parser.parse_args()

volume = read_SC(args.path)
for i, sweep in enumerate(volume.fields):
    print(i, sweep.dBZ.shape, sweep.range.values[[0, -1]])

# Compare the public reader with the decoded header and individual ray records.
raw = SCBaseData(args.path)
adapter = SC2NRadar(raw)
print(raw.filename, raw.get_sitename(), raw.get_scan_type(), raw.nsweeps, raw.nrays)
print(raw.get_latitude_longitude_altitude_frequency())
print(raw.get_scan_time()[[0, -1]])
print("First sweep V limit [m/s]", raw.MaxV)
print("Padded dBZ matrix", adapter.fields["dBZ"].shape)
np.testing.assert_equal(raw.sweep_end_ray_index_add1, adapter.sweep_end_ray_index + 1)
np.testing.assert_equal(adapter.fields["dBZ"].shape, (adapter.nrays, adapter.max_bins))
for reader in (raw, adapter):
    start = reader.get_sweep_start_ray_index()
    end = reader.get_sweep_end_ray_index()
    np.testing.assert_equal(end - start + 1, reader.get_rays_per_sweep())
    np.testing.assert_equal(reader.get_scan_time(), adapter.get_scan_time())
    np.testing.assert_equal(reader.get_azimuth(), adapter.azimuth)
    np.testing.assert_equal(reader.get_elevation(), adapter.elevation)
    np.testing.assert_allclose(reader.get_nyquist_velocity()[start],
                               adapter.get_nradar_nyquist_speed())
    np.testing.assert_equal(reader.get_unambiguous_range()[start],
                            adapter.get_nradar_unambiguous_range())

np.testing.assert_equal(adapter.get_fixed_angle(), volume.scan_info.fixed_angle.values)
np.testing.assert_equal(adapter.get_NRadar_nyquist_speed(), adapter.get_nradar_nyquist_speed())
np.testing.assert_equal(adapter.get_NRadar_unambiguous_range(),
                        adapter.get_nradar_unambiguous_range())
for i, n in enumerate(adapter.get_nbins_per_sweep()):
    sweep = volume.fields[i]
    expected = np.arange(1, n + 1) * (raw.header["binWidth"][i] / 10.)
    np.testing.assert_allclose(sweep.range.values, expected)
    if i == 0:
        np.testing.assert_allclose(adapter.get_range_per_radial(n), expected)
    rays = raw.radial[raw.sweep_start_ray_index[i]:raw.sweep_end_ray_index_add1[i]]
    for name in ("dBZ", "dBT", "V", "W"):
        values = np.stack([ray["fields"][name] for ray in rays])
        np.testing.assert_equal(values, sweep[name].values)

for convert in (adapter.to_prd, adapter.ToPRD):
    np.testing.assert_equal(convert().fields[0].dBZ.values, volume.fields[0].dBZ.values)
if args.pyart:
    for export in (adapter.to_pyart_radar, adapter.ToPyartRadar):
        radar = export(use_external=False)
        for i, sweep in enumerate(volume.fields):
            grid = radar.range["data"].astype(float)
            index = np.searchsorted(grid, sweep.range.values - 1e-6)
            np.testing.assert_allclose(grid[index], sweep.range.values, rtol=0, atol=1e-6)
            values = radar.get_field(i, "reflectivity").filled(np.nan)
            np.testing.assert_equal(values[:, index], sweep.dBZ.values)
