"""Coordinate convention check, without any measured aircraft attitude."""
import numpy as np
from pycwr.core import transforms as tr

# A 1 km ray at zero rotation and tilt points up in this convention.
r = np.array([1.0])
xyz = tr.antenna_to_cartesian_aircraft_relative(r, 0, 0)
track = tr.antenna_to_cartesian_track_relative(r, 0, 0, 0, 0, 0)
earth = tr.antenna_to_cartesian_earth_relative(r, 0, 0, 0, 0, 0)
for coords in (xyz, track, earth):
    np.testing.assert_allclose(coords, [[0.0], [0.0], [1000.0]])
