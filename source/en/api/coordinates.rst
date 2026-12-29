Beam geometry and projections
==========================================================

.. py:currentmodule:: pycwr.core.transforms

Choose the height datum first. Ground-based functions use slant range ``ranges`` in metres, ``azimuths`` clockwise from north in degrees, ``elevations`` in degrees and antenna altitude ``h`` in metres. The output coordinates are east *x*, north *y* and height *z* in metres, with the same vertical datum as *h*.

From slant range to altitude
--------------------------------------------------------

The effective Earth radius model approximates refraction with a constant *R*. For slant range *r* and elevation θ the gate altitude is

.. math::

   z = \sqrt{(R+h+r\sin\theta)^2 + (r\cos\theta)^2} - R

The calculation promotes single-precision distances and heights to double precision before combining them with the Earth radius. Returned arrays may still have dtype ``float32``. The inverse transform uses the half-angle identity :math:`1-\cos\phi=2\sin^2(\phi/2)`, where φ is the angle subtended at the Earth’s centre. This reduces cancellation at short ranges. Pulse length, gate spacing and antenna beamwidth still limit the spatial resolution of the observations.

Anomalous refractivity gradients can bias these heights. See Doviak & Zrnić (1993), *Doppler Radar and Weather Observations*, 2nd ed., p. 21.

The example checks the inverse transform with a 5 cm surface arc. For an arc of length *s*, :math:`\phi=s/R`. When both endpoints are at altitude *h*, the slant range is the chord :math:`2(R+h)\sin(\phi/2)`. This numerical test is independent of the first observed gate.

.. py:data:: DEFAULT_EFFECTIVE_EARTH_RADIUS
   :no-index:

   Default radius, 4/3 × 6 371 000 m (float).

.. py:function:: resolve_effective_earth_radius(effective_earth_radius=None)
   :no-index:

   Return a finite positive radius in metres as a float. Omit the argument for the default. A non-positive or non-finite value raises ``ValueError``.

.. py:function:: antenna_to_cartesian_cwr(ranges, azimuths, elevations, h, effective_earth_radius=None)
                 antenna_to_cartesian(ranges, azimuths, elevations, effective_earth_radius=None)
   :no-index:

   Pass scalars or broadcastable NumPy arrays. Return ``(x, y, z)`` element by element. The form without ``h`` sets antenna height to zero.

.. py:function:: cartesian_xyz_to_antenna(x, y, z, h, effective_earth_radius=None)
   :no-index:

   Invert position in metres to ``(azimuth, slant range, elevation)`` in degrees, metres and degrees. When ``x = y = 0``, azimuth has no physical meaning and slant range is ``abs(z - h)``. Elevation is +90° directly above the antenna and −90° directly below. At the antenna itself (``z = h``), slant range is zero and elevation is NaN.

.. py:function:: cartesian_xy_elevation_to_range_z(x, y, elevation, h, effective_earth_radius=None)
   :no-index:

   From horizontal offsets in metres and elevation in degrees, return ``(azimuth, slant range, altitude)`` in degrees, metres and metres. For a vertical beam at ``x = y = 0``, elevation alone cannot determine slant range. Use ``cartesian_xyz_to_antenna`` when altitude is known. The alias ``cartesian_to_antenna_cwr`` is retained.

Sweep and beam boundaries
--------------------------------------------------

.. py:function:: antenna_vectors_to_cartesian_cwr(ranges, azimuths, elevations, h=0, edges=False, effective_earth_radius=None)
                 antenna_vectors_to_cartesian(ranges, azimuths, elevations, edges=False, effective_earth_radius=None)
   :no-index:

   Cross a 1D range axis with one azimuth and elevation per ray. Return three arrays of shape (rays, gates). With ``edges=True`` each non-singleton axis gains one sample by interpolation and endpoint extrapolation.

.. py:function:: antenna_vectors_to_cartesian_rhi(ranges, azimuths, elevations, h, BeamWidth=1, effective_earth_radius=None)
   :no-index:

   Provide a range vector and two one-element angle arrays for one ray. Compute lower and upper beam edges at half ``BeamWidth`` (float, degrees) from the centre. Return three (2, gates) arrays.

.. py:function:: antenna_vectors_to_cartesian_vcs(ranges, azimuths, elevations, h, BeamWidth=1, effective_earth_radius=None)
   :no-index:

   Provide equal-length 1D arrays of ranges and angles at N section points. Return three (2, N) arrays at lower and upper beam edges. Beam width is in degrees.

Geographic and projected coordinates
------------------------------------------------------------------------

``lon`` and ``lat`` are longitude and latitude in degrees. Use scalars or compatible arrays. ``projparams`` accepts a dictionary or a pyproj projection definition. Set ``proj="pyart_aeqd"`` for a spherical azimuthal equidistant projection centred at ``lon_0`` and ``lat_0`` in degrees. Its sphere radius ``R`` in metres is independent of the effective beam radius.

.. py:function:: geographic_to_cartesian(lon, lat, projparams)
                 geographic_to_cartesian_aeqd(lon, lat, lon_0, lat_0, R=6370997.0)
   :no-index:

   Return ``(x, y)`` in metres for the built-in AEQD projection or in the specified projection units.

.. py:function:: cartesian_to_geographic(x, y, projparams)
                 cartesian_to_geographic_aeqd(x, y, lon_0, lat_0, R=6370997.0)
   :no-index:

   Return ``(longitude, latitude)`` in degrees. Use the same projection for both directions.

.. py:function:: cartesian_vectors_to_geographic(x, y, projparams, edges=False)
   :no-index:

   Generate longitude and latitude grids of shape (ny, nx) from two 1D axes. Set ``edges=True`` for edges on non-singleton axes.

Check a ZG170 gate
------------------------------------

Run in the :doc:`../quickstart` sample directory. At 30 km along the first ray the offsets are 29,192.9 m east and 6,836.4 m north. The altitude is 1,058.6 m. The script also checks single-precision inputs at the first gate (75 m), inverse transforms along the vertical through the antenna and gate edges. It uses the nominal angular spacing in ``scan_info.beam_width`` to illustrate beam edges. Use the measured antenna beamwidth for quantitative work.

:download:`Download coordinates.py </examples/api/coordinates.py>`

.. literalinclude:: /examples/api/coordinates.py
   :language: python

Airborne conventions
----------------------------------------

These functions take range in **kilometres**. Angles are rotation (``rot``), tilt, roll, pitch, drift and heading clockwise from north, all in degrees. Supply broadcastable numerical arrays. Outputs are three relative displacement components in metres. See Lee et al. (1994), *Journal of Atmospheric and Oceanic Technology*, 11, 572–596.

.. py:function:: antenna_to_cartesian_aircraft_relative(ranges, rot, tilt)
   :no-index:

   Use rotation and tilt to obtain offsets relative to the aircraft.

.. py:function:: antenna_to_cartesian_track_relative(ranges, rot, roll, drift, tilt, pitch)
   :no-index:

   Use attitude and drift for offsets relative to the flight track.

.. py:function:: antenna_to_cartesian_earth_relative(ranges, rot, roll, heading, tilt, pitch)
   :no-index:

   Use heading for Earth-relative offsets. Aircraft position and altitude have not been added.

This is a zero-attitude unit check. No measured airborne attitude data were available.

:download:`Download airborne.py </examples/api/airborne.py>`

.. literalinclude:: /examples/api/airborne.py
   :language: python

:doc:`grid` · :doc:`../cases/geometry` · :doc:`../glossary`
