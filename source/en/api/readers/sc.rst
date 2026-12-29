SC volumes
===============

Use ``pycwr.io.read_SC`` for an SC/CD volume with a 1,024-byte file header and 4,000 bytes per ray. The sweep count is ``stype`` minus 100 for ``stype`` values from 101 to 130. Section 1.4 of the SC/CD specification requires at least 360 rays per volume sweep, with up to 998 gates per ray. The reader also accepts nonempty sweeps with fewer rays. Check their azimuthal coverage before analysis.

The :doc:`Z9240 observation <../../cases/sc>` has ``SC`` in its file name but uses 3,132-byte :doc:`SAB records <sab>`. Start with :doc:`read_auto <../io>` when the layout is unknown.

.. py:currentmodule:: pycwr.io.SCFile

**Check gate spacing by sweep**

Unpack the :download:`format test records </examples/protocol-fixtures.zip>` and run the example in the directory containing ``sc_cd.bin``. All records in the archive are synthetic. Site coordinates, times and field values are for decoder tests only.

.. code-block:: python

   from pycwr.io import read_SC

   volume = read_SC("sc_cd.bin")
   for i, sweep in enumerate(volume.fields):
       print(i, sweep.dBZ.shape, sweep.range.values[[0, -1]])

Each line gives the sweep index, reflectivity array shape (rays, gates) and slant ranges of the first and last gate centres (m). Gate spacing can vary by sweep. Even arrays of the same shape may sample different ranges.

Download :download:`readers_sc_cd.py </examples/api/readers_sc_cd.py>` and run ``python readers_sc_cd.py sc_cd.bin`` in the data directory. The script compares all four decoded fields and their missing values with the individual ray records. Add ``--pyart`` to check reflectivity placement on the shared range axis of the bundled Radar object.

**Validation scope** · The script ran on two sweeps constructed from the specification. The first had 360 rays and 998 gates at 250 m spacing. The second had 361 rays and 460 gates at 500 m spacing, with gate centres from 500 m to 230,000 m. A measured volume with this layout remains to be tested.

**Recorded moments and encoding**

In the table, ``c`` is the unsigned byte stored in a gate. The maximum measurable velocity ``vmax`` in m/s is the sweep's ``MaxV`` divided by 100. Decoded arrays have dtype ``float32``.

.. list-table::
   :header-rows: 1
   :widths: 17 40 43

   * - Field
     - Quantity
     - Value for valid codes
   * - ``dBZ``
     - Reflectivity (dBZ)
     - ``(c - 64) / 2``
   * - ``dBT``
     - Uncorrected reflectivity (dBZ)
     - ``(c - 64) / 2``
   * - ``V``
     - Radial velocity (m/s)
     - ``vmax * (c - 128) / 127.5``
   * - ``W``
     - Spectrum width (m/s)
     - ``vmax * c / 256``

The decoder maps code 0 to NaN for all four moments. Velocity code 128 indicates an echo with no velocity measurement and also maps to NaN. Positive velocities point away from the radar, negative velocities towards it. A zero ``MaxV`` prevents calibration of velocity and spectrum width. The reader warns and sets ``V`` and ``W`` to NaN for that sweep.

Chengdu Jinjiang Electronic Group, 《新一代天气雷达（CINRAD）数据格式（SC、CD）》 (13 March 2018), sections 1.3.1–1.3.3, describes the site, instrument and scan parameters. Section 1.4 gives the angle and gate encodings.

Decode and convert
------------------

.. py:class:: SCBaseData(filename, station_lon=None, station_lat=None, station_alt=None)
   :no-index:

   Pass a path or seekable binary stream as ``filename``. The site header supplies the defaults. Override individual values with floats ``station_lon`` (degrees east), ``station_lat`` (degrees north) and ``station_alt`` (antenna altitude in metres).

.. py:class:: SC2NRadar(SC)
   :no-index:

   Pass the ``SCBaseData`` instance as ``SC``. The adapter organizes the decoded observations into sweeps for export as a PRD or Radar.

.. py:method:: SC2NRadar.to_prd(effective_earth_radius=None)
               SC2NRadar.ToPRD(effective_earth_radius=None)
   :no-index:

   Return a :doc:`PRD <../prd>`. ``effective_earth_radius`` is in metres, defaulting to four thirds of the Earth radius.

.. py:method:: SC2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               SC2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)
   :no-index:

   Return a Radar using the same effective Earth radius convention. ``**kwargs`` is passed to ``PRD.to_pyart_radar`` as described under :doc:`../exchange`. Capitalized names support existing scripts.

Site and scan metadata
----------------------

.. py:method:: SCBaseData.get_latitude_longitude_altitude_frequency()
   :no-index:

   Return a tuple of latitude (°), longitude (°), antenna altitude (m) and frequency (GHz), in that order. Angles in milliarcseconds are divided by 3,600,000 and altitude is converted from millimetres. Frequency comes from the wavelength in µm. For a nonpositive wavelength the reader warns and assumes 2.765 GHz.

   If both encoded coordinates are nonzero and the longitude and latitude magnitudes are at most 18,000 and 9,000 respectively, the reader warns and interprets them as legacy hundredths of a degree. This test is ambiguous near the intersection of the equator and prime meridian. Missing or invalid coordinates trigger a warning and unresolved values become NaN. Verify the site before georeferencing.

.. py:method:: SCBaseData.get_scan_type()
               SCBaseData.get_sitename()
   :no-index:

   The first returns ``"ppi"`` for these volume sweeps. The second looks up the station ID in the file name and returns the site name or ``"Unknown"``. Name lookup is independent of the site coordinates in the header.

.. py:method:: SCBaseData.get_sweep_start_ray_index()
               SCBaseData.get_sweep_end_ray_index()
               SC2NRadar.get_sweep_start_ray_index()
               SC2NRadar.get_sweep_end_ray_index()
   :no-index:

   Return 1-D integer arrays of the first and last ray indices of each sweep respectively. Indices are zero-based and inclusive.

.. py:method:: SCBaseData.get_rays_per_sweep()
               SC2NRadar.get_rays_per_sweep()
   :no-index:

   Return ray counts by sweep as a 1-D integer array.

.. py:method:: SCBaseData.get_scan_time()
               SC2NRadar.get_scan_time()
   :no-index:

   Return a 1-D array of ``datetime`` objects. Ray times are evenly interpolated between the volume start, including microseconds, and end, including hundredths of a second. PyCWR subtracts eight hours by convention. Confirm the time zone with the provider because the specification leaves it open. A two-digit year triggers a warning and is used literally. The reader does not infer a century.

.. py:method:: SCBaseData.get_azimuth()
               SCBaseData.get_elevation()
               SC2NRadar.get_azimuth()
               SC2NRadar.get_elevation()
   :no-index:

   Return 1-D arrays of ray azimuths and elevations (°). Azimuth is the midpoint of the shorter arc between the two bearings at 360°/65,536 per count. Elevation is the arithmetic mean of the two angles at 120°/65,536 per count. If all start and end azimuths in a sweep are zero, the reader warns and estimates bearings at equal intervals from north around a full circle.

.. py:method:: SCBaseData.get_nyquist_velocity()
               SCBaseData.get_unambiguous_range()
               SC2NRadar.get_nyquist_velocity()
               SC2NRadar.get_unambiguous_range()
   :no-index:

   Return 1-D arrays of Nyquist velocity (m/s) and maximum measurement range (m), repeating ``MaxV / 100`` and ``MaxL * 10`` on each ray of the sweep. The latter can differ from the last gate centre.

.. py:method:: SC2NRadar.get_fixed_angle()
   :no-index:

   Return the 1-D array of nominal sweep elevations (°), ``Swangles / 100``. Elevations for individual rays come from the ray records.

.. py:method:: SC2NRadar.get_nradar_nyquist_speed()
               SC2NRadar.get_NRadar_nyquist_speed()
   :no-index:

   Return sweep-level Nyquist velocities in m/s.

.. py:method:: SC2NRadar.get_nradar_unambiguous_range()
               SC2NRadar.get_NRadar_unambiguous_range()
   :no-index:

   Return the maximum measurement range (m) for each sweep from ``MaxL``.

Range coordinates
-----------------

.. py:method:: SC2NRadar.get_nbins_per_sweep()
   :no-index:

   Return a 1-D integer array of gate counts from ``binnumber``. A zero count or spacing triggers a warning and a fallback to 500 gates or 500 m respectively. For a nonzero but incorrect header value in an old file, check the actual scan configuration.

.. py:method:: SC2NRadar.get_range_per_radial(length)
   :no-index:

   Pass a positive integer ``length``. Return that many gate centres (m) at the **first sweep's** spacing, starting one spacing from the radar. Sweep ``i`` has spacing ``header["binWidth"][i] / 10`` in metres. Use ``volume.fields[i].range`` for its range axis.

Public attributes
-----------------

.. py:attribute:: SCBaseData.filename
                  SCBaseData.fid
   :no-index:

   Original path or input object and the binary stream used during decoding. Files opened by the reader are closed after parsing.

.. py:attribute:: SCBaseData.station_lon
                  SCBaseData.station_lat
                  SCBaseData.station_alt
   :no-index:

   Longitude, latitude and altitude overrides or ``None``. Read the adapter attributes for resolved coordinates.

.. py:attribute:: SC2NRadar.SC
   :no-index:

   Original reader instance supplied to the constructor.

.. py:attribute:: SCBaseData.header
   :no-index:

   Header dictionary. ``LayerParam`` holds the original sweep parameters. ``binWidth`` contains the spacings in decimetres used by the reader, including any fallback.

.. py:attribute:: SCBaseData.radial
                  SC2NRadar.radial
   :no-index:

   List of ray dictionaries. Each ``fields`` dictionary contains one array per moment, with one element per gate in the sweep.

.. py:attribute:: SCBaseData.nsweeps
                  SCBaseData.nrays
                  SC2NRadar.nsweeps
                  SC2NRadar.nrays
   :no-index:

   Integer counts of sweeps and rays respectively in this representation.

.. py:attribute:: SCBaseData.sweep_start_ray_index
                  SC2NRadar.sweep_start_ray_index
   :no-index:

   Integer array of first ray indices by sweep.

.. py:attribute:: SCBaseData.sweep_end_ray_index_add1
   :no-index:

   Last ray index plus one per sweep, suitable as an exclusive slice endpoint.

.. py:attribute:: SC2NRadar.sweep_end_ray_index
   :no-index:

   Integer array of inclusive last ray indices for each sweep.

.. py:attribute:: SC2NRadar.azimuth
                  SC2NRadar.elevation
   :no-index:

   Arrays of ray azimuths and elevations (°).

.. py:attribute:: SC2NRadar.latitude
                  SC2NRadar.longitude
                  SC2NRadar.altitude
                  SC2NRadar.frequency
   :no-index:

   Resolved numeric latitude (°), longitude (°), altitude (m) and frequency (GHz).

.. py:attribute:: SC2NRadar.scan_type
                  SC2NRadar.sitename
   :no-index:

   Scan type and site name strings.

.. py:attribute:: SC2NRadar.fields
   :no-index:

   Dictionary of ``float32`` arrays keyed by field name. Each has shape ``(nrays, max_bins)`` with trailing NaNs on shorter rays.

.. py:attribute:: SC2NRadar.range
                  SC2NRadar.bins_per_sweep
   :no-index:

   The first contains ``max_bins`` ranges (m) at the sweep 0 spacing. The second gives the gate count used for each sweep. Use ``volume.fields[i].range`` for per-sweep analyses.

.. py:attribute:: SC2NRadar.max_bins
   :no-index:

   Largest aligned gate count across sweeps (integer).

.. py:attribute:: SCBaseData.MaxV
   :no-index:

   First-sweep maximum speed (m/s). Each sweep retains its own configured limit.

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
