.. _wsr-98d-base-data:

Standard weather radar base data format (WSR-98D)
=======================================================

See :doc:`../../cases/wsr98d` for a first example. WSR-98D base data start with ``RSTM`` and have generic type 1. Type 2 identifies products. See :doc:`pa` for type 16. ``dBT`` and ``dBZ`` represent logarithmic radar reflectivity factor before and after filtering, both in dBZ.

.. py:currentmodule:: pycwr.io.WSR98DFile

Use the :doc:`radial inspection example <../readers>` to check times, ray counts, ranges and pairing before and after conversion.

:download:`Download readers.py </examples/api/readers.py>`

Decode and convert
------------------

.. py:class:: WSR98DBaseData(filename, station_lon=None, station_lat=None, station_alt=None)
   :no-index:

   Pass a path or seekable binary stream as ``filename``. Site coordinates come from ``SiteConfig``. Override individual values with floats ``station_lon`` (°E), ``station_lat`` (°N) and ``station_alt`` (antenna altitude in m above sea level).

.. py:class:: WSR98D2NRadar(WSR98D)
   :no-index:

   Pass the ``WSR98DBaseData`` instance as ``WSR98D``. The adapter organizes the decoded observations into sweeps for export as a PRD or Radar.

.. py:method:: WSR98D2NRadar.to_prd(effective_earth_radius=None)
               WSR98D2NRadar.ToPRD(effective_earth_radius=None)
   :no-index:

   Return a :doc:`PRD <../prd>`. ``effective_earth_radius`` is in metres, defaulting to four thirds of the Earth radius.

.. py:method:: WSR98D2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               WSR98D2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)
   :no-index:

   Return a Radar using the same effective Earth radius convention. ``**kwargs`` is passed to ``PRD.to_pyart_radar`` as described under :doc:`../exchange`. Capitalized names support existing scripts. Run :download:`readers_legacy.py </examples/api/readers_legacy.py>` on Nanjing and ZG170 to compare ray counts, Nyquist velocities and unambiguous ranges across method names.

Site and scan metadata
----------------------

.. py:method:: WSR98DBaseData.get_latitude_longitude_altitude_frequency()
   :no-index:

   Return a tuple of latitude (°), longitude (°), antenna altitude (m) and frequency (GHz). Altitude defaults to ``Height``. The reader divides ``Frequency`` (MHz) by 1,000.

.. py:method:: WSR98DBaseData.get_scan_type()
               WSR98DBaseData.get_sitename()
   :no-index:

   ``get_scan_type()`` maps task parameter ``ScanType`` to ``"ppi"`` for 0 or 1, ``"rhi"`` for 2 or 5, ``"sector"`` for 3 or 4 and ``"other"`` otherwise. ``get_sitename()`` decodes ``SiteName`` from the header as UTF-8, ignoring invalid bytes.

.. py:method:: WSR98DBaseData.get_sweep_start_ray_index()
               WSR98DBaseData.get_sweep_end_ray_index()
               WSR98D2NRadar.get_sweep_start_ray_index()
               WSR98D2NRadar.get_sweep_end_ray_index()
   :no-index:

   Return 1-D integer arrays of the first and last ray indices of each sweep respectively. Indices are zero-based and inclusive.

.. py:method:: WSR98DBaseData.get_rays_per_sweep()
               WSR98D2NRadar.get_rays_per_sweep()
   :no-index:

   Return ray counts by sweep as a 1-D integer array.

.. py:method:: WSR98DBaseData.get_scan_time()
               WSR98D2NRadar.get_scan_time()
   :no-index:

   Return a 1-D array of timezone-naive ``datetime.datetime`` values. The reader adds the seconds and microseconds in the ray header to midnight on 1 January 1970. The adapter uses the times of retained rays.

.. py:method:: WSR98DBaseData.get_azimuth()
               WSR98DBaseData.get_elevation()
               WSR98D2NRadar.get_azimuth()
               WSR98D2NRadar.get_elevation()
   :no-index:

   Return 1-D arrays of ray azimuths and elevations (°). The raw reader preserves the recorded angles. The adapter subtracts 360° from elevations greater than 180°.

.. py:method:: WSR98DBaseData.get_nyquist_velocity()
               WSR98DBaseData.get_unambiguous_range()
               WSR98D2NRadar.get_nyquist_velocity()
               WSR98D2NRadar.get_unambiguous_range()
   :no-index:

   Return 1-D arrays of Nyquist velocity (m/s) and maximum range (m). The reader assigns ``NyquistSpeed`` and ``MaximumRange`` to every ray in the corresponding sweep. ``get_unambiguous_range()`` returns the maximum detection range specified for pulse repetition frequency 1. The reader does not calculate theoretical unambiguous range separately.

.. py:method:: WSR98D2NRadar.get_fixed_angle()
   :no-index:

   Return the configured fixed angle (°) for each retained sweep. RHI uses ``Azimuth``. Other scans use ``Elevation`` with negative angles restored. For individual rays use ``get_azimuth()`` and ``get_elevation()``.

.. py:method:: WSR98D2NRadar.get_nradar_nyquist_speed()
               WSR98D2NRadar.get_NRadar_nyquist_speed()
   :no-index:

   Return sweep-level Nyquist velocities in m/s.

.. py:method:: WSR98D2NRadar.get_nradar_unambiguous_range()
               WSR98D2NRadar.get_NRadar_unambiguous_range()
   :no-index:

   Return the ``MaximumRange`` array (m) for the first pulse repetition frequency, one value per retained sweep.

Range coordinates
-----------------

.. py:method:: WSR98D2NRadar.get_nbins_per_sweep()
   :no-index:

   Return a 1-D integer array of aligned gate counts by sweep. Use the largest ray length of the first available field in the order ``V``, ``Vc``, ``W``, ``Wc``, ``dBZ``, ``Zc``, ``dBT``. If none is present, use the maximum over the other fields.

.. py:method:: WSR98D2NRadar.get_range_per_radial(length, sweep=0)
   :no-index:

   Pass a positive integer gate count ``length`` and a zero-based retained sweep index ``sweep``. Return a 1-D array of aligned gate-centre ranges (m). Use ``DopplerResolution`` when the sweep contains Doppler moments and ``LogResolution`` otherwise. A nonpositive ``StartRange`` puts the first centre at one gate spacing.

.. py:method:: WSR98D2NRadar.get_dbz_range_per_radial(length, sweep=0)
   :no-index:

   Use the same arguments as ``get_range_per_radial``. Return reflectivity gate-centre ranges (m) using ``LogResolution``. When the moment mask includes a Doppler moment and ``StartRange`` equals the Doppler spacing, the reflectivity axis starts at one reflectivity spacing.

Pair split sweeps
^^^^^^^^^^^^^^^^^

.. py:method:: WSR98D2NRadar.get_dbz_idx()
               WSR98D2NRadar.get_v_idx()
   :no-index:

   The reader groups ``dBZ``, ``Zc`` and ``dBT`` as reflectivity moments, and ``V``, ``Vc``, ``W`` and ``Wc`` as Doppler moments. The first method returns indices of original sweeps with reflectivity but no Doppler moments. The second returns indices of sweeps with Doppler but no reflectivity moments. Other fields do not affect this test.

   Automatic pairing searches backwards from a Doppler sweep for the nearest preceding unpaired reflectivity sweep with compatible range origins and a configured elevation difference of at most 0.5°. RHI sweeps remain separate. See ``dBZ_index_alone`` and ``v_index_alone`` for the actual pairs.

.. py:method:: WSR98D2NRadar.get_remove_radial_indices()
               WSR98D2NRadar.get_reomve_radial_num()
   :no-index:

   Return a list of raw ray indices removed by pairing. The second spelling is a compatibility alias.

.. py:method:: WSR98D2NRadar.interp_dBZ(field_with_dBZ_num, field_without_dBZ_num)
   :no-index:

   Compatibility method. Pass the original zero-based integer indices of the source reflectivity and target Doppler sweeps. Match rays by nearest azimuth and update the target’s fields and raw gate codes in place, replacing entries with matching names. Return ``None``. The adapter already pairs compatible sweeps during construction.

.. py:method:: WSR98D2NRadar.interp_VCP26(dBZ_sweep_index, V_sweep_index)
   :no-index:

   Compatibility method. Supply two original sweep index sequences in ``dBZ_sweep_index`` and ``V_sweep_index``. Calls ``interp_dBZ`` pairwise up to the shorter length and returns ``None``.

Download the `Xi’an Z9290 volume <https://raw.githubusercontent.com/XiaoYang943/gislogic-map-services/78f7ba76e4fce89454322a54f7768a64815f2b66/isosurface/src/main/resources/data/contour/source/Z_RADR_I_Z9290_20230816035137_O_DOR_CB_CAP_FMT.bin.bz2>`_ and retain the filename. This WSR-98D observation from 16 August 2023 uses VCP21. The two pairs of split sweeps allow us to check both compatibility methods. The sample does not exercise a complete VCP26 scan strategy.

:download:`Download readers_wsr.py </examples/api/readers_wsr.py>`

.. literalinclude:: /examples/api/readers_wsr.py
   :language: python

The original 11 sweeps and 3,890 rays become nine sweeps and 3,176 rays after automatic pairing. The script copies measurements from sweeps 0 and 2 to sweeps 1 and 3 respectively in memory. For each of the 352 rays in each target sweep it checks ``dBZ`` and missing positions against the closest source azimuth, accounting for wraparound at north. In both pairs of sweeps, the target rays were sampled about 21.0–51.9 s after the corresponding source rays. The paired reflectivity and radial velocity measurements retain this time offset.

The first paired sweep retains the Doppler sweep’s ``MaximumRange`` of 200,000 m. The original reflectivity sweep reports 400,000 m, and its last native gate centre lies at 399,900 m. Check the range axis of the selected moment before applying a range limit.

Public attributes
-----------------

.. py:attribute:: WSR98DBaseData.filename
                  WSR98DBaseData.fid
   :no-index:

   Original path or input object and binary stream used for decoding. The reader closes files it opens. A caller-supplied seekable stream stays open and returns to its initial position.

.. py:attribute:: WSR98DBaseData.station_lon
                  WSR98DBaseData.station_lat
                  WSR98DBaseData.station_alt
   :no-index:

   Longitude, latitude and altitude overrides or ``None``. Read the adapter attributes for resolved coordinates.

.. py:attribute:: WSR98D2NRadar.WSR98D
   :no-index:

   Original reader instance supplied to the constructor.

.. py:attribute:: WSR98DBaseData.header
                  WSR98D2NRadar.header
   :no-index:

   Header dictionary keyed by block. The raw reader retains all ``CutConfig`` entries. The adapter keeps only retained sweeps, transfers ``LogResolution`` from the source reflectivity sweep and adjusts ``StartRange`` for the paired gate origins.

.. py:attribute:: WSR98DBaseData.radial
                  WSR98D2NRadar.radial
   :no-index:

   Sequence of ray dictionaries. Each moment in ``fields`` is a 1-D array whose length may vary between rays. Decoding uses ``(code − Offset) / Scale``. Codes 0–4 become NaN. Inspect ``gate_codes`` for the original codes.

.. py:attribute:: WSR98DBaseData.nsweeps
                  WSR98DBaseData.nrays
                  WSR98D2NRadar.nsweeps
                  WSR98D2NRadar.nrays
   :no-index:

   Integer counts of sweeps and rays respectively in this representation.

.. py:attribute:: WSR98DBaseData.sweep_start_ray_index
                  WSR98D2NRadar.sweep_start_ray_index
   :no-index:

   Integer array of first ray indices by sweep.

.. py:attribute:: WSR98DBaseData.sweep_end_ray_index
                  WSR98D2NRadar.sweep_end_ray_index
   :no-index:

   Integer array of inclusive last ray indices for each sweep.

.. py:attribute:: WSR98D2NRadar.azimuth
                  WSR98D2NRadar.elevation
   :no-index:

   Arrays of ray azimuths and elevations (°).

.. py:attribute:: WSR98D2NRadar.latitude
                  WSR98D2NRadar.longitude
                  WSR98D2NRadar.altitude
                  WSR98D2NRadar.frequency
   :no-index:

   Resolved numeric latitude (°), longitude (°), altitude (m) and frequency (GHz).

.. py:attribute:: WSR98D2NRadar.scan_type
                  WSR98D2NRadar.sitename
   :no-index:

   Scan type and site name strings.

.. py:attribute:: WSR98D2NRadar.fields
   :no-index:

   Mapping from moment name to a 2-D array of shape ``(nrays, max_bins)``. Shorter rows are padded with NaN.

.. py:attribute:: WSR98D2NRadar.range
                  WSR98D2NRadar.bins_per_sweep
   :no-index:

   Aligned ranges (m) of the first retained sweep, extended to ``max_bins`` gates, and the aligned gate counts of individual sweeps. Use ``get_range_per_radial(length, sweep)`` or the corresponding PRD sweep coordinates for positioning.

.. py:attribute:: WSR98D2NRadar.max_bins
   :no-index:

   Largest aligned gate count across sweeps (integer).

.. py:attribute:: WSR98D2NRadar.extended_fields
   :no-index:

   Native-range data keyed by moment and sweep.

.. py:attribute:: WSR98D2NRadar.gate_flags
   :no-index:

   Dictionary of packed gate flags. Use ``PRD.get_gate_mask`` for Boolean arrays.

.. py:attribute:: WSR98D2NRadar.dBZ_index_alone
                  WSR98D2NRadar.v_index_alone
   :no-index:

   Paired original reflectivity and Doppler sweep index arrays, in corresponding order.

.. py:attribute:: WSR98D2NRadar.flag_match
   :no-index:

   Boolean. True when ``LogResolution`` equals ``DopplerResolution`` in every retained sweep with Doppler moments, including when no such sweeps exist. Gate counts may still differ.

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
