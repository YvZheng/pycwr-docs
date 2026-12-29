Phased-array base data
==========================

``pycwr.io.read_PA`` reads binary radar data with the ``RSTM`` signature and generic type 16. Beam configuration blocks precede the sweep descriptions. Each ray has a 128-byte header and each moment has a 32-byte header.

The :doc:`FSM00 ETW file <../../cases/etw>` uses NetCDF4 and the :doc:`ZSE01 XAD file <../../cases/xad>` uses ``RSTM`` type 1. Neither file can be read with ``read_PA``. The file name and site code alone cannot establish the antenna design.

.. py:currentmodule:: pycwr.io.PAFile

**Inspect native ranges**

Unpack the :download:`format test records </examples/protocol-fixtures.zip>` and run the example in the directory containing ``pa.bin``. All records in the archive are synthetic. Expect a warning when the reader aligns the two different gate spacings in this file.

.. code-block:: python

   from pycwr.io import read_PA

   volume = read_PA("pa.bin")
   for i, sweep in enumerate(volume.fields):
       print(i, sweep.range.values[:2])
       if "dBZ" in sweep:
           z = volume.get_sweep_field(i, "dBZ", range_mode="native")
           print(z.shape, z.range.values[:2])

Reflectivity and Doppler moments may have different gate spacings at the same elevation. A sweep containing ``V``, ``Vc``, ``W``, ``Wc`` or ``VELSZ`` uses the Doppler grid for alignment. Other sweeps use the reflectivity grid. When the spacings differ, the reader warns and copies reflectivity only at coincident gate centres. Unmatched positions become NaN. Use ``range_mode="native"`` to access the full set of recorded gates.

Download :download:`readers_pa.py </examples/api/readers_pa.py>` and run ``python readers_pa.py pa.bin`` in the data directory. The script checks sweep order, time, range and reflectivity. Add ``--pyart`` to check the shared range axis of the bundled Radar object. Use the per-sweep native coordinates when the grids cannot share a common spacing and origin.

**Validation scope** · The script ran on records constructed from the trial specification. One file had the first gate at 500 m and Doppler and reflectivity spacings of 75.25 m and 150.5 m respectively. The second aligned gate was at 575.25 m and the second native ``dBZ`` gate at 650.5 m. A file with two interleaved elevations produced nonmonotonic ray times after grouping by sweep. A measured type 16 volume remains to be tested.

Run ``python readers_pa.py pa_interleaved.bin`` to inspect interleaved acquisition. The first gates are at 500 m and 250 m. The two native grids do not share a common origin and spacing. Keep the sweep coordinates separate and omit ``--pyart`` for this file. Forcing the conversion raises ``ValueError``.

**Moments and missing data**

Read one or two unsigned bytes per gate. For codes of 5 or more, the decoder returns ``(code - Offset) / Scale`` as ``float32``. Codes 0–4 indicate a signal below threshold, range folding, no scan, unknown data and a reserved value respectively. All become NaN. The PA reader does not retain these categories in ``PRD.gate_flags``, so missing gates cannot identify range folding. If any ray has a nonzero blanking flag, every sweep exposes a ``spot_blank`` coordinate indexed by ray.

Types 19, 21, 26 and 27 are stored separately as ``POTS`` (phase of the time series), ``COP`` (change in that phase relative to a reference map), ``VELSZ`` (velocity recovered by SZ coding) and ``DR`` (depolarization ratio). Their unit attributes are ``unknown``. Confirm the units with the provider before analysis. Reserved type 23 has no assigned physical meaning.

The CMA Meteorological Observation Centre's trial specification 《相控阵天气雷达基数据标准格式（试用）》 (October 2020) describes file and site configuration in Tables 2-1 to 2-3, scans, beams and moment types in Tables 2-4 to 2-8, and ray order and encoding in section 3.1 and Tables 3-1 to 3-3.

Decode and convert
------------------

.. py:class:: PABaseData(filename, station_lon=None, station_lat=None, station_alt=None)
   :no-index:

   Pass a path or seekable binary stream as ``filename``. Override individual site values with floats ``station_lon`` (degrees east), ``station_lat`` (degrees north) and ``station_alt`` (antenna altitude in metres).

   The reader checks the signature, type, sweep count and ray numbering. A positive ``LengthOfData`` must match the combined byte length of moment headers and payloads. A mismatch between a positive ``CutIndex`` and the ray elevation number, or duplicate named moments on a ray, raises ``ValueError``.

.. py:class:: PA2NRadar(pa_reader)
   :no-index:

   Pass the ``PABaseData`` instance as ``pa_reader``. The adapter organizes the decoded observations into sweeps for export as a PRD or Radar.

.. py:method:: PA2NRadar.ToPRD(effective_earth_radius=None)
   :no-index:

   Return a :doc:`PRD <../prd>`. The effective Earth radius ``effective_earth_radius`` is in metres and defaults to four thirds of Earth's radius. Use the case-sensitive name ``ToPRD`` on this adapter.

.. py:method:: PA2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               PA2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)
   :no-index:

   Return a Radar using the same effective Earth radius convention. ``**kwargs`` is passed to ``PRD.to_pyart_radar`` as described under :doc:`../exchange`. Capitalized names support existing scripts.

Site and scan metadata
----------------------

.. py:method:: PABaseData.get_latitude_longitude_altitude_frequency()
   :no-index:

   Return a tuple of latitude (°), longitude (°), antenna altitude (m) and frequency (GHz), in that order. Explicit site overrides take precedence. Header latitudes outside ±90°, longitudes outside ±180° or altitudes outside 0–9,000 m trigger a warning and become NaN unless overridden. Confirm the site before georeferencing. Frequency is converted from MHz. Nonpositive frequencies become NaN.

.. py:method:: PABaseData.get_scan_type()
               PABaseData.get_sitename()
   :no-index:

   The first returns ``"ppi"`` for ``ScanType`` 0 or 1, ``"rhi"`` for 2 or 5, ``"sector"`` for 3 or 4 and ``"other"`` otherwise. The second returns the site name from the header.

.. py:method:: PABaseData.get_sweep_start_ray_index()
               PABaseData.get_sweep_end_ray_index()
   :no-index:

   Return 1-D integer arrays of the first and last ray indices of each sweep respectively. Indices are zero-based and inclusive.

.. py:method:: PABaseData.get_rays_per_sweep()
               PA2NRadar.get_rays_per_sweep()
   :no-index:

   Return ray counts by sweep as a 1-D integer array.

.. py:method:: PABaseData.get_scan_time()
               PA2NRadar.get_scan_time()
   :no-index:

   Return a 1-D array of timezone-naive ``datetime`` objects. Each time comes from the ray's whole seconds since 1 January 1970, 00:00 UTC, plus microseconds.

   With ``RayOrder=0``, elevations received simultaneously can be interleaved. When the elevation numbers cover all cuts, the reader groups rays by sweep and preserves acquisition order within each group. If time decreases anywhere in the grouped sequence, ``volume.metadata["ray_times_increase"]`` is the string ``"false"``. The earliest and latest rays then set the volume start and end times.

.. py:method:: PABaseData.get_azimuth()
               PABaseData.get_elevation()
               PA2NRadar.get_azimuth()
               PA2NRadar.get_elevation()
   :no-index:

   Return 1-D arrays of ray azimuths and elevations (°). ``PABaseData`` retains recorded elevations. ``PA2NRadar`` subtracts 360° from elevations above 180°.

.. py:method:: PABaseData.get_nyquist_velocity()
               PABaseData.get_unambiguous_range()
               PA2NRadar.get_nyquist_velocity()
               PA2NRadar.get_unambiguous_range()
   :no-index:

   Return 1-D arrays of Nyquist velocity (m/s) and maximum detection range (m) for each ray. The range comes from ``MaximumRange`` for the first pulse repetition frequency of the sweep.

.. py:method:: PA2NRadar.get_fixed_angle()
   :no-index:

   Return the fixed angle of each sweep in degrees. The result is a 1-D array of azimuths for ``"rhi"`` or elevations otherwise.

.. py:method:: PA2NRadar.get_NRadar_nyquist_speed()
   :no-index:

   Return sweep-level Nyquist velocities in m/s.

.. py:method:: PA2NRadar.get_NRadar_unambiguous_range()
   :no-index:

   Return the maximum detection range (m) for each sweep from ``MaximumRange``.

Range coordinates
-----------------

.. py:method:: PA2NRadar.get_nbins_per_sweep()
   :no-index:

   Return a 1-D integer array of maximum gate counts on the aligned grid of each sweep. The reader uses the floating-point ``DopplerResolution`` or ``LogResolution`` in metres for that sweep. A zero spacing triggers a warning and a 30 m assumption. Negative or nonfinite spacings raise ``ValueError``.

.. py:method:: PA2NRadar.get_range_per_radial(length)
   :no-index:

   Pass a positive integer ``length``. Return that many slant ranges (m) on the first sweep's aligned grid. By convention PyCWR uses a positive ``StartRange`` for the first gate centre. Otherwise the first centre is one gate spacing from the radar.

.. py:method:: PA2NRadar.get_dbz_range_per_radial(length)
   :no-index:

   Pass a positive integer ``length``. Return a 1-D array of centres (m) using sweep 0 reflectivity spacing and the same first-gate convention. For other sweeps use the ``range`` coordinate of the native field.

Public attributes
-----------------

.. py:attribute:: PABaseData.filename
                  PABaseData.fid
   :no-index:

   Original path or input object and the binary stream used during decoding. Files opened by the reader are closed after parsing.

.. py:attribute:: PABaseData.station_lon
                  PABaseData.station_lat
                  PABaseData.station_alt
   :no-index:

   Longitude, latitude and altitude overrides or ``None``. Read the adapter attributes for resolved coordinates.

.. py:attribute:: PA2NRadar.pa_reader
   :no-index:

   Original reader instance supplied to the constructor.

.. py:attribute:: PABaseData.header
                  PA2NRadar.header
   :no-index:

   Header dictionary keyed by block. ``SiteConfig`` contains the antenna type ``AntennaType`` and transmit/receive module count ``TRNumber``. The legacy keys ``BeamWidthHori`` and ``BeamWidthVert`` give the horizontal and vertical widths (°) of the first transmit beam or NaN when unavailable. Use ``RxBeamWidthH`` and ``RxBeamWidthV`` in ``CutConfig`` for per-sweep receive beamwidths. Angular resolution is recorded separately as ``AngleResolution``.

.. py:attribute:: PABaseData.radial
                  PA2NRadar.radial
   :no-index:

   List of ray dictionaries in sweep order. ``fields`` stores 1-D native moment arrays. Lengths can vary by moment and ray. See ``SequenceNumber`` for the original record number.

.. py:attribute:: PABaseData.nsweeps
                  PABaseData.nrays
                  PA2NRadar.nsweeps
                  PA2NRadar.nrays
   :no-index:

   Integer counts of sweeps and rays respectively in this representation.

.. py:attribute:: PABaseData.sweep_start_ray_index
                  PA2NRadar.sweep_start_ray_index
   :no-index:

   Integer array of first ray indices by sweep.

.. py:attribute:: PABaseData.sweep_end_ray_index
                  PA2NRadar.sweep_end_ray_index
   :no-index:

   Integer array of inclusive last ray indices for each sweep.

.. py:attribute:: PA2NRadar.azimuth
                  PA2NRadar.elevation
   :no-index:

   Arrays of ray azimuths and elevations (°).

.. py:attribute:: PA2NRadar.latitude
                  PA2NRadar.longitude
                  PA2NRadar.altitude
                  PA2NRadar.frequency
   :no-index:

   Resolved numeric latitude (°), longitude (°), altitude (m) and frequency (GHz).

.. py:attribute:: PA2NRadar.scan_type
                  PA2NRadar.sitename
   :no-index:

   Scan type and site name strings.

.. py:attribute:: PA2NRadar.fields
   :no-index:

   Dictionary of 2-D ``float32`` arrays indexed by field name. Dimensions are ray and gate. Each sweep uses its own aligned range axis. Shorter rows have trailing NaNs.

.. py:attribute:: PA2NRadar.range
                  PA2NRadar.bins_per_sweep
   :no-index:

   The first gives ranges (m) at the sweep 0 aligned spacing out to the maximum gate count of the volume. The second gives aligned gate counts per sweep. Use ``volume.fields[i].range`` for the aligned coordinates of sweep ``i``.

.. py:attribute:: PA2NRadar.extended_fields
   :no-index:

   Dictionary keyed by field name and sweep index. It holds data and coordinates only where native and aligned grids differ. Retrieve any native field through ``volume.get_sweep_field(i, name, range_mode="native")``.

.. py:attribute:: PABaseData.LengthOfData
                  PABaseData.MomentNum
   :no-index:

   The data block size in bytes and moment count declared by the final input ray, both integers. After grouping by sweep, the last input ray can differ from ``radial[-1]``.

.. py:attribute:: PA2NRadar.rays_per_sweep
   :no-index:

   1-D integer array of ray counts per sweep.

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
