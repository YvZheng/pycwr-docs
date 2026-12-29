CC volumes
===============

The CC reader requires ``ucScanMode`` above 100. Subtract 100 to obtain the sweep count. Each ray stores separate blocks for ``dBZ`` (dBZ), ``V`` and ``W`` (m/s). Code −32768 becomes NaN and other values are divided by 10.

.. py:currentmodule:: pycwr.io.CCFile

Aksu observations
------------------

Download the `Aksu Z9997 volume <https://raw.githubusercontent.com/Mly66/Mly66/ad6bf4d40b3ed1e5840ba41dac253789fa5c778b/2023072515C.06V>`_ and :download:`readers_cc.py </examples/api/readers_cc.py>`. Run ``python readers_cc.py`` in their directory. The source repository, Mly66/Mly66, gives no explicit redistribution permission for this observation. The link points to the original file.

.. literalinclude:: /examples/api/readers_cc.py
   :language: python
   :lines: 1-11

The header identifies the model as ``CINRAD-CC-D``. The format detector returns ``"CC"`` and ``read_auto`` reads the file directly. The filename lacks a station identifier, so the name lookup returns ``"Unknown"``. The station identifier and coordinates below come from the file header.

.. list-table::
   :header-rows: 1

   * - Station
     - Longitude
     - Latitude
     - Altitude
   * - Z9997
     - 80.37556° E
     - 41.13583° N
     - 1,178.317 m

The volume contains 4,608 rays in nine sweeps. At 0.5° elevation, the first sweep has 512 rays and 500 gates per ray at 300 m spacing. Its 19,276 non-missing reflectivity values reach 51.2 dBZ. The full script checks observed values and missing positions for ``dBZ``, ``V`` and ``W`` in all sweeps.

The header records 15:06:32 to 15:11:50 on 25 July 2023. The time zone is unconfirmed. The reader estimates ray times at equal intervals and distributes azimuths evenly over 360° within each sweep. Check the time reference and scan strategy before tracking echoes or matching observations across sites.

A file from Keping station ZY997 in the same repository identifies the model as ``YLD3-D``. Its ray records have the same length, but ``radar_format`` returns ``None`` for that sample. File size alone cannot identify the correct reader.

Decode and convert
------------------

.. py:class:: CCBaseData(filename, station_lon=None, station_lat=None, station_alt=None)
   :no-index:

   Pass a path or seekable binary stream as ``filename``. Site coordinates come from the ``ObsParam1`` header block. Override individual values with floats ``station_lon`` (°E), ``station_lat`` (°N) and ``station_alt`` (antenna altitude in m above sea level).

.. py:class:: CC2NRadar(CC)
   :no-index:

   Pass the ``CCBaseData`` instance as ``CC``. The adapter organizes the decoded observations into sweeps for export as a PRD or Radar.

.. py:method:: CC2NRadar.to_prd(effective_earth_radius=None)
               CC2NRadar.ToPRD(effective_earth_radius=None)
   :no-index:

   Return a :doc:`PRD <../prd>`. ``effective_earth_radius`` is in metres, defaulting to four thirds of the Earth radius.

.. py:method:: CC2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               CC2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)
   :no-index:

   Return a Radar using the same effective Earth radius convention. ``**kwargs`` is passed to ``PRD.to_pyart_radar`` as described under :doc:`../exchange`. Capitalized names support existing scripts.

Site and scan metadata
----------------------

.. py:method:: CCBaseData.get_latitude_longitude_altitude_frequency()
   :no-index:

   Return a tuple of latitude (°), longitude (°), antenna altitude (m) and frequency (GHz). The reader computes frequency as ``300000 / lWavelength``, about 5.43 GHz for the Aksu volume.

.. py:method:: CCBaseData.get_scan_type()
               CCBaseData.get_sitename()
   :no-index:

   ``get_scan_type()`` always returns ``"ppi"``. ``get_sitename()`` uses only the station ID in the filename to look up the site name. The Aksu file lists Z9997 in ``ObsParam1`` but has no ID in its filename. Both this method and ``PRD.sitename`` give ``"Unknown"``. The reader still uses the coordinates in the header.

.. py:method:: CCBaseData.get_sweep_start_ray_index()
               CCBaseData.get_sweep_end_ray_index()
               CC2NRadar.get_sweep_start_ray_index()
               CC2NRadar.get_sweep_end_ray_index()
   :no-index:

   Return 1-D integer arrays of the first and last ray indices of each sweep respectively. Indices are zero-based and inclusive.

.. py:method:: CCBaseData.get_rays_per_sweep()
               CC2NRadar.get_rays_per_sweep()
   :no-index:

   Return ray counts by sweep as a 1-D integer array.

.. py:method:: CCBaseData.get_scan_time()
               CC2NRadar.get_scan_time()
   :no-index:

   Return a 1-D array of timezone-naive ``datetime.datetime`` values. Ray times are estimated at equal intervals between the volume start and end times in the header, including both endpoints.

.. py:method:: CCBaseData.get_azimuth()
               CCBaseData.get_elevation()
               CC2NRadar.get_azimuth()
               CC2NRadar.get_elevation()
   :no-index:

   Return 1-D arrays of ray azimuths and elevations (°). Each sweep uses evenly spaced azimuths from 0° up to but excluding 360°. Elevation is ``usAngle`` divided by 100 for the entire sweep. Neither array can diagnose ray pointing errors.

.. py:method:: CCBaseData.get_nyquist_velocity()
               CCBaseData.get_unambiguous_range()
               CC2NRadar.get_nyquist_velocity()
               CC2NRadar.get_unambiguous_range()
   :no-index:

   Return 1-D arrays of the velocity limit (m/s) and maximum measurable range (m). Each sweep supplies ``usMaxV / 100`` and ``usMaxL * 10`` for all its rays. The name ``get_unambiguous_range`` refers to that recorded range. The reader does not calculate theoretical unambiguous range from pulse repetition frequency.

.. py:method:: CC2NRadar.get_fixed_angle()
   :no-index:

   Return the fixed elevation angle of each sweep in degrees. The CC reader supports PPI volumes only.

.. py:method:: CC2NRadar.get_nradar_nyquist_speed()
               CC2NRadar.get_NRadar_nyquist_speed()
   :no-index:

   Return the velocity limit (m/s) for each sweep, computed as ``usMaxV / 100``.

.. py:method:: CC2NRadar.get_nradar_unambiguous_range()
               CC2NRadar.get_NRadar_unambiguous_range()
   :no-index:

   Return the maximum measurable range (m) for each sweep from the header, computed as ``usMaxL * 10``.

Range coordinates
-----------------

.. py:method:: CC2NRadar.get_nbins_per_sweep()
   :no-index:

   Return aligned gate counts by sweep as a 1-D integer array.

.. py:method:: CC2NRadar.get_range_per_radial(length)
   :no-index:

   Pass a positive integer gate count ``length`` to obtain a 1-D array of gate-centre ranges (m). All sweeps use the first sweep’s spacing of ``2 * usBindWidth``. The first gate centre is one spacing from the radar.

Public attributes
-----------------

.. py:attribute:: CCBaseData.filename
                  CCBaseData.fid
   :no-index:

   Original path or input object and binary stream used for decoding. The reader closes files it opens. A caller-supplied seekable stream stays open and returns to its initial position.

.. py:attribute:: CCBaseData.station_lon
                  CCBaseData.station_lat
                  CCBaseData.station_alt
   :no-index:

   Longitude, latitude and altitude overrides or ``None``. Read the adapter attributes for resolved coordinates.

.. py:attribute:: CC2NRadar.CC
   :no-index:

   Original reader instance supplied to the constructor.

.. py:attribute:: CCBaseData.header
   :no-index:

   Header dictionary. ``ObsParam1`` contains site coordinates and volume start and end times. ``CutConfig`` holds per-sweep parameters. ``ObsParam2`` contains ``lWavelength`` for the frequency calculation.

.. py:attribute:: CCBaseData.radial
                  CC2NRadar.radial
   :no-index:

   Sequence of ray dictionaries. Each entry in the ray’s ``fields`` mapping is a ``float32`` array of shape ``(1, n)`` where ``n`` is the gate count for that sweep.

.. py:attribute:: CCBaseData.nsweeps
                  CCBaseData.nrays
                  CC2NRadar.nsweeps
                  CC2NRadar.nrays
   :no-index:

   Integer counts of sweeps and rays respectively in this representation.

.. py:attribute:: CCBaseData.sweep_start_ray_index
                  CC2NRadar.sweep_start_ray_index
   :no-index:

   Integer array of first ray indices by sweep.

.. py:attribute:: CCBaseData.sweep_end_ray_index_add1
   :no-index:

   Last ray index plus one per sweep, suitable as an exclusive slice endpoint.

.. py:attribute:: CC2NRadar.sweep_end_ray_index
   :no-index:

   Integer array of inclusive last ray indices for each sweep.

.. py:attribute:: CC2NRadar.azimuth
                  CC2NRadar.elevation
   :no-index:

   Arrays of ray azimuths and elevations (°).

.. py:attribute:: CC2NRadar.latitude
                  CC2NRadar.longitude
                  CC2NRadar.altitude
                  CC2NRadar.frequency
   :no-index:

   Resolved numeric latitude (°), longitude (°), altitude (m) and frequency (GHz).

.. py:attribute:: CC2NRadar.scan_type
                  CC2NRadar.sitename
   :no-index:

   Scan type and site name strings.

.. py:attribute:: CC2NRadar.fields
   :no-index:

   Mapping from moment name to a 2-D array of shape ``(nrays, max_bins)``. Shorter rows are padded with NaN.

.. py:attribute:: CC2NRadar.range
                  CC2NRadar.bins_per_sweep
   :no-index:

   Common range vector in metres and gate counts by sweep. The range axis uses the spacing of the first sweep. Check the per-sweep header settings if the spacing varies.

.. py:attribute:: CC2NRadar.max_bins
   :no-index:

   Largest aligned gate count across sweeps (integer).

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
