"""Check sweep order, time and range coordinates in an RSTM type 16 file."""
from argparse import ArgumentParser

import numpy as np
from pycwr.io import read_PA
from pycwr.io.PAFile import PABaseData, PA2NRadar

parser = ArgumentParser(description=__doc__)
parser.add_argument("path", nargs="?", default="pa.bin")
parser.add_argument("--pyart", action="store_true", help="check a shared range grid")
args = parser.parse_args()

volume = read_PA(args.path)
for i, sweep in enumerate(volume.fields):
    print(i, sweep.sizes["time"], sweep.range.values[:2])
    if "dBZ" in sweep:
        z = volume.get_sweep_field(i, "dBZ", range_mode="native")
        print("native dBZ", z.shape, z.range.values[:2])

# Cut order can differ from acquisition order.
raw = PABaseData(args.path)
adapter = PA2NRadar(raw)
print(raw.filename, raw.get_sitename(), raw.get_scan_type(), raw.nsweeps, raw.nrays)
print(raw.get_latitude_longitude_altitude_frequency())
print(raw.header["TaskConfig"]["RayOrder"], volume.metadata["ray_times_increase"])
print("Last input ray", raw.LengthOfData, "bytes,", raw.MomentNum, "moments")
print("Fields with a separate range axis", sorted(adapter.extended_fields))
start = raw.get_sweep_start_ray_index()
end = raw.get_sweep_end_ray_index()
for reader in (raw, adapter):
    np.testing.assert_equal(end - start + 1, reader.get_rays_per_sweep())
    np.testing.assert_equal(reader.get_scan_time(), adapter.get_scan_time())
    np.testing.assert_equal(reader.get_azimuth(), adapter.azimuth)
    np.testing.assert_equal(reader.get_nyquist_velocity()[start],
                            adapter.get_NRadar_nyquist_speed())
    np.testing.assert_equal(reader.get_unambiguous_range()[start],
                            adapter.get_NRadar_unambiguous_range())
elevation = raw.get_elevation()
np.testing.assert_equal(adapter.get_elevation(), np.where(elevation > 180, elevation - 360, elevation))
np.testing.assert_equal(adapter.get_fixed_angle(), volume.scan_info.fixed_angle.values)
np.testing.assert_equal(adapter.get_nbins_per_sweep(), [s.sizes["range"] for s in volume.fields])
np.testing.assert_equal(adapter.get_range_per_radial(adapter.bins_per_sweep[0]),
                        volume.fields[0].range.values)
if "dBZ" in raw.radial[0]["fields"]:
    z = volume.get_sweep_field(0, "dBZ", range_mode="native")
    np.testing.assert_allclose(adapter.get_dbz_range_per_radial(z.sizes["range"]), z.range.values)

checked = adapter.ToPRD()
for i, sweep in enumerate(checked.fields):
    np.testing.assert_equal(sweep.range.values, volume.fields[i].range.values)
    np.testing.assert_equal(sweep.time.values, volume.fields[i].time.values)
    rays = raw.radial[start[i]:end[i] + 1]
    if any("dBZ" in ray["fields"] for ray in rays):
        z = volume.get_sweep_field(i, "dBZ", range_mode="native")
        for j, ray in enumerate(rays):
            row = ray["fields"].get("dBZ")
            if row is not None:
                np.testing.assert_equal(z.values[j, :row.size], row)
if args.pyart:
    for export in (adapter.to_pyart_radar, adapter.ToPyartRadar):
        radar = export(use_external=False, range_mode="native")
        np.testing.assert_equal(radar.nrays, raw.nrays)
        np.testing.assert_equal(radar.sweep_start_ray_index["data"], start)
        grid = radar.range["data"].astype(float)
        print("shared range [m]", grid[[0, -1]])
        for i, sweep in enumerate(volume.fields):
            if "dBZ" not in sweep:
                continue
            z = volume.get_sweep_field(i, "dBZ", range_mode="native")
            index = np.searchsorted(grid, z.range.values - 1e-6)
            np.testing.assert_allclose(grid[index], z.range.values, rtol=0, atol=1e-6)
            values = radar.get_field(i, "reflectivity").filled(np.nan)
            np.testing.assert_equal(values[:, index], z.values)
