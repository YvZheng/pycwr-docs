Bundled Radar class
===================

.. py:currentmodule:: pycwr.core.PyartRadar

Call ``PRD.to_pyart_radar(use_external=False)`` to obtain a ``pycwr.core.PyartRadar.Radar``. This class follows the CF/Radial variable structure for antenna coordinates and moments. It supports sweep-by-sweep access to arrays. For code requiring the ``Radar`` class from an installed Py-ART package, see :doc:`exchange`.

Each example uses the ZG170 file from the :doc:`quickstart <../quickstart>`. All sweeps share a single range axis. Use the :doc:`PRD <prd>` for fields on their native range grids.

Read sweeps
---------------

Use a zero-based integer ``sweep``. Out-of-range indices raise ``IndexError``. The string ``field_name`` is a key in ``fields``. For example, ``dBZ`` becomes ``reflectivity`` in dBZ. Here ``n`` denotes the number of rays in the selected sweep and ``m`` the number of gates per ray.

.. py:method:: Radar.check_field_exists(field_name)
   :no-index:

   Check ``field_name``. Return ``None`` if present, otherwise raise ``KeyError``.

.. py:method:: Radar.get_start(sweep)
               Radar.get_end(sweep)
               Radar.get_start_end(sweep)
   :no-index:

   Return the first ray index, the last ray index or a pair of both. Both endpoints are inclusive and zero-based in the full volume.

.. py:method:: Radar.get_slice(sweep)
   :no-index:

   Return ``slice(first, last + 1)`` for indexing arrays along the ray dimension.

.. py:method:: Radar.get_field(sweep, field_name, copy=False)
   :no-index:

   Return a measurement array of shape ``(n, m)``. Missing gates are masked when exporting a PRD. The default ``copy=False`` returns a view when possible. Request ``copy=True`` before editing the result.

.. py:method:: Radar.get_azimuth(sweep, copy=False)
               Radar.get_elevation(sweep, copy=False)
   :no-index:

   Return azimuths or elevations in degrees as a vector of length ``n``. The ``copy`` argument behaves as in ``get_field``.

.. py:method:: Radar.get_nyquist_vel(sweep, check_uniform=True)
   :no-index:

   Return the Nyquist velocity of the first ray in m/s as a float. By default the method raises an exception for nonuniform values in a sweep. Set ``check_uniform=False`` to skip this check. Missing instrument parameters raise ``LookupError``.

.. py:method:: Radar.iter_start()
               Radar.iter_end()
               Radar.iter_start_end()
               Radar.iter_slice()
   :no-index:

   Return iterators yielding the first index, last index, index pair or slice for each sweep. The endpoint rules are the same as above.

.. py:method:: Radar.iter_field(field_name)
               Radar.iter_azimuth()
               Radar.iter_elevation()
   :no-index:

   Return iterators over two-dimensional field arrays or one-dimensional angle arrays, one per sweep. The slices share storage with the volume.

.. py:method:: Radar.info(level='standard', out=sys.stdout)
   :no-index:

   Write a text summary to ``out``, defaulting to standard output. Accepts a writable text stream and returns ``None``. The ``level`` can be ``"compact"``, ``"standard"``, ``"full"`` or its first letter.

:download:`Download compat.py </examples/api/compat.py>`

.. literalinclude:: /examples/api/compat.py
   :language: python

ZG170 has five sweeps, 1,815 rays and 973 gates per ray. The first sweep spans rays 0–362 with a Nyquist velocity of about 31.59 m/s. The script checks missing positions and all valid reflectivity values.

Gate coordinates
----------------

The default propagation model uses an effective Earth radius of 4/3 of the physical radius. With ``filter_transitions=True``, only rays with ``antenna_transition`` equal to zero are retained. If that flag is unavailable all rays are kept. Apply the same filter to the measurements.

.. py:method:: Radar.get_gate_x_y_z(sweep, edges=False, filter_transitions=False)
   :no-index:

   Compute only the requested sweep. Return three 2-D arrays in metres, ordered east, north and height relative to the radar. Gate centres are the default. With ``edges=True``, edges are interpolated and extrapolated, adding one element to each dimension longer than one.

.. py:method:: Radar.get_gate_lat_lon_alt(sweep, reset_gate_coords=False, filter_transitions=False)
   :no-index:

   Return 2-D gate-centre arrays of latitude (degrees), longitude (degrees) and altitude above sea level (m), in that order. The first access can compute the full volume. Setting ``reset_gate_coords=True`` resets geographic coordinates and altitude while retaining Cartesian coordinates.

.. py:attribute:: Radar.gate_x
                  Radar.gate_y
                  Radar.gate_z
   :no-index:

   Lazily computed variable mappings. Their ``data`` arrays give eastward distance, northward distance and height relative to the radar in metres for the full volume.

.. py:attribute:: Radar.projection
   :no-index:

   Projection dictionary defaulting to ``"pyart_aeqd"``, an azimuthal equidistant projection. With ``_include_lon_0_lat_0=True`` the first radar location sets the projection centre.

.. py:attribute:: Radar.gate_latitude
                  Radar.gate_longitude
                  Radar.gate_altitude
   :no-index:

   Gate latitude and longitude in degrees and altitude in metres, as variable mappings. At a fixed site, gate altitude is the radar altitude plus ``gate_z``. If the instrument altitude cannot broadcast to the gate array, the implementation uses its mean. Check mobile-platform heights independently.

.. py:method:: Radar.init_gate_x_y_z()
               Radar.init_gate_longitude_latitude()
               Radar.init_gate_altitude()
   :no-index:

   Reset lazy mappings for Cartesian positions, geographic coordinates and altitude respectively, returning ``None``. After changing ranges or angles call all three in this order to avoid stale coordinates.

.. py:method:: Radar.init_rays_per_sweep()
   :no-index:

   Reset the lazy ray counts after changing sweep endpoints. Return ``None``.

:download:`Download compat_coords.py </examples/api/compat_coords.py>`

.. literalinclude:: /examples/api/compat_coords.py
   :language: python

The first sweep has centre coordinates of shape ``(363, 973)`` and edge coordinates of shape ``(364, 974)``. See :doc:`coordinates` for assumptions and conventions.

Select sweeps and add fields
----------------------------

.. py:method:: Radar.extract_sweeps(sweeps)
   :no-index:

   Pass a nonempty one-dimensional sequence of integer indices as ``sweeps``. Return a new Radar with copied measurements in that order. Original ``sweep_number`` values are retained, ray indices are rebuilt and the projection returns to its default. Invalid indices raise ``ValueError``.

.. py:method:: Radar.add_field(field_name, dic, replace_existing=False)
   :no-index:

   Add the field dictionary ``dic`` under ``field_name``. A missing ``data`` key raises ``KeyError``. An array shape other than ``(nrays, ngates)`` or an existing name raises ``ValueError``. Set ``replace_existing=True`` to allow replacement. Updates in place and returns ``None``.

.. py:method:: Radar.add_field_like(existing_field_name, field_name, data, replace_existing=False)
   :no-index:

   Use metadata from ``existing_field_name`` and add ``data`` as the new field. An unknown source raises ``ValueError``. The same shape, replacement and return rules apply. Neither method copies the supplied data array.

:download:`Download compat_construct.py </examples/api/compat_construct.py>`

.. literalinclude:: /examples/api/compat_construct.py
   :language: python

After selecting sweeps 1 and 3, ``sweep_number`` remains ``[1, 3]``. Address them as ``0`` and ``1`` in the new object.

Constructor and attributes
--------------------------

.. py:class:: Radar(time, _range, fields, metadata, scan_type, latitude, longitude, altitude, sweep_number, sweep_mode, fixed_angle, sweep_start_ray_index, sweep_end_ray_index, azimuth, elevation, altitude_agl=None, target_scan_rate=None, rays_are_indexed=None, ray_angle_res=None, scan_rate=None, antenna_transition=None, instrument_parameters=None, radar_calibration=None, rotation=None, tilt=None, roll=None, drift=None, heading=None, pitch=None, georefs_applied=None)
   :no-index:

   The constructor stores its inputs by reference under the names below, with ``_range`` stored as ``range``. Variable dictionaries hold arrays under ``data`` and metadata under keys such as ``units``. Optional parameters default to ``None``.

.. py:attribute:: Radar.nrays
                  Radar.ngates
                  Radar.nsweeps
   :no-index:

   Integer ray count, gate count per ray and sweep count, derived from the lengths of the time, range and sweep-number arrays.

.. py:attribute:: Radar.time
                  Radar.range
   :no-index:

   Ray times and slant ranges to gate centres (m) as dictionaries. Time units include the reference instant. A missing ``calendar`` is set to ``"gregorian"``.

.. py:attribute:: Radar.fields
                  Radar.metadata
                  Radar.scan_type
   :no-index:

   A map from field names to variable dictionaries, a volume metadata dictionary and a scan-type string. Each field has shape ``(nrays, ngates)``. Scan types include ``"ppi"``, ``"rhi"``, ``"sector"`` and ``"other"``.

.. py:attribute:: Radar.latitude
                  Radar.longitude
                  Radar.altitude
                  Radar.altitude_agl
   :no-index:

   Radar latitude and longitude in degrees, altitude above sea level and optional height above ground in metres. Each uses a one-element array for a fixed site.

.. py:attribute:: Radar.sweep_number
                  Radar.sweep_mode
                  Radar.fixed_angle
   :no-index:

   Variable dictionaries with sweep numbers, modes and fixed angles, each of length ``nsweeps``. Fixed angles are elevation for PPI and azimuth for RHI, in degrees.

.. py:attribute:: Radar.sweep_start_ray_index
                  Radar.sweep_end_ray_index
                  Radar.rays_per_sweep
   :no-index:

   First and last ray indices for each sweep and the lazy ray counts. The count is the last index minus the first plus one.

.. py:attribute:: Radar.azimuth
                  Radar.elevation
   :no-index:

   Ray azimuth clockwise from true north and elevation relative to the horizontal, in degrees.

.. py:attribute:: Radar.rays_are_indexed
                  Radar.ray_angle_res
   :no-index:

   Optional per-sweep indicator of angular indexing and the angular resolution in degrees.

.. py:attribute:: Radar.target_scan_rate
                  Radar.scan_rate
                  Radar.antenna_transition
   :no-index:

   Optional target scan rate per sweep and actual scan rate per ray (degrees per second), plus the per-ray antenna transition flag (1 in transition, 0 otherwise).

.. py:attribute:: Radar.instrument_parameters
                  Radar.radar_calibration
   :no-index:

   Optional dictionaries of instrument parameters and calibration variables. A PRD export expresses frequency in Hz, ray Nyquist velocity in m/s and unambiguous range in metres.

.. py:attribute:: Radar.rotation
                  Radar.tilt
                  Radar.roll
                  Radar.drift
                  Radar.heading
                  Radar.pitch
                  Radar.georefs_applied
   :no-index:

   Optional per-ray platform variables. These are antenna rotation and tilt, platform roll, drift, heading and pitch in degrees, followed by the flag indicating whether georeferencing was applied. Supplying them does not correct antenna angles automatically.

:doc:`exchange` · :doc:`config` · :doc:`prd`
