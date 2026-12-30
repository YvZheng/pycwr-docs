Radar I/O
===============

Use ``read_auto`` for a volume with coordinates and derived products. Use ``read_array`` or ``iter_sweeps`` to extract measurements in acquisition order. All three functions are also available directly from ``pycwr``.

Get the ZG170 standard-format (WSR-98D) volume from the :doc:`quickstart <../quickstart>` and the Z9250 SAB file from the :doc:`Nanjing case <../gallery>`. Keep the original names and run the scripts in that directory.

Read a volume
---------------

.. py:currentmodule:: pycwr.io

.. py:function:: read_auto(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)
   :no-index:

   Detect the format from file contents and, if necessary, the filename. Return a :doc:`PRD <prd>`. This reader expects base data and cannot import radar products, NEXRAD Level II archives or unidentified files.

The six volume readers share these arguments.

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Parameter
     - Type and meaning
   * - ``filename``
     - Path or seekable binary stream. Plain files, gzip, bzip2 and ZIP archives containing one file are supported.
   * - ``station_lon``, ``station_lat``
     - Floats in degrees east and north. Override longitude (−180 to 180) and latitude (−90 to 90) independently.
   * - ``station_alt``
     - Radar altitude above mean sea level (float, m). Convert antenna height above ground to altitude before use.
   * - ``effective_earth_radius``
     - Positive float in metres. The default of 4/3 × 6 371 km approximates standard atmospheric refraction.

With station arguments set to ``None``, the reader uses file or station metadata. SAB records lack coordinates, so the reader extracts a site ID from the filename. If lookup fails and the overrides are incomplete, it warns and leaves unspecified coordinates as NaN. Check the station ID, relocation history and antenna altitude before georeferencing.

.. py:function:: read_WSR98D(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)
   :no-index:

   Read WSR-98D standard base data into a PRD. The generic header must identify a base-data file. See :doc:`readers/wsr98d` for fields and ranges.

.. py:function:: read_SAB(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)
   :no-index:

   Read fixed-length records such as legacy SA, SB and CB into a PRD. Pairing split sweeps can change sweep indices. See :doc:`readers/sab`.

.. py:function:: read_CC(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)
   :no-index:

   Read a CC-family volume into a PRD. The ray count in the header must match the 3,000-byte records. See :doc:`readers/cc`. Check site coordinates and fields with the :download:`Aksu CC-D script </examples/api/readers_cc.py>`.

.. py:function:: read_SC(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)
   :no-index:

   Read SC/CD 1.0 base data into a PRD. This layout uses a 1,024-byte header and 4,000-byte ray records. See :doc:`readers/sc`. Use :download:`readers_sc_cd.py </examples/api/readers_sc_cd.py>` to inspect the range axis of each sweep.

.. py:function:: read_PA(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)
   :no-index:

   Read phased-array base data with generic type 16 into a PRD. Check the beam configuration and sweep count as described in :doc:`readers/pa`. Use :download:`readers_pa.py </examples/api/readers_pa.py>` to inspect the range axis of each sweep.

A filename containing ``SC`` may identify a 3,132-byte SAB layout. Use ``read_auto`` or ``radar_format`` to check the layout first. The :doc:`Z9240 example <../cases/sc>` uses ``read_SAB``.

:download:`Download io_volume.py </examples/api/io_volume.py>`

.. literalinclude:: /examples/api/io_volume.py
   :language: python

ZG170 has 1,815 rays in five sweeps, with 363 rays and 973 gates in the first sweep. Nanjing has nine sweeps and 3,313 rays after pairing. Both ``read_auto`` and ``read_CC`` read the :doc:`Aksu CC sample <readers/cc>`, whose header identifies the model as ``CINRAD-CC-D``. Observed volumes in the SC/CD 1.0 and PA layouts are still needed to test those readers.

Read physical sweeps
--------------------

These functions accept WSR-98D PPI scans and fixed-record SAB files. Use the same ``filename`` as for a volume. Sweeps are numbered from zero in acquisition order, counting separate reflectivity and Doppler scans individually. Arrays hold decoded values with NaN for missing gates. No site lookup or coordinate transformation is performed.

The :doc:`ZSE01 XAD volume <../cases/xad>` has site code ``NADPA`` and generic type 1. In this WSR-98D variant the ray length in the header differs from the actual byte count. The decompressed volume exceeds the 1 GiB limit for ``read_auto``. Use ``read_array`` for one sweep or ``iter_sweeps`` for all 12. Ten of the 11 moments have field names. Type 23 is unmapped.

.. py:function:: read_array(filename, field='dBZ', sweep=0, max_range_km=None, *, dtype='float32')
   :no-index:

   Read the zero-based integer ``sweep``. The string ``field`` names a single moment, e.g. ``dBZ`` for logarithmic radar reflectivity factor in dBZ or ``V`` for radial velocity in m/s. Return a 2-D ``numpy.ndarray`` indexed by ray and gate. An absent field raises ``KeyError`` and an out-of-range index raises ``IndexError``. Reading one sweep does not validate the remainder of the file.

.. py:function:: iter_sweeps(filename, fields=None, max_range_km=None, *, dtype='float32')
   :no-index:

   Pass one name or a nonempty iterable of names as ``fields``, or ``None`` for all known moments. Each sweep yields a dictionary of names and 2-D arrays. Unavailable moments are omitted, possibly leaving an empty dictionary. Unsupported names raise ``KeyError``. Call ``close()`` if stopping early.

A positive ``max_range_km`` includes native gate centres up to and including the given slant range in kilometres. ``None`` imposes no limit. Choose ``float32`` or ``float64`` for ``dtype``. Gate counts may vary across moments and sweeps.

:download:`Download io_arrays.py </examples/api/io_arrays.py>`

.. literalinclude:: /examples/api/io_arrays.py
   :language: python

ZG170 has a spacing of 75 m and the first gate centre lies 75 m from the radar. The 40 km limit retains 533 gates and gives an array of shape ``(363, 533)``.

Write files
---------------

See :doc:`exchange` for WSR-98D, SAB and NEXRAD Level II options, encoding constraints and read-back checks. See also :doc:`../save_data`.

Format and site metadata
------------------------

.. py:currentmodule:: pycwr.io.util

.. py:function:: radar_format(filename)
   :no-index:

   For a path or seekable binary stream, return ``WSR98D``, ``SAB``, ``CC``, ``SC``, ``PA``, ``NEXRAD_LEVEL2`` or ``None``. Detection checks the header before consulting the filename. Both ``AR2V`` and ``ARCHIVE2`` prefixes identify ``NEXRAD_LEVEL2``. PyCWR can :doc:`export these archives <exchange>`. Importing one with ``read_auto`` raises ``TypeError``.

.. py:function:: get_radar_info(filename)
   :no-index:

   Look up a unique four-digit station ID such as ``Z9250`` in a path or named stream. Return latitude (°), longitude (°), altitude (m) and frequency (GHz) in that order.

.. py:function:: get_radar_sitename(filename)
   :no-index:

   Resolve the same ``filename`` to a station name (str). An unidentified station returns ``"Unknown"``.

.. py:exception:: UnknownStationError
   :no-index:

   Subclass of ``ValueError`` raised by ``get_radar_info`` when the station ID is ambiguous, missing or absent from the table.

Time encoding
---------------

.. py:function:: julian2date(JulianDate, Msec)
   :no-index:

   ``JulianDate`` counts integer days with day 1 on 1970-01-01. ``Msec`` counts integer milliseconds since midnight. Return a timezone-naive ``datetime.datetime``.

.. py:function:: julian2date_SEC(Sec, Msec)
   :no-index:

   ``Sec`` counts whole seconds since 1970-01-01 00:00:00. Here ``Msec`` means **microseconds**. Return a timezone-naive ``datetime.datetime``.

.. py:function:: make_time_unit_str(dtobj)
   :no-index:

   Pass a UTC datetime as ``dtobj``. Return a ``seconds since YYYY-MM-DDThh:mm:ssZ`` string, discarding fractional seconds without converting time zones.

.. py:function:: date2num(dates, units)
   :no-index:

   Convert ``dates`` to seconds relative to the origin in ``units`` above. Accept naive ``datetime`` or ``numpy.datetime64`` scalars and arrays. Return a float or a ``float64`` array of the same shape.

:download:`Download io_metadata.py </examples/api/io_metadata.py>`

.. literalinclude:: /examples/api/io_metadata.py
   :language: python

The example yields an interval of 1.5 s. See :doc:`readers` for the interpretation of timestamps and azimuths by format.
