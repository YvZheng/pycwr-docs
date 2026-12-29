Polar interpolation and radar products
============================================================================

.. py:currentmodule:: pycwr.core.RadarGrid

For a radar-centred grid, call ``radar.get_vol_data("dBZ")`` and use the elevation-ordered data in ``radar.vol``. See :doc:`network` for geographic grids and quality-weighted mosaics.

Input conventions
----------------------------------

``vol_azimuth``, ``vol_range``, ``vol_value``
   Sequences of sweep arrays. Within each sweep, azimuths (degrees) and slant ranges (m) increase. Values have shape (rays, gates). Circular interpolation can bridge gaps in a sector scan.

``fix_elevation``, ``radar_height``, ``effective_earth_radius``
   Increasing fixed angles (1D, degrees), antenna altitude (float, m) and optional effective Earth radius (m). See :doc:`coordinates`.

``GridX``, ``GridY``, ``fillvalue``
   Matching 2D east and north coordinates in metres. The example uses ``indexing="ij"``. Encode missing data with one finite sentinel. For the compiled extension, supply ``float64`` arrays and pass the sentinel explicitly.

Sampling a sweep
--------------------------------

.. py:function:: antenna_to_cartesian(ranges, azimuths, elevations, h, effective_earth_radius=None)
                 xy_to_azimuth(x, y)
   :no-index:

   The first returns (x, y, z) in metres using the ground-based model in :doc:`coordinates`. The second returns bearing in degrees from east and north offsets. Bearing is undefined directly overhead. The inverse aliases ``xye_to_antenna`` and ``cartesian_to_antenna`` use known elevation and known altitude respectively.

.. py:function:: interp_azimuth(az, az_0, az_1, dat_0, dat_1, fillvalue=-999.0)
   :no-index:

   Linearly interpolate scalar ``dat_0`` and ``dat_1`` between angle bounds at ``az`` (degrees). One valid endpoint suffices. Two missing endpoints or a zero span return the sentinel.

.. py:function:: interp_ppi(az, r, az_0, az_1, r_0, r_1, mat_00, mat_01, mat_10, mat_11, fillvalue=-999.0)
   :no-index:

   Interpolate within bounds in azimuth (degrees) and range (m). Each scalar ``mat_ij`` belongs to azimuth i and range j. Use bilinear interpolation with four valid corners or fall back to an intact edge. Output units match the input.

For the :doc:`../quickstart` sample, both implementations give 31.75 and 32.875 dBZ at the edge midpoint and cell centre. These are interpolations in dBZ. Averaging linear reflectivity would give a different result.

:download:`Download interpolation.py </examples/api/interpolation.py>`

.. literalinclude:: /examples/api/interpolation.py
   :language: python

Planes and constant-altitude grids
--------------------------------------------------------------------

.. py:function:: ppi_to_grid(azimuth, ranges, elevation, mat_ppi, radar_height, GridX, GridY, fillvalue=-999.0, effective_earth_radius=None, blind_method='mask')
   :no-index:

   Project a sweep given 1D azimuths and slant ranges, a scalar elevation and a 2D field in the units above. Return an array shaped like ``GridX``.

   Interpolation proceeds first in azimuth, then in slant range. At an interior node the interval starts at that node and extends towards increasing coordinates. Azimuth wraps through north. A valid endpoint can supply a value when the other endpoint is missing. Use the original polar arrays to count missing observations.

   To account for coordinate round-off, distances within 10⁻⁹ m and angles within 10⁻¹⁰° of a node are treated as coincident. The same angular tolerance applies to elevation when interpolating a CAPPI.

.. py:function:: get_CR_xy(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, fillvalue=-999.0, effective_earth_radius=None)
   :no-index:

   Grid each elevation and retain the largest valid value per cell. The 2D composite preserves the input units, normally dBZ.

.. py:function:: get_CAPPI_xy(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, level_height, fillvalue=-999.0, effective_earth_radius=None, blind_method='mask', beam_width_deg=1.0)
                 get_CAPPI_3d(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, level_heights, fillvalue=-999.0, effective_earth_radius=None, blind_method='mask')
   :no-index:

   Interpolate at one altitude ``level_height`` or a 1D sequence ``level_heights`` (m). Return a plane or an array of shape (levels, nx, ny). With one sweep the 2D routine accepts angles within half ``beam_width_deg``, with a minimum tolerance of 0.1°.

   For a single sweep, a non-positive or non-finite beamwidth causes a ``RuntimeWarning`` and the routine uses a full width of 1°. With multiple sweeps it interpolates between fixed angles and ignores this width.

``blind_method`` defaults to ``"mask"``. ``"nearest_gate"`` extends the first gate towards the radar. For constant-altitude grids, ``"lowest_sweep"`` permits extrapolation below the lowest sweep. ``"hybrid"`` combines both policies. ``"nearest_valid"`` also allows extrapolation above the highest sweep. Such cells are estimates outside sampled elevations.

.. py:function:: get_mosaic_CAPPI_3d(vol_azimuth, vol_range, fix_elevation, vol_value, radar_x, radar_y, radar_height, GridX, GridY, level_heights, fillvalue=-999.0, effective_earth_radius=None)
   :no-index:

   Group the four observation arguments by site. Provide 1D station offsets and altitudes ``radar_x``, ``radar_y`` and ``radar_height`` in metres, sharing one projection and height datum. Return cell maxima with shape (levels, nx, ny).

Vertical integration and echo tops
--------------------------------------------------------------------

.. py:currentmodule:: pycwr.core.RadarProduct

Pass ``volume`` in dBZ with altitude on the first axis. ``level_heights`` is the corresponding vector of distinct finite altitudes in metres. Reductions remove this axis and return NaN for columns with no contributing samples.

.. py:function:: dBZ_to_linear(dbz)
   :no-index:

   Convert numerical input D in dBZ to linear reflectivity (mm⁶ m⁻³) as 10 raised to D/10. Mask finite sentinel values first.

.. py:function:: derive_cr(volume, fillvalue=-999.0)
   :no-index:

   Take the maximum valid dBZ over the supplied levels. Sampling selected altitudes can give a different maximum from all observed sweeps.

.. py:function:: derive_vil(volume, level_heights, fillvalue=-999.0, min_dbz=18.0, max_dbz_cap=56.0)
   :no-index:

   Apply the lower threshold ``min_dbz`` and upper cap ``max_dbz_cap`` in dBZ. Estimate liquid water content from linear Z and integrate with the trapezoidal rule to obtain vertically integrated liquid (kg m⁻²). Missing and subthreshold samples contribute zero. Fewer than two levels give NaN.

.. math::

   \mathrm{VIL} = 3.44 \times 10^{-6} \int Z^{4/7}\, dz

.. py:function:: derive_et(volume, level_heights, fillvalue=-999.0, threshold_dbz=18.0, return_topped=False)
   :no-index:

   Find the highest level reaching ``threshold_dbz`` in dBZ. Interpolate in dBZ if the next level is valid and below threshold. With ``return_topped=True`` return height (m) and a matching ``uint8`` flag. A flag of 1 indicates echo at the highest supplied level, yielding only a lower bound.

Check both implementations
----------------------------------------------------

The ZG170 example has seven levels between 1 and 4 km altitude. There are 493 valid composite cells and 18 columns still reach 18 dBZ at 4 km. This truncated integral does not cover the full atmospheric column. The one-site mosaic checks offsets and dimensions. See the :doc:`two-site example <../cases/network>`.

:download:`Download grid.py </examples/api/grid.py>`

.. literalinclude:: /examples/api/grid.py
   :language: python

Compiled interface
------------------------------------

.. py:currentmodule:: pycwr.core.RadarGridC

The ``RadarGridC`` functions implement the operations above. Geometry functions take scalars and return floats or tuples of floats. Supply ``fillvalue`` explicitly to interpolation and gridding functions. Without the extension PyCWR falls back to the Python implementation.

.. py:function:: antenna_to_cartesian(ranges, azimuth, elevation, h, effective_earth_radius=None)
                 xye_to_antenna(x, y, elevation, h, effective_earth_radius=None)
                 cartesian_to_antenna(x, y, z, h, effective_earth_radius=None)
                 xy_to_azimuth(x, y)
   :no-index:

   Return Cartesian coordinates, then (bearing, range, height), (bearing, range, elevation) and bearing respectively. Angles use degrees and distances metres.

.. py:function:: interp_ppi(az, r, az_0, az_1, r_0, r_1, mat_00, mat_01, mat_10, mat_11, fillvalue)
                 interp_azimuth(az, az_0, az_1, dat_0, dat_1, fillvalue)
   :no-index:

   Four-point and two-point scalar interpolation as demonstrated in ``interpolation.py``.

.. py:function:: ppi_to_grid(azimuth, ranges, elevation, mat_ppi, radar_height, GridX, GridY, fillvalue, effective_earth_radius=None, blind_method='mask')
                 get_CR_xy(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, fillvalue, effective_earth_radius=None)
                 get_CAPPI_xy(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, level_height, fillvalue, effective_earth_radius=None, blind_method='mask', beam_width_deg=1.0)
   :no-index:

   Produce a 2D grid for one sweep, a composite maximum or one altitude respectively.

.. py:function:: get_CAPPI_3d(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, level_heights, fillvalue, effective_earth_radius=None, blind_method='mask')
                 get_mosaic_CAPPI_3d(vol_azimuth, vol_range, fix_elevation, vol_value, radar_x, radar_y, radar_height, GridX, GridY, level_heights, fillvalue, effective_earth_radius=None)
   :no-index:

   Return single-site or multisite 3D grids using the array conventions in ``grid.py``.

References
------------------------

Greene & Clark (1972), *Monthly Weather Review* **100**, 548–552 (VIL). Lakshmanan et al. (2013), *Weather and Forecasting*, DOI 10.1175/WAF-D-12-00084.1 (echo tops). Implementation thresholds and limits are given above.
