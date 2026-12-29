Export and interoperability
===========================

Before writing a volume, check the site, scan mode and range gates. File writers and in-memory conversions impose different constraints on range axes. Compare coordinates as well as values before comparing products.

Get the ZG170 standard-format volume from the :doc:`quickstart <../quickstart>` and the Z9250 SAB file from the :doc:`Nanjing case <../gallery>`. Keep the original names and run the scripts in that directory.

Shared writer options
---------------------

Writers return an absolute path as a string. The ``pycwr.io.write_*`` shortcuts and :doc:`PRD methods <prd>` forward keyword arguments to the full signatures below.

Before switching an existing script to a shortcut, try :download:`writer_parity.py </examples/api/writer_parity.py>`. It calls the module functions and shortcuts in a temporary directory and compares the WSR-98D, SAB, MSG31 and MSG1 files byte for byte. Read the files back to check whether the format preserves the original measurements.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Argument
     - Type and constraints
   * - ``prd``
     - A PPI volume represented by a PRD. Omit this argument on instance methods.
   * - ``filename``
     - Destination path (string or path object). Missing parent directories are created.
   * - ``field_names``
     - A field name or sequence of names. ``None`` selects fields according to the target format. Specify a subset to control which moments are exported.
   * - ``overwrite``
     - Boolean. Existing paths raise ``FileExistsError`` by default. ``True`` replaces an existing file.
   * - ``strict``
     - Boolean for WSR-98D and NEXRAD. ``True`` rejects unsupported or unavailable names in an explicit selection. ``False`` skips them when possible. Required moments and other format constraints still apply.
   * - ``compression``, ``compresslevel``
     - WSR-98D and SAB only. A ``.bz2`` suffix or ``compression="bz2"`` selects bzip2. Other files are uncompressed by default. Choose an integer from 1 to 9 for the block size setting.

Run the examples in writable directories. Choose new output names before repeating an export.

WSR-98D standard format
-----------------------

.. py:currentmodule:: pycwr.io

.. py:function:: write_wsr98d(prd, filename, **kwargs)
   :no-index:

   Write a standard-format volume. Supply valid coordinates, altitude and frequency, with at least two rays per sweep.

.. py:currentmodule:: pycwr.io.WSR98DFile

.. py:function:: write_wsr98d(prd, filename, field_names=None, strict=True, overwrite=False, site_code=None, site_name=None, task_name=None, frequency=None, rda_version=None, radar_type=None, *, compression=None, compresslevel=9, range_mode='native')
   :no-index:

   Write native gates by default, retaining recorded spacing, ray lengths and precision where representable. ``range_mode="aligned"`` writes the shared PRD range axis of each sweep. If native grids cannot be represented together in the header, write separate files or explicitly select aligned ranges.

- ``site_code``, ``site_name`` and ``task_name`` are strings stored as ASCII, limited to 8, 32 and 32 bytes respectively. Provide transliterations for non-ASCII names.
- ``frequency`` is a positive float in GHz. ``None`` uses the value in ``scan_info``. A band designation alone does not determine the operating frequency.
- ``rda_version`` and ``radar_type`` are integer version and instrument codes. The writer uses metadata when available, otherwise 722951 and 1.
- Default selection includes encodable moments such as ``dBT``, ``dBZ``, ``V``, ``W``, ``ZDR``, ``CC``, ``PhiDP`` and ``KDP``. Corrected fields ``Zc``, ``Vc``, ``Wc`` and ``ZDRc`` have distinct codes. ``KDPc`` has no output code. UTC seconds since 1970 must lie between 0 and 2³¹−1.

Fixed-length SA, SB and CB records
----------------------------------

.. py:currentmodule:: pycwr.io

.. py:function:: write_sab(prd, filename, **kwargs)
   :no-index:

   Write a volume in nondecreasing elevation order. The records contain no site coordinates. Retain the original station ID in the filename.

.. py:currentmodule:: pycwr.io.SABWrite

.. py:function:: write_sab(prd, filename, *, radar_type=None, field_names=None, velocity_resolution=None, vcp_number=None, overwrite=False, compression=None, compresslevel=9)
   :no-index:

   Set ``radar_type`` to ``"SA"``, ``"SB"``, ``"SAB"`` or ``"CB"``, or use ``None`` for the recorded SAB family. ``velocity_resolution`` is 0.5 or 1 m/s. The default uses the recorded value or 0.5 m/s if unknown. Spectrum width uses 0.5 m/s. ``vcp_number`` is the integer volume coverage pattern, defaulting to the recorded number or zero.

Choose ``dBZ``, the pair ``V`` and ``W``, or all three. ``None`` checks every available field, so select a subset if other moments are present. SA/SB uses 1,000 m reflectivity and 250 m Doppler gates. CB uses 500 m and 125 m. Gate spacings, counts and values must fit the target layout. Unflagged NaN becomes code 0 and explicit range folding becomes code 1. WSR-98D flags 2 and 4 cannot be stored in SAB.

Compressed round trip
^^^^^^^^^^^^^^^^^^^^^

:download:`Download exchange_files.py </examples/api/exchange_files.py>`

.. literalinclude:: /examples/api/exchange_files.py
   :language: python

The ZG170 and Nanjing files yield five and nine sweeps respectively. The script compares native gate coordinates and values for ``dBZ``, ``V`` and ``W`` on each sweep. It does not compare every header item or flag.

NEXRAD Level II
---------------

.. py:currentmodule:: pycwr.io

.. py:function:: write_nexrad_level2_msg31(prd, filename, **kwargs)
                 write_nexrad_level2_msg1(prd, filename, **kwargs)
   :no-index:

   MSG31 archives start with ``AR2V`` and MSG1 archives with ``ARCHIVE2``. PyCWR supports detection with :doc:`radar_format <io>` and export only. Use Py-ART’s ``read_nexrad_archive`` to read the files back. ``icao`` is a four-character ASCII identifier. The placeholder ``PYCW`` does not imply an assigned station code. Neither writer applies bzip2 compression.

.. py:currentmodule:: pycwr.io.NEXRADLevel2File

.. py:function:: write_nexrad_level2_msg31(prd, filename, field_names=None, strict=True, overwrite=False, icao=None)
   :no-index:

   MSG31 requires valid site coordinates. Write an available subset of ``dBZ``, ``V``, ``W``, ``ZDR``, ``PhiDP`` and ``CC``, each with its own gate parameters.

.. py:function:: write_nexrad_level2_msg1(prd, filename, field_names=None, strict=True, overwrite=False, icao=None)
   :no-index:

   MSG1 requires ``dBZ``, ``V`` and ``W``, with a shared Doppler range grid. The three moments share 2,312 bytes. Excess gates are truncated and out-of-range values are clipped to the 8-bit encoding. No site coordinates are stored. Inspect export warnings.

:download:`Download exchange_nexrad.py </examples/api/exchange_nexrad.py>`

.. literalinclude:: /examples/api/exchange_nexrad.py
   :language: python

Py-ART reads nine sweeps and 3,313 rays from both Nanjing archives. Readers may map moments with different gate spacings to a common grid. Matching shapes alone cannot establish equality of the observations. The following script uses the equivalent PRD methods.

:download:`Download exchange_methods.py </examples/api/exchange_methods.py>`

Py-ART and xradar
-----------------

.. py:currentmodule:: pycwr.core.interop

The conversion functions take a ``prd`` volume. Use ``field_names`` for one name or a sequence. ``range_mode`` selects ``"aligned"`` or ``"native"``. By default the choice depends on the requested fields, with native range preferred for an explicit reflectivity-only selection of ``dBZ`` or ``Zc``. Set the mode explicitly for mixed moments.

A Py-ART Radar has one range axis for the entire volume. xradar permits different axes across sweeps and shares a single axis across fields within a sweep. Frequency is converted to Hz.

The conversion computes common gate centres in double precision and stores the axis as ``float32`` only when every centre is exactly representable. Fractional gate spacing such as 250.1 m can therefore yield a ``float64`` axis. Native gates are matched by centre with an absolute tolerance of 10⁻⁶ m. Unobserved positions remain missing. If gate centres cannot share a grid, conversion raises ``ValueError``. Choose ``"aligned"`` or export compatible grids separately.

.. py:function:: resolve_pyart_radar_class(use_external=None, strict=False)
   :no-index:

   Return a pair consisting of the Radar class and a Boolean indicating whether it comes from Py-ART. ``use_external=False`` selects the bundled class. ``None`` prefers Py-ART if installed. ``use_external=True`` with ``strict=True`` raises ``ImportError`` if Py-ART is unavailable.

.. py:function:: clone_radar_to_class(radar, radar_class)
   :no-index:

   Convert a Radar-like ``radar`` to ``radar_class``. Return the original object if it is already an instance of that class. Otherwise construct a new instance from deep-copied parameters.

.. py:function:: build_radar_from_prd(prd, range_mode=None, field_names=None, radar_class=None, template_radar=None)
   :no-index:

   Construct a Radar of the specified ``radar_class``, defaulting to the bundled implementation. Supply a ``template_radar`` for optional metadata including instrument parameters. Field values are masked arrays indexed by ray across the volume and gate on the common grid.

.. py:function:: export_pyart_radar(prd, existing_radar=None, range_mode=None, field_names=None, use_external=None, strict=False)
   :no-index:

   Return a Radar using the class selection described above. An optional matching ``existing_radar`` may be reused or converted for aligned export without field selection. Otherwise it serves as a template.

.. py:function:: build_xradar_sweep_datasets(prd, range_mode=None, field_names=None)
   :no-index:

   Return an ``OrderedDict`` keyed by group names such as ``sweep_0``, with one ``xarray.Dataset`` per sweep. Moments have ``time`` and ``range`` dimensions and use NaN for missing gates. ``dBZ``, ``V``, ``W`` and ``CC`` map to ``DBZ``, ``VR``, ``WRADH`` and ``RHOHV`` respectively.

.. py:function:: export_xradar_tree(prd, range_mode=None, field_names=None, strict=True)
   :no-index:

   Return a DataTree with a root group and one child per sweep. Without a DataTree implementation, ``strict=True`` raises ``ImportError`` and ``False`` returns the ordered sweep mapping.

Check exported moments
^^^^^^^^^^^^^^^^^^^^^^

:download:`Download exchange_objects.py </examples/api/exchange_objects.py>`

.. literalinclude:: /examples/api/exchange_objects.py
   :language: python

The ZG170 Radar has 1,815 rays and 973 gates. First-sweep ``DBZ`` has shape ``(363, 973)`` in both the sweep mapping and the tree. All five sweeps share one range axis. Gate centres, reflectivity, radial velocity and missing positions match the input in every sweep. See also :doc:`../save_data` and :doc:`io`.
