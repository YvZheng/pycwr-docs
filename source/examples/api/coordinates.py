"""ZG170 gate coordinates, spherical projection and beam edges."""
import numpy as np
from pycwr import read_auto
from pycwr.core import transforms as tr

radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
s = radar.fields[0]
h = radar.scan_info.altitude.item()
ranges = s.range.values
az, el = s.azimuth.values, s.elevation.values
radius = tr.resolve_effective_earth_radius()
assert radius == tr.DEFAULT_EFFECTIVE_EARTH_RADIUS

# Gate 400 along the first ray (zero-based index 399).
r = ranges[399]
x, y, z = tr.antenna_to_cartesian_cwr(r, az[0], el[0], h)
a, distance, elevation = tr.cartesian_xyz_to_antenna(x, y, z, h)
np.testing.assert_allclose([a, distance, elevation], [az[0], r, el[0]], atol=1e-5)
np.testing.assert_allclose(tr.cartesian_xy_elevation_to_range_z(x, y, el[0], h),
                           [a, r, z], atol=1e-5)
print(np.round([x, y, z], 1))

# First gate, with single-precision inputs.
near, bearing, tilt, height = np.float32([ranges[0], az[0], el[0], h])
point = tr.antenna_to_cartesian_cwr(near, bearing, tilt, height)
back = tr.cartesian_xyz_to_antenna(*point, height)
np.testing.assert_allclose(back, [bearing, near, tilt], atol=1e-4)

# Numerical check only. The surface arc and the chord at altitude h differ.
arc = 0.05
phi = arc / radius
_, slant, tilt = tr.cartesian_xyz_to_antenna(arc, 0., h, h)
np.testing.assert_allclose(slant, 2 * (radius + h) * np.sin(phi / 2), rtol=1e-10)
np.testing.assert_allclose(tilt, -np.rad2deg(phi / 2), rtol=1e-10)

# Directly below, at and above the antenna, azimuth has no physical meaning.
_, slant, tilt = tr.cartesian_xyz_to_antenna(0., 0., h + np.arange(-1, 2), h)
np.testing.assert_equal(slant, [1., 0., 1.])
np.testing.assert_equal(tilt, [-90., np.nan, 90.])

# A range vector crossed with one azimuth and elevation per ray.
xyz = tr.antenna_vectors_to_cartesian_cwr(ranges, az, el, h)
np.testing.assert_allclose(xyz[2], s.z)
edges = tr.antenna_vectors_to_cartesian(ranges, az, el, edges=True)
print(xyz[0].shape, edges[0].shape)
origin = tr.antenna_to_cartesian(r, az[0], el[0])
np.testing.assert_allclose(origin, tr.antenna_to_cartesian_cwr(r, az[0], el[0], 0))
width = radar.scan_info.beam_width[0].item()
beam = tr.antenna_vectors_to_cartesian_rhi(ranges, az[:1], el[:1], h, width)
section = tr.antenna_vectors_to_cartesian_vcs(ranges[:3], az[:3], el[:3], h, width)
print(beam[2].shape, section[2].shape)

# The map projection uses its own radius, independent of the beam model.
lon0 = radar.scan_info.longitude.item()
lat0 = radar.scan_info.latitude.item()
params = dict(proj="pyart_aeqd", lon_0=lon0, lat_0=lat0)
lon, lat = tr.cartesian_to_geographic([x], [y], params)
np.testing.assert_allclose(tr.geographic_to_cartesian(lon, lat, params), [[x], [y]])
east, north = tr.geographic_to_cartesian_aeqd(lon, lat, lon0, lat0)
np.testing.assert_allclose(tr.cartesian_to_geographic_aeqd(east, north, lon0, lat0),
                           [lon, lat])
axis = np.arange(-1000, 1001, 1000)
print(tr.cartesian_vectors_to_geographic(axis, axis, params)[0].shape)
