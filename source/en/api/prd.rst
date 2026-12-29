The PRD volume
===============

.. py:currentmodule:: pycwr.core.NRadar

A ``pycwr.core.NRadar.PRD`` stores observations, coordinates and products for one radar volume. Usually :doc:`read_auto <io>` constructs it. Sweep indices start at zero and may change when split sweeps are paired.

Get the ZG170 standard-format volume from the :doc:`quickstart <../quickstart>` and the Z9250 SAB file from the :doc:`Nanjing case <../gallery>`. Keep the original names and run the scripts in that directory.

Attributes and scan metadata
----------------------------

.. py:attribute:: PRD.scan_info
   :no-index:

   An ``xarray.Dataset`` of site location, frequency (GHz), scan mode, start and end times and sweep parameters. ``fixed_angle`` is PPI elevation or RHI azimuth (°). ``nyquist_velocity`` is in m/s and ``unambiguous_range`` in m. ``beam_width`` is estimated as 360° divided by the ray count and is not a measured antenna beamwidth.

   Interpret ``unambiguous_range`` according to the source record. SAB stores the unambiguous range in ``URange``. WSR-98D and PA store the maximum detection range for the first pulse repetition frequency in ``MaximumRange``. SC/CD and CC report a measurement limit for each sweep. ZG170 reports 73,000 m for its first sweep, while the last gate centre is at 72,975 m. Use the field's ``range`` coordinate to locate the samples.

.. py:attribute:: PRD.fields
   :no-index:

   List of ``xarray.Dataset`` objects, one per sweep. Moments share an aligned grid, normally with dimensions ``time`` and ``range``. Slant range, eastward ``x``, northward ``y`` and altitude ``z`` are in metres. ``spot_blank``, when present, flags blanking per ray.

   Default attributes for ``dBT``, ``dBZ``, ``CC``, ``ZDR``, ``ZDRc``, ``KDP`` and ``KDPc`` omit ``valid_min`` and ``valid_max``. This prevents NetCDF readers from automatically masking observations or QC results outside nominal ranges. Assess their quality separately.

.. py:attribute:: PRD.extended_fields
   :no-index:

   Dictionary keyed by field and sweep for observations and coordinates on additional native grids. Use ``get_native_sweep_field`` to access them.

.. py:attribute:: PRD.sitename
   :no-index:

   Station name (str). A name alone does not establish the validity of site coordinates.

.. py:attribute:: PRD.nsweeps
                  PRD.nrays
   :no-index:

   Integers giving the number of sweeps and the total number of rays respectively.

.. py:attribute:: PRD.effective_earth_radius
   :no-index:

   Effective Earth radius used in beam geometry (float, m).

.. py:attribute:: PRD.metadata
   :no-index:

   Dictionary describing the volume, site and source format. Keys vary with the input file.

.. py:attribute:: PRD.product
   :no-index:

   An initially empty ``xarray.Dataset`` for composite reflectivity, constant-altitude products and wind fields.

.. py:attribute:: PRD.PyartRadar
   :no-index:

   Optional Radar object or ``None``, used for caching or export metadata. Call ``to_pyart_radar`` to select fields and range mode.

.. py:method:: PRD.summary()
   :no-index:

   Return a cached dictionary including ``site``, ``scan_type``, ``fields`` and ``sweeps``. Editing the summary does not change the observations.

.. py:method:: PRD.sweep_summary()
   :no-index:

   Return a list of dictionaries containing fixed angles, ray counts, field selections and last gate-centre ranges in metres for aligned and native data.

.. py:method:: PRD.available_fields(sweep=None, range_mode=None)
   :no-index:

   Return a list of field names for integer ``sweep`` or their union across sweeps if omitted. ``range_mode`` defaults to the aligned grid. ``"native"`` also inspects native storage. A field may contain only missing values.

Range grids and flags
---------------------

Pass an integer ``sweep`` and the actual string key as ``field_name``. Use the same range mode and ordering for values and flags. Compare moments gate by gate only after selecting ``range_mode="aligned"`` and verifying the axes.

.. py:classmethod:: PRD.field_alias_candidates(field_name)
   :no-index:

   Class method. Return a tuple of candidate keys in priority order for a field or metadata name. For example, ``"Zc"`` gives ``("Zc", "dBZ")`` and ``"reflectivity"`` gives ``("reflectivity", "dBZ", "Zc")``.

.. py:method:: PRD.resolve_field_name(field_name, sweep=None, range_mode=None, required=True)
   :no-index:

   Return the first available candidate name for a sweep or volume. If absent, raise ``KeyError`` by default or return ``None`` when ``required=False``. Raw and corrected fields may substitute for each other. If the choice matters, check the returned key before passing it to ``get_sweep_field``.

.. py:method:: PRD.get_sweep_field(sweep, field_name, range_mode=None, sort_by_azimuth=False)
   :no-index:

   Return a 2-D ``xarray.DataArray`` indexed by ray and gate. ``range_mode=None`` prefers native gates for ``dBZ`` and ``Zc``, and aligned gates otherwise. ``sort_by_azimuth=True`` orders rays by increasing azimuth. Missing values are NaN. An unknown key raises ``KeyError``.

.. py:method:: PRD.get_native_sweep_field(sweep, field_name)
   :no-index:

   Return a 2-D ``xarray.DataArray`` on native gates, falling back to ``fields[sweep][field_name]`` when no additional grid was stored.

.. py:method:: PRD.has_extended_field(sweep, field_name)
   :no-index:

   Return ``True`` for a separately stored native grid, ``False`` otherwise.

.. py:method:: PRD.get_vol_data(field_name='dBZ', fillvalue=-999.0, range_mode=None, max_range_km=None)
   :no-index:

   Sort ``field_name`` by fixed angle and azimuth, update ``vol`` and return ``None``. ``fillvalue`` replaces NaN. ``max_range_km`` limits slant range in kilometres. The first gate is retained even if its centre lies beyond this limit.

.. py:attribute:: PRD.vol
   :no-index:

   Tuple last built by ``get_vol_data``, or ``None`` before construction. It contains per-sweep azimuths and slant ranges, fixed angles, per-sweep matrices, station altitude (m), longitude (°) and latitude (°), in that order.

:download:`Download prd_fields.py </examples/api/prd_fields.py>`

.. literalinclude:: /examples/api/prd_fields.py
   :language: python

The native Nanjing reflectivity sweep has 460 gates spaced at 1 km, reaching 460 km. The aligned Doppler grid has 920 gates spaced at 250 m, reaching only 230 km. Resampling increases the gate count without adding independent measurements.

Identify gate status
^^^^^^^^^^^^^^^^^^^^

.. py:attribute:: PRD.gate_flags
                  PRD.below_threshold
                  PRD.range_folded
   :no-index:

   ``gate_flags`` stores packed bits by code, field and sweep. The two properties expose code 0 and 1 dictionaries, empty if unavailable. Use the methods below for Boolean gate arrays.

.. py:method:: PRD.get_gate_mask(sweep, field_name, code, range_mode=None, sort_by_azimuth=False)
   :no-index:

   Return a Boolean ``numpy.ndarray`` matching ``get_sweep_field`` in shape and order. Integer ``code`` accepts 0 (below threshold), 1 (range folded), 2 (not scanned) or 4 (reserved). The last two require corresponding source records. Missing flags give all ``False``. Neither generic NaN nor padding identifies a gate code.

.. py:method:: PRD.get_below_threshold(sweep, field_name, range_mode=None, sort_by_azimuth=False)
               PRD.get_range_folded(sweep, field_name, range_mode=None, sort_by_azimuth=False)
   :no-index:

   Equivalent to requesting codes 0 and 1 respectively. Range folding is distinct from Doppler velocity aliasing.

.. py:method:: PRD.ordered_az(inplace=False)
   :no-index:

   Apply a stable azimuth sort. Return an aligned ``AzimuthSortedPRD`` view by default. ``inplace=True`` modifies the current object and returns ``None``.

.. py:class:: AzimuthSortedPRD(scan_info=None, fields=None, product=None, effective_earth_radius=None, *, metadata=None, gate_flags=None)
   :no-index:

   Return type of ``ordered_az``, also available as ``PRD_AZ``. Arguments correspond to attributes below. Direct construction does not sort the input. Use the PRD method to keep observations and flags in the same order.

.. py:attribute:: AzimuthSortedPRD.fields
                  AzimuthSortedPRD.scan_info
                  AzimuthSortedPRD.product
   :no-index:

   List of sorted sweep datasets, scan metadata dataset and product dataset respectively. The view returned by ``ordered_az()`` starts with no products.

.. py:attribute:: AzimuthSortedPRD.metadata
                  AzimuthSortedPRD.effective_earth_radius
                  AzimuthSortedPRD.gate_flags
   :no-index:

   Metadata dictionary, effective Earth radius (m) and dictionary of packed flags on the sorted aligned grid.

.. py:method:: AzimuthSortedPRD.get_gate_mask(sweep, field_name, code, range_mode=None, sort_by_azimuth=False)
               AzimuthSortedPRD.get_below_threshold(sweep, field_name, range_mode=None, sort_by_azimuth=False)
               AzimuthSortedPRD.get_range_folded(sweep, field_name, range_mode=None, sort_by_azimuth=False)
   :no-index:

   Arguments and output shapes follow the PRD mask methods. This view only contains sorted aligned data. ``range_mode`` and ``sort_by_azimuth`` do not change the grid or reorder rays.

:download:`Download prd_flags.py </examples/api/prd_flags.py>`

.. literalinclude:: /examples/api/prd_flags.py
   :language: python

Products and exchange
---------------------

``XRange`` and ``YRange`` are 1-D eastward and northward axes in metres relative to the radar. ``XLon`` and ``YLat`` are 1-D longitude and latitude axes in degrees. Pass one altitude above mean sea level as ``level_height`` or an increasing 1-D array as ``level_heights``, in metres. The eastward axis precedes the northward one. Height comes first for multilevel products.

The following reflectivity methods use the ``dBZ`` field, return ``None`` and update ``product``. The default native mode appends ``_native`` to variable names. ``range_mode="aligned"`` omits this suffix. Missing values are NaN except in flags.

Recomputing CR or CAPPI can change the coordinates and size of an axis used exclusively by that product. If another variable depends on the axis, changing its coordinates raises ``ValueError`` even when the length stays the same. For example, ``CR`` and ``CR_native`` in one volume must use the same horizontal grid.

.. py:method:: PRD.add_product_CR_xy(XRange, YRange, range_mode=None)
               PRD.add_product_CR_lonlat(XLon, YLat, range_mode=None)
   :no-index:

   Interpolate sweeps onto a common horizontal grid and take the largest valid value at each point. The 2-D composite ``CR`` or ``CR_geo`` is in dBZ. Maxima may occur at different heights across the grid.

.. py:method:: PRD.add_product_CAPPI_xy(XRange, YRange, level_height, range_mode=None)
               PRD.add_product_CAPPI_lonlat(XLon, YLat, level_height, range_mode=None)
               PRD.add_product_CAPPI_3d_xy(XRange, YRange, level_heights, range_mode=None)
   :no-index:

   Interpolate to a specified altitude for a 2-D ``CAPPI_2000`` or ``CAPPI_geo_2000`` at 2,000 m, or to a sequence for ``CAPPI_3D`` (dBZ). Single-level names use integer metres, so heights within the same integer metre cannot distinguish products.

.. py:method:: PRD.add_product_VIL_xy(XRange, YRange, level_heights, range_mode=None, blind_method='mask', min_dbz=18.0, max_dbz_cap=56.0)
               PRD.add_product_VIL_lonlat(XLon, YLat, level_heights, range_mode=None, blind_method='mask', min_dbz=18.0, max_dbz_cap=56.0)
   :no-index:

   Store 2-D vertically integrated liquid water ``VIL`` or ``VIL_geo`` (kg/m²). On the specified altitude levels, reject values below ``min_dbz`` and cap at ``max_dbz_cap`` (both dBZ). Convert radar reflectivity factor to equivalent liquid water content and integrate by the trapezoidal rule. Missing and subthreshold levels contribute zero. A column without qualifying gates, or a single supplied level, yields NaN. Ice and unsampled layers affect interpretation.

.. py:method:: PRD.add_product_ET_xy(XRange, YRange, level_heights, range_mode=None, blind_method='mask', threshold_dbz=18.0)
               PRD.add_product_ET_lonlat(XLon, YLat, level_heights, range_mode=None, blind_method='mask', threshold_dbz=18.0)
   :no-index:

   Store 2-D echo-top altitude ``ET`` or ``ET_geo`` (m). Interpolate between the highest level reaching ``threshold_dbz`` in dBZ and the immediately overlying lower value. Do not interpolate across missing levels. ``ET_TOPPED`` or ``ET_TOPPED_geo`` equals 1 if the highest sampled level reaches threshold, so the reported height is a lower bound.

For VIL and ET, ``blind_method`` defaults to ``"mask"``. Alternatives ``"nearest_gate"``, ``"lowest_sweep"``, ``"hybrid"`` and ``"nearest_valid"`` use neighbouring gates or sweeps under different conditions. Assess extrapolation into the cone of silence or below the lowest beam separately. See Greene and Clark (1972, *Monthly Weather Review*, 100, 548–552) and `Lakshmanan et al. (2013) <https://doi.org/10.1175/WAF-D-12-00084.1>`_.

.. py:function:: grid_3d_network_xy(radars, XRange, YRange, level_heights, field_name='dBZ', fillvalue=-999.0, lon_0=None, lat_0=None, range_mode=None)
   :no-index:

   Pass a nonempty list of PRD volumes as ``radars``. Interpolate onto a common azimuthal equidistant grid and take the maximum at each point. Return an ``xarray.Dataset`` with ``network_3d`` dimensions ``(z, x, y)``. The origin ``lon_0``, ``lat_0`` defaults to mean station longitude and latitude (°). The internal sentinel ``fillvalue`` becomes NaN. Select time-matched inputs beforehand. Output units are fixed to dBZ. Use this method for radar reflectivity factor, never for a maximum of radial velocities measured from different sites.

:download:`Download prd_products.py </examples/api/prd_products.py>`

.. literalinclude:: /examples/api/prd_products.py
   :language: python

The 23-level Nanjing ``CAPPI_3D_native`` has shape ``(23, 61, 51)``. The final call checks grid conventions with one site. It does not test temporal or spatial agreement among stations. See :doc:`../interp` for network processing.

Vertical sections and RHI
-------------------------

.. py:method:: PRD.extract_section(start, end, field_name='dBZ', point_units='km', interpolation='linear', range_mode=None, sample_spacing=None)
   :no-index:

   Sample a line through a PPI volume. Supply distinct east and north coordinate pairs ``start`` and ``end`` in ``point_units``, either ``"km"`` or ``"m"``. ``sample_spacing`` is always positive metres and defaults to the first gate interval on the first sweep. Continuous fields require ``interpolation="linear"``. Classes and masks use nearest neighbours.

.. py:method:: PRD.extract_section_lonlat(start_lonlat, end_lonlat, field_name='dBZ', interpolation='linear', range_mode=None, sample_spacing=None)
   :no-index:

   Provide ``start_lonlat`` and ``end_lonlat`` as (longitude, latitude) pairs in degrees. The endpoints are projected to a radar-centred azimuthal equidistant plane before sampling a straight line. Spacing and interpolation follow ``extract_section``.

.. py:method:: PRD.extract_rhi(azimuth=None, field_name='dBZ', range_mode=None)
   :no-index:

   For PPI input, specify ``azimuth`` in degrees clockwise from true north to interpolate a vertical cut. For native RHI data, select the nearest observed azimuth. Omission or a tie favours the first applicable scan.

The three methods return an ``xarray.Dataset`` with dimensions ``(sweep, distance)`` for the selected field, ``x``, ``y``, ``z``, ``range`` and ``distance_ground``. Distances and altitudes are in metres. ``distance`` indexes the section and ``distance_ground`` gives ground distance from the site. ``source_sweep`` identifies the input sweep. Check ``gate_code`` where present.

Sections use the candidate field names. Derive plot titles and units from ``section.attrs["field_name"]`` and the corresponding variable attributes. For instance, requesting ``Zc`` in the Nanjing sample returns a section of ``dBZ`` because only that reflectivity field is available.

.. py:method:: PRD.get_RHI_data(az, field_name='dBZ', range_mode=None)
               PRD.get_vcs_data(start_point, end_point, field_name, range_mode=None)
   :no-index:

   Compatibility plotting methods. ``az`` is an azimuth (°). ``start_point`` and ``end_point`` use radar-relative coordinates in metres. Return three lists of horizontal distance grids (m), altitude grids (m) and field values. For cuts through PPI data, each sweep has values of shape ``(1, N)`` and edge grids of shape ``(2, N)``.

   The returned lists carry no field name. These methods accept a key and its matching metadata name, such as ``dBZ`` and ``reflectivity``. Asking for a corrected field when only the raw one exists, or the reverse, raises ``KeyError``.

:download:`Download prd_sections.py </examples/api/prd_sections.py>`

.. literalinclude:: /examples/api/prd_sections.py
   :language: python

The 120 km west–east section at Nanjing contains nine sweeps and 121 samples. The 45° cut is interpolated from PPI sweeps and is not a native RHI observation.

Polarimetric QC and hydrometeor classification
----------------------------------------------

``sweeps`` selects a sequence of sweep indices, or all sweeps with ``None``. ``inplace=False`` returns a processed copy of the PRD. ``True`` modifies and returns the original. Outputs use the aligned grid.

.. py:method:: PRD.apply_dualpol_qc(sweeps=None, inplace=False, band='C', use_existing_kdp=True, clear_air_mode='label', clear_air_max_ref=15.0, clear_air_max_rhohv=0.97, clear_air_max_phidp_texture=10.0, clear_air_max_snr=20.0)
   :no-index:

   Each sweep needs ``dBZ``, at least one of ``KDP`` and ``PhiDP``, and two or more gates. Choose ``band`` for the observed wavelength band. ``use_existing_kdp=True`` prefers measured specific differential phase. Otherwise differential phase is required. ``clear_air_mode`` accepts ``"label"``, ``"mask"`` or ``"ignore"``. The four upper bounds refer to logarithmic radar reflectivity factor (dBZ), correlation coefficient (dimensionless), differential phase texture (°) and signal-to-noise ratio (dB). See :doc:`qc_interp`.

.. py:method:: PRD.classify_hydrometeors(sweeps=None, inplace=False, **kwargs)
               PRD.add_hydrometeor_classification(sweeps=None, **kwargs)
   :no-index:

   Classify each gate, writing category IDs to ``HCL`` by default. The second method always updates the PRD in place and returns it. ``**kwargs`` forwards :doc:`classification options <retrieve>` such as ``band``, ``method``, ``profile_height`` (m) and ``profile_temperature`` (°C). Provide profile heights and temperatures together. Interpret phase cautiously without temperature constraints.

:download:`Download prd_qc.py </examples/api/prd_qc.py>`

.. literalinclude:: /examples/api/prd_qc.py
   :language: python

The ZG170 classification has shape ``(363, 973)``. The check compares the two calling conventions. It does not establish classification skill against independent observations.

Horizontal wind retrieval
-------------------------

By default ``field_name`` prefers ``Vc`` and falls back to ``V``. An explicit selection uses only the requested radial velocity field. Check velocity dealiasing and azimuth coverage first. ``range_mode`` defaults to ``"aligned"``. Use ``sweeps`` for one or more sweep indices. When omitted, VAD and wind profiles use all sweeps while gridded retrieval selects sweeps automatically. ``**kwargs`` forwards options such as ``max_range_km`` (km), sampling strides and fit thresholds to the :doc:`corresponding retrieval functions <wind>`.

.. py:method:: PRD.retrieve_vad(sweeps=None, field_name=None, range_mode='aligned', **kwargs)
   :no-index:

   Fit the azimuthal variation of radial velocity on each range ring. Return an ``xarray.Dataset`` indexed by ``(sweep, gate)``. The method assumes approximately uniform wind around each ring.

.. py:method:: PRD.retrieve_vvp(sweep, field_name=None, range_mode='aligned', **kwargs)
   :no-index:

   Fit local horizontal winds within windows on one integer ``sweep``. Return an ``xarray.Dataset`` indexed by ``(azimuth, range)``. Narrow azimuth sectors can make the fit ill-conditioned.

.. py:method:: PRD.retrieve_vwp(sweeps=None, field_name=None, range_mode='aligned', **kwargs)
               PRD.add_product_VWP(sweeps=None, field_name=None, range_mode='aligned', **kwargs)
   :no-index:

   Aggregate VAD estimates into a profile dataset indexed by ``height``. ``add_product_VWP`` also stores components, speed, direction, sample count and fit RMSE as ``VWP_*`` variables in ``product``. Interpolated bins with a zero count have no direct fit samples.

.. py:method:: PRD.retrieve_wind_volume_xy(XRange, YRange, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)
               PRD.retrieve_wind_volume_lonlat(XLon, YLat, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)
   :no-index:

   Reconstruct horizontal wind at several heights from local VVP fits. Return an ``xarray.Dataset`` with dimensions ``(z_wind, x_wind, y_wind)`` or ``(z_wind_geo, lon_wind, lat_wind)``. Axes follow the constant-altitude product conventions.

.. py:method:: PRD.add_product_WIND_VOLUME_xy(XRange, YRange, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)
               PRD.add_product_WIND_VOLUME_lonlat(XLon, YLat, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)
   :no-index:

   Return the corresponding wind dataset and store estimates and quality indicators in ``product`` under the prefixes ``WIND_VOLUME_`` and ``WIND_VOLUME_geo_`` respectively.

The ``u`` and ``v`` components are positive eastward and northward (m/s). ``wind_direction`` gives the meteorological direction from which the wind blows, clockwise from north (°). Inspect missing fits and quality indicators. Three-dimensional grids describe horizontal wind at different locations and heights and do not retrieve vertical velocity.

:download:`Download prd_wind.py </examples/api/prd_wind.py>`

.. literalinclude:: /examples/api/prd_wind.py
   :language: python

Both Nanjing wind grids contain four levels of 21 × 17 points. Count finite component estimates separately from the total grid size. See :doc:`../VR`.

Files and object conversion
---------------------------

See :doc:`exchange` for field selection, range grids, external library options and examples. Conversions may be cached. Set ``force_rebuild=True`` when exporting after changing fields.

.. py:method:: PRD.to_pyart_radar(range_mode=None, field_names=None, use_external=None, strict=False, force_rebuild=False)
               PRD.ToPyartRadar(**kwargs)
   :no-index:

   Return a Radar object on a common range axis. The compatibility name ``ToPyartRadar`` takes the same options by keyword. The :download:`compatibility example </examples/api/readers_legacy.py>` checks ray counts for Nanjing and ZG170.

.. py:method:: PRD.to_xradar_sweeps(range_mode=None, field_names=None, force_rebuild=False)
               PRD.to_xradar(range_mode=None, field_names=None, strict=True, force_rebuild=False)
   :no-index:

   Return an ordered mapping of sweep datasets or a grouped DataTree, respectively. With ``strict=False`` and no DataTree implementation, the second method falls back to the sweep mapping. Compare range axes and fields for ZG170 in Py-ART and xradar with :download:`exchange_objects.py </examples/api/exchange_objects.py>`.

.. py:method:: PRD.to_wsr98d(filename, **kwargs)
               PRD.to_sab(filename, **kwargs)
               PRD.to_nexrad_level2_msg31(filename, **kwargs)
               PRD.to_nexrad_level2_msg1(filename, **kwargs)
   :no-index:

   Pass a destination ``filename`` and the keyword options of the :doc:`corresponding writer <exchange>`. Return the absolute path as a string. Existing files are protected by default. Check the output by reading back :download:`WSR-98D and SAB </examples/api/exchange_files.py>` or :download:`NEXRAD Level II </examples/api/exchange_methods.py>`.

Construct a PRD from arrays
---------------------------

.. py:class:: PRD(fields, scan_type, time, range, azimuth, elevation, latitude, longitude, altitude, sweep_start_ray_index, sweep_end_ray_index, fixed_angle, bins_per_sweep, nyquist_velocity, frequency, unambiguous_range, nrays, nsweeps, sitename, pyart_radar=None, effective_earth_radius=None, extended_fields=None, metadata=None, gate_flags=None, spot_blank=None)
   :no-index:

   Use this constructor for decoded moment matrices and ray metadata. Check units, coordinate order and sweep boundaries before passing the arrays.

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - Parameter
     - Type and constraints
   * - ``fields``, ``range``
     - Mapping of names to matrices (all rays, maximum gate count), or a list of per-sweep mappings. Supply a 1-D gate-centre range vector in metres or a tuple of per-sweep vectors.
   * - ``time``, ``azimuth``, ``elevation``
     - 1-D arrays of datetimes, azimuths clockwise from true north (°) and elevations (°), one entry per ray.
   * - ``scan_type``, ``sitename``
     - Scan type string (e.g. ``"ppi"`` or ``"rhi"``) and station name string.
   * - ``latitude``, ``longitude``, ``altitude``
     - Station latitude (°), longitude (°) and altitude (m), as floats. ``frequency`` is in GHz.
   * - ``nrays``, ``nsweeps``
     - Integers counting all rays and sweeps. Sweep-level arrays have length ``nsweeps``.
   * - ``sweep_start_ray_index``, ``sweep_end_ray_index``
     - Arrays of zero-based integer indices for the first and last ray of each sweep. Both endpoints are inclusive.
   * - ``fixed_angle``, ``bins_per_sweep``
     - Fixed angle (°) and integer gate count for each sweep.
   * - ``nyquist_velocity``, ``unambiguous_range``
     - Nyquist velocity (m/s) and the range parameter in the source record (m) for each sweep. See ``scan_info`` above.
   * - ``pyart_radar``, ``effective_earth_radius``
     - Optional Radar object and effective Earth radius (m). See :doc:`io` for defaults.
   * - ``extended_fields``, ``metadata``, ``gate_flags``
     - Optional native grids, metadata and packed flag dictionaries. Use only if consistent with the new sweep and range indices.
   * - ``spot_blank``
     - Optional ray blanking indicators. Stored without changing the measured moments.

The following example constructs a one-sweep volume with ``dBZ`` on the aligned ZG170 grid. Format-specific metadata and original gate flags are omitted.

:download:`Download prd_construct.py </examples/api/prd_construct.py>`

.. literalinclude:: /examples/api/prd_construct.py
   :language: python
