SAB fixed-length volumes
========================

SA/SB and CB records occupy 2,432 and 4,132 bytes respectively. Some SC files use 3,132-byte SAB records. Others use a separate :doc:`SC/CD header <sc>`. Check the layout with :doc:`radar_format <../io>`. The SAB reader and adapter report unambiguous range in km. Conversion to PRD changes the unit to m.

Check range metadata in a fixed-length SC volume
------------------------------------------------

The :doc:`Z9240 example <../../cases/sc>` uses 3,132-byte records. This check requires the same contributed volume. The original data are not distributed with these pages.

:download:`Download readers_sc.py </examples/api/readers_sc.py>`

.. literalinclude:: /examples/api/readers_sc.py
   :language: python

The first ray reports ``URange=250``. The SAB decoder divides this value by 10, giving an unambiguous range of 25 km, stored as 25,000 m in ``PRD.scan_info``. The 1,000 gate centres start at 250 m and are spaced 250 m apart, placing the last at 250 km. The final gate does not establish the unambiguous range. Check the instrument records and encoding convention before using the reported value.

.. py:currentmodule:: pycwr.io.SABFile

Use the :doc:`radial inspection example <../readers>` to check times, ray counts, ranges and pairing before and after conversion.

:download:`Download readers.py </examples/api/readers.py>`

Decode and convert
------------------

.. py:class:: SABBaseData(filename, station_lon=None, station_lat=None, station_alt=None)
   :no-index:

   Pass a path or seekable binary stream as ``filename``. SAB records contain no site coordinates. The reader looks up the station ID in the filename. Override individual values with floats ``station_lon`` (°E), ``station_lat`` (°N) and ``station_alt`` (m above sea level).

.. py:class:: SAB2NRadar(SAB)
   :no-index:

   Pass a ``SABBaseData`` instance as ``SAB``. The adapter pairs a reflectivity-only sweep with an immediately following Doppler-only sweep when their first-ray elevations differ by less than 0.5°. Pairing uses the nearest azimuth and retains the Doppler rays and times. See the :doc:`Nanjing example <../../cases/volume>`.

.. py:method:: SAB2NRadar.to_prd(effective_earth_radius=None)
               SAB2NRadar.ToPRD(effective_earth_radius=None)
   :no-index:

   Return a :doc:`PRD <../prd>`. ``effective_earth_radius`` is in metres, defaulting to four thirds of the Earth radius.

.. py:method:: SAB2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               SAB2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)
   :no-index:

   Return a Radar using the same effective Earth radius convention. ``**kwargs`` is passed to ``PRD.to_pyart_radar`` as described under :doc:`../exchange`. Capitalized names support existing scripts. Run :download:`readers_legacy.py </examples/api/readers_legacy.py>` on Nanjing and ZG170 to compare ray counts, Nyquist velocities and unambiguous ranges across method names.

Site and scan metadata
----------------------

.. py:method:: SABBaseData.get_latitude_longitude_altitude_frequency()
   :no-index:

   Return a tuple of latitude (°), longitude (°), altitude (m) and frequency (GHz). When lookup fails, frequency and any unspecified site coordinates are NaN. If any of longitude, latitude or altitude is missing in that case, calling this method or constructing the adapter emits a ``UserWarning``.

.. py:method:: SABBaseData.get_scan_type()
               SABBaseData.get_sitename()
   :no-index:

   ``get_scan_type()`` always returns ``"ppi"``. ``get_sitename()`` looks up the station ID in the filename and returns ``"Unknown"`` when no match exists. Setting coordinates does not change the site name.

.. py:method:: SABBaseData.get_sweep_start_ray_index()
               SABBaseData.get_sweep_end_ray_index()
               SAB2NRadar.get_sweep_start_ray_index()
               SAB2NRadar.get_sweep_end_ray_index()
   :no-index:

   Return 1-D integer arrays of the first and last ray indices of each sweep respectively. Indices are zero-based and inclusive.

.. py:method:: SABBaseData.get_rays_per_sweep()
               SAB2NRadar.get_rays_per_sweep()
   :no-index:

   Return ray counts by sweep as a 1-D integer array.

.. py:method:: SABBaseData.get_scan_time()
               SAB2NRadar.get_scan_time()
   :no-index:

   Return a 1-D array of timezone-naive ``datetime.datetime`` values, one per ray. Day 1 in ``JulianDate`` is 1 January 1970. ``mSends`` counts milliseconds since midnight. The adapter returns times for the retained rays.

.. py:method:: SABBaseData.get_azimuth()
               SABBaseData.get_elevation()
               SAB2NRadar.get_azimuth()
               SAB2NRadar.get_elevation()
   :no-index:

   Return 1-D arrays of ray azimuths and elevations (°). The raw reader converts angle codes directly. The adapter subtracts 360° from elevations above 180° to recover negative angles.

.. py:method:: SABBaseData.get_nyquist_velocity()
               SABBaseData.get_unambiguous_range()
               SAB2NRadar.get_nyquist_velocity()
               SAB2NRadar.get_unambiguous_range()
   :no-index:

   Return 1-D arrays of Nyquist velocity (m/s) and unambiguous range (km) for each ray.

.. py:method:: SAB2NRadar.get_fixed_angle()
   :no-index:

   Return a 1-D array of fixed elevations (°) after pairing. Volumes with 4, 6, 9 or 14 sweeps use nominal angles. The seventh sweep of a nine-sweep VCP21 volume uses 9.9°. Other volumes use the first ray of each sweep. A negative first-ray elevation always takes precedence for that sweep.

   The second Z9240 sweep has a nominal elevation of 1.45° and a mean ray elevation of about 1.50°. Use ``get_elevation()`` to locate individual gates.

.. py:method:: SAB2NRadar.get_nradar_nyquist_speed()
               SAB2NRadar.get_NRadar_nyquist_speed()
   :no-index:

   Return Nyquist velocity (m/s) from the first ray of each retained sweep, computed as ``Nyquist`` divided by 100.

.. py:method:: SAB2NRadar.get_nradar_unambiguous_range()
               SAB2NRadar.get_NRadar_unambiguous_range()
   :no-index:

   Return unambiguous range (km) from the first ray of each retained sweep, computed as ``URange`` divided by 10.

Range coordinates
-----------------

.. py:method:: SAB2NRadar.get_nbins_per_sweep()
   :no-index:

   Return a 1-D integer array of aligned gate counts. Each sweep uses the largest ray length in ``dBZ`` for standalone reflectivity sweeps and in ``V`` otherwise.

.. py:method:: SAB2NRadar.get_range_per_radial(length, sweep=0)
   :no-index:

   For a positive integer gate count ``length``, return a 1-D array of aligned gate-centre ranges in metres. ``sweep`` is the zero-based index after conversion.

.. py:method:: SAB2NRadar.get_dbz_range_per_radial(length, sweep=0)
   :no-index:

   Pass a positive integer gate count ``length`` and a zero-based retained sweep index ``sweep``. Return a 1-D array of ranges (m) used to align reflectivity. If the first gate is missing or nonpositive when read as a signed value, the alignment and native origins can differ. The first Nanjing sweep uses 250 m for alignment and 1,000 m for the first native centre in ``PRD.get_native_sweep_field``.

Pair split sweeps
^^^^^^^^^^^^^^^^^

.. py:method:: SAB2NRadar.get_dbz_idx()
               SAB2NRadar.get_v_idx()
   :no-index:

   Return original indices of sweeps with ``dBZ`` but no ``V`` and sweeps with ``V`` but no ``dBZ``, respectively. See ``dBZ_index_alone`` and ``v_index_alone`` for the actual pairs.

.. py:method:: SAB2NRadar.get_remove_radial_indices()
               SAB2NRadar.get_reomve_radial_num()
   :no-index:

   Return a list of raw ray indices removed by pairing. The second spelling is a compatibility alias.

.. py:method:: SAB2NRadar.interp_dBZ(field_with_dBZ_num, field_without_dBZ_num)
   :no-index:

   Compatibility method taking integer source and target sweep indices. Match by azimuth and copy observations from the reflectivity sweep to the target sweep in the raw records. Mutates those records and returns ``None``. Construction pairs sweeps automatically, so do not repeat this step in normal use.

The target must immediately follow the source in SAB. If testing this compatibility method, read a separate copy. Do not combine modified records with arrays computed before pairing.

:download:`Download readers_pair.py </examples/api/readers_pair.py>`

.. literalinclude:: /examples/api/readers_pair.py
   :language: python

Public attributes
-----------------

.. py:attribute:: SABBaseData.filename
                  SABBaseData.fid
   :no-index:

   Original path or input object and binary stream used for decoding. The reader closes files it opens. A caller-supplied seekable stream stays open and returns to its initial position.

.. py:attribute:: SABBaseData.station_lon
                  SABBaseData.station_lat
                  SABBaseData.station_alt
   :no-index:

   Longitude, latitude and altitude overrides or ``None``. Read the adapter attributes for resolved coordinates.

.. py:attribute:: SAB2NRadar.SAB
   :no-index:

   Original reader instance supplied to the constructor.

.. py:attribute:: SABBaseData.radial
                  SAB2NRadar.radial
   :no-index:

   Sequence of ray dictionaries. The ``fields`` mapping holds 1-D arrays for ``dBZ`` (dBZ), ``V`` and ``W`` (m/s). An absent moment has length zero. Codes 0 and 1 decode to NaN, flagged as ``below_threshold`` and ``range_folded`` respectively.

.. py:attribute:: SABBaseData.nsweeps
                  SABBaseData.nrays
                  SAB2NRadar.nsweeps
                  SAB2NRadar.nrays
   :no-index:

   Integer counts of sweeps and rays respectively in this representation.

.. py:attribute:: SABBaseData.sweep_start_ray_index
                  SAB2NRadar.sweep_start_ray_index
   :no-index:

   Integer array of first ray indices by sweep.

.. py:attribute:: SABBaseData.sweep_end_ray_index
                  SAB2NRadar.sweep_end_ray_index
   :no-index:

   Integer array of inclusive last ray indices for each sweep.

.. py:attribute:: SAB2NRadar.azimuth
                  SAB2NRadar.elevation
   :no-index:

   Arrays of ray azimuths and elevations (°).

.. py:attribute:: SAB2NRadar.latitude
                  SAB2NRadar.longitude
                  SAB2NRadar.altitude
                  SAB2NRadar.frequency
   :no-index:

   Resolved numeric latitude (°), longitude (°), altitude (m) and frequency (GHz).

.. py:attribute:: SAB2NRadar.scan_type
                  SAB2NRadar.sitename
   :no-index:

   Scan type and site name strings.

.. py:attribute:: SAB2NRadar.fields
   :no-index:

   Mapping from moment name to a 2-D array of shape ``(nrays, max_bins)``. Shorter rows are padded with NaN.

.. py:attribute:: SAB2NRadar.range
                  SAB2NRadar.bins_per_sweep
   :no-index:

   Aligned ranges (m) of the first retained sweep, extended to ``max_bins`` gates, and the aligned gate counts of individual sweeps. Use ``get_range_per_radial(length, sweep)`` or the corresponding PRD sweep coordinates for positioning.

.. py:attribute:: SAB2NRadar.max_bins
   :no-index:

   Largest aligned gate count across sweeps (integer).

.. py:attribute:: SAB2NRadar.extended_fields
   :no-index:

   Native-range data keyed by moment and sweep.

.. py:attribute:: SAB2NRadar.gate_flags
   :no-index:

   Dictionary of packed gate flags. Use ``PRD.get_gate_mask`` for Boolean arrays.

.. py:attribute:: SAB2NRadar.dBZ_index_alone
                  SAB2NRadar.v_index_alone
   :no-index:

   Paired original reflectivity and Doppler sweep index arrays, in corresponding order.

.. py:attribute:: SABBaseData.RadialNum
                  SABBaseData.Type
   :no-index:

   Record length in bytes (int) and layout family identifier (str).

.. py:attribute:: SAB2NRadar.dBZ_Res
   :no-index:

   Reflectivity gate spacing (m) of the first original sweep.

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
