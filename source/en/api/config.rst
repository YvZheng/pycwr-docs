Configuration and field metadata
================================

Look up PRD fields in ``default_config`` and station identifiers in ``location_config``. The :doc:`bundled Radar class <compat>` uses a separate set of names, display limits and metadata in ``pyart_config``. Check units on the observations and arrays before using any default.

Stations and boundaries
-----------------------

.. py:currentmodule:: pycwr.configure.location_config

.. py:data:: Radar_info_Path
             CN_shp_path
   :no-index:

   Strings containing the installed paths to the packaged station JSON file and provincial boundary shapefile.

.. py:data:: radar_info
   :no-index:

   A ``pandas.DataFrame`` indexed by numeric station ID. ``Longitude`` and ``Latitude`` are in degrees, ``Elevation`` is altitude in metres and ``Frequency`` is in GHz. Check the observation date and site history. The packaged list can be incomplete. For lookup by filename see :doc:`io`.

.. py:function:: get_cn_shp_info()
   :no-index:

   Return a cached ``cartopy.io.shapereader.Reader`` with no arguments. Missing Cartopy raises ``ImportError``. The compatibility attribute ``CN_shp_info`` accesses the same object. Use these boundaries for orientation.

Interpolation and mosaic settings
---------------------------------

.. py:currentmodule:: pycwr.configure.config

.. py:data:: cfg
   :no-index:

   An ``EasyDict`` instance. The minimum radius of influence ``cfg.interp.mroi`` defaults to 500 m. The radius growth coefficient ``cfg.interp.coeff`` defaults to 50. The :doc:`network settings <network>` in ``cfg.network`` include ``max_range_km`` (460 km) and ``time_tolerance_minutes`` (10 min). Specify the actual input directories, domain and levels before mosaicking.

PRD fields and display settings
-------------------------------

.. py:currentmodule:: pycwr.configure.default_config

.. py:data:: CINRAD_field_mapping
             DEFAULT_METADATA
   :no-index:

   Two dictionaries mapping short keys to metadata names and metadata names to attributes such as units and standard names. Look up ``CINRAD_field_mapping["dBZ"]`` to obtain ``"reflectivity"`` before consulting the second dictionary.

.. py:data:: FILL_VALUE
   :no-index:

   Default floating-point fill value of −9999.0. Decoded missing observations generally use NaN or masks. When reading a stored variable check its own ``_FillValue``.

.. py:data:: CINRAD_COLORMAP
             CINRAD_field_bins
             CINRAD_field_normvar
   :no-index:

   Plotting dictionaries keyed by metadata name. They contain the colormap name, number of bins and display limits in the units of the field. A value of ``-1`` requests limits from finite values. Scientific palettes and special handling of velocity can override these settings. See :doc:`draw` for the active levels.

.. py:data:: HYDROMETEOR_CLASS_NAMES_ZH
             HYDROMETEOR_CLASS_SHORT_LABELS_ZH
             HYDROMETEOR_CLASS_COLORS
   :no-index:

   Three tuples indexed in hydrometeor class order 1–10. They contain Chinese names, numbered labels and hexadecimal colours. Use index ``k - 1`` for class ``k``. Several categories share colours, so distinguish classes using their numeric codes. See :doc:`retrieve`.

Check Nanjing station metadata
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Run in the directory containing the :doc:`Nanjing file <../gallery>`. This example requires Cartopy. See :doc:`../installation`.

:download:`Download config.py </examples/api/config.py>`

.. literalinclude:: /examples/api/config.py
   :language: python

Station 9250 is listed as ``NanJing``, 118.7° E, 32.19° N at 138.8 m above sea level. The SAB reader queries the same table, so this agreement verifies the lookup only.

Radar field mappings
--------------------

.. py:currentmodule:: pycwr.configure.pyart_config

.. py:function:: load_config(filename=None)
   :no-index:

   Load settings for this process and return ``None``. Pass a trusted Python configuration path as ``filename`` or omit it to restore the bundled defaults. On first import the module checks ``PYART_CONFIG`` and falls back to the defaults with a warning on failure. Loading a configuration executes its Python code.

The required definitions are ``DEFAULT_METADATA``, ``FILE_SPECIFIC_METADATA``, ``FIELD_MAPPINGS``, ``FILL_VALUE``, ``DEFAULT_FIELD_NAMES``, ``DEFAULT_FIELD_COLORMAP`` and ``DEFAULT_FIELD_LIMITS``. See the bundled ``pyart_default_config.py`` for their structure.

.. py:function:: get_metadata(p)
   :no-index:

   Look up the string key ``p`` and return a shallow copy of its metadata dictionary, or an empty dictionary for an unknown key.

.. py:function:: get_fillvalue()
   :no-index:

   Return the active fill value, −9999.0 by default.

.. py:function:: get_field_name(field)
   :no-index:

   Map a configuration identifier ``field``, such as ``"reflectivity"``, to a field name string. Unknown keys raise ``KeyError``.

.. py:function:: get_field_mapping(filetype)
   :no-index:

   Pass a file type string such as ``"nexrad_archive"``. Return a shallow copy of the file-to-field mapping dictionary. Unknown types raise ``KeyError``. A mapping does not establish support for that format in ``read_auto``.

.. py:function:: get_field_colormap(field)
   :no-index:

   Return the colormap name for the string ``field``. For an unmapped field use Matplotlib’s ``image.cmap``. A returned name does not guarantee local registration.

.. py:function:: get_field_limits(field, container=None, selection=0)
   :no-index:

   Return a lower and upper display limit in the units of the given ``field`` string. Unknown fields return ``(None, None)``. Dynamic limits use the optional ``container`` object and zero-based sweep index ``selection``.

.. py:class:: FileMetadata(filetype, field_names=None, additional_metadata=None, file_field_names=False, exclude_fields=None, include_fields=None)
   :no-index:

   Create a metadata lookup for a ``filetype`` string. The optional ``field_names`` maps file keys to target names. Set ``file_field_names=True`` to keep the original keys regardless of mapping. The optional ``additional_metadata`` maps parameter names to attribute dictionaries. The sequences ``exclude_fields`` and ``include_fields`` apply to mapped names, with exclusions first.

.. py:method:: FileMetadata.get_field_name(file_field_name)
   :no-index:

   Translate ``file_field_name``. Return ``None`` for unmapped, excluded or unselected keys. Without a mapping, filter on the original names.

.. py:method:: FileMetadata.get_metadata(p)
   :no-index:

   Look up string ``p`` in additional, file-specific and default metadata, in that order. Return a shallow copy of the first matching dictionary or an empty one. Calling the instance as ``meta(p)`` is equivalent.

.. py:currentmodule:: pycwr.configure.pyart_default_config

.. py:function:: velocity_limit(container=None, selection=0)
                 spectrum_width_limit(container=None, selection=0)
   :no-index:

   Use a Radar-like ``container`` with ``get_nyquist_vel``. For the integer sweep index ``selection``, let ``v`` be the first ray’s Nyquist velocity in m/s. Return ``(-v, v)`` or ``(0, v)`` respectively. Invalid indices select sweep zero. The fallback of 30 m/s when lookup fails is for display only. Do not use it for dealiasing.

Check velocity limits
^^^^^^^^^^^^^^^^^^^^^

Run in a separate process to avoid resetting an interactive session’s configuration. Use the :doc:`ZG170 sample <../quickstart>`.

:download:`Download config_metadata.py </examples/api/config_metadata.py>`

.. literalinclude:: /examples/api/config_metadata.py
   :language: python

For sweep zero of ZG170 the bundled Radar configuration gives limits of approximately −31.59 to 31.59 m/s for velocity and 0 to 31.59 m/s for spectrum width.

Lazy variables
---------------

.. py:currentmodule:: pycwr.configure.pyart_lazydict

.. py:class:: LazyLoadDict(dic)
   :no-index:

   Create a mutable mapping with deferred values from a dictionary ``dic``. It retains the original dictionary by reference. The bundled Radar uses this class for gate coordinates.

.. py:method:: LazyLoadDict.set_lazy(key, value_callable)
   :no-index:

   Register a zero-argument ``value_callable`` under a hashable ``key``. This removes any previous value and returns ``None``. The first access computes and caches the result.

.. py:method:: LazyLoadDict.copy()
   :no-index:

   Return a new mapping with a shallow copy of stored entries and deferred callables. Copying does not evaluate deferred entries.

.. py:method:: LazyLoadDict.has_key(key)
   :no-index:

   Return a boolean indicating whether ``key`` is present. Like ``key in field``, this can trigger computation. To list keys without evaluating them, use ``list(field)``.

:download:`Download config_lazy.py </examples/api/config_lazy.py>`

.. literalinclude:: /examples/api/config_lazy.py
   :language: python

Using the same ZG170 volume, the script reads ``dBZ`` only when accessing ``field["data"]``. The resulting first sweep has shape ``(363, 973)``.

Field names, encodings and algorithms
---------------------------------------------

.. py:currentmodule:: pycwr.core.NRadar

.. py:attribute:: PRD.FIELD_ALIASES
   :no-index:

   Map field names to candidate tuples. A request for ``"dBZ"`` prefers the original reflectivity, then ``"Zc"``. Check the field actually returned on each sweep in :doc:`prd`.

.. py:currentmodule:: pycwr.core.interop

.. py:data:: XRADAR_FIELD_MAPPING
   :no-index:

   Map PyCWR fields to xradar names on export. For example, ``dBZ`` becomes ``DBZ``. See :doc:`exchange`.

.. py:currentmodule:: pycwr.io.util

.. py:data:: DEFAULT_MAX_READ_BYTES
   :no-index:

   Default byte budget for bounded reads. The default is 256 MiB. Set ``PYCWR_MAX_READ_BYTES`` before import to change it. Readers also enforce format-specific limits, as in :doc:`../cases/xad`.

.. py:currentmodule:: pycwr.io.WSR98DFile

.. py:data:: WSR98D_WRITE_FIELD_SPECS
   :no-index:

   Ordered export table for WSR-98D moment IDs, scales, offsets and bytes per gate. On input use the recorded moment header.

.. py:currentmodule:: pycwr.io.NEXRADLevel2File

.. py:data:: NEXRAD_MSG1_FIELD_SPECS
   :no-index:

   Ordered NEXRAD Level II Message 1 export table of scales and offsets by field.

.. py:currentmodule:: pycwr.io.NEXRADLevel2File

.. py:data:: NEXRAD_MSG31_FIELD_SPECS
   :no-index:

   Ordered NEXRAD Level II Message 31 export table of scales and offsets by field. Includes moment names and word lengths in bits.

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SABProtocol

.. py:data:: GATE_LIMITS
   :no-index:

   Maximum reflectivity and Doppler gate counts for 2,432- and 4,132-byte records, respectively (460, 920) and (800, 1600). Check the header for 3,132-byte records.

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SABProtocol

.. py:data:: dtype_sab
   :no-index:

   Shared layout object for :doc:`SAB records <readers/sab>`. Readers use it for offsets and data types.

.. py:currentmodule:: pycwr.io.BaseDataProtocol.CCProtocol

.. py:data:: dtype_cc
   :no-index:

   Shared layout object for :doc:`CC records <readers/cc>`. Readers use it for offsets and data types.

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SCProtocol

.. py:data:: dtype_sc
   :no-index:

   Shared layout object for :doc:`SC/CD records <readers/sc>`. Readers use it for offsets and data types.

.. py:currentmodule:: pycwr.io.BaseDataProtocol.WSR98DProtocol

.. py:data:: dtype_98D
   :no-index:

   Shared layout object for :doc:`WSR-98D records <readers/wsr98d>`. Readers use it for offsets and data types.

.. py:currentmodule:: pycwr.io.BaseDataProtocol.PAProtocol

.. py:data:: dtype_PA
   :no-index:

   Shared layout object for :doc:`PA records <readers/pa>`. Readers use it for offsets and data types.

.. py:currentmodule:: pycwr.qc.attenuation

.. py:data:: KDP_ATTENUATION_COEFFICIENTS
   :no-index:

   Band-specific coefficients ``gamma`` and ``beta`` for attenuation and differential attenuation estimated from specific differential phase (dB/°). See :doc:`qc_interp`.

.. py:currentmodule:: pycwr.retrieve.HID

.. py:data:: DEFAULT_WEIGHTS
   :no-index:

   Default dimensionless relative weights by input field for hydrometeor classification.

.. py:currentmodule:: pycwr.retrieve.HID

.. py:data:: HYDROMETEOR_CLASS_MEANINGS
   :no-index:

   Space-separated English identifiers for classes 1 through 10 in :doc:`retrieve`.

.. py:currentmodule:: pycwr.core.RadarProduct

.. py:data:: PRODUCT_REFERENCE_NOTES
   :no-index:

   Bibliographic lists keyed by ``VIL``, ``ET`` and ``MOSAIC``. For assumptions see :doc:`grid` and :doc:`network`.

.. py:currentmodule:: pycwr.draw.SingleRadarPlotMap

.. py:data:: DEFAULT_MAP_CRS
   :no-index:

   Cartopy ``PlateCarree`` coordinate system for the legacy map interface. See :doc:`display` for the distinction between a data CRS and display projection.

.. py:currentmodule:: pycwr.configure.location_config

.. py:data:: CN_shp_info
   :no-index:

   Lazy provincial boundary reader, also available from ``get_cn_shp_info()``.

Use the ZG170 file from :doc:`../quickstart`. :download:`tables.py </examples/api/tables.py>`

.. literalinclude:: /examples/api/tables.py
   :language: python
