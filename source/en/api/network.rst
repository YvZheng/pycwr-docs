Radar networks and spatial interpolation
================================================================================

.. py:currentmodule:: pycwr.interp

Combine observations at common altitudes in one projected coordinate system. Check station locations, acquisition times and moment definitions. Radial velocities measure scatterer motion along different beams. Combining them as reflectivity samples would mix distinct projections.

Select volumes by time
--------------------------------------------

.. py:function:: parse_radar_time_from_filename(path)
   :no-index:

   Extract a 14-digit timestamp from a filename (str or Path). Return a naive ``datetime`` or raise ``ValueError`` for a missing timestamp. File and header times can differ, as in :doc:`../cases/sc`.

.. py:function:: discover_radar_files(radar_dirs, pattern='*.bin*')
   :no-index:

   Pass a path sequence ``radar_dirs`` with one directory per site and a glob ``pattern``. Return a dictionary mapping directory names to sorted lists of paths. Duplicate directory names use full paths.

.. py:function:: select_radar_files(radar_dirs, target_time, tolerance_minutes=10, pattern='*.bin*')
   :no-index:

   Supply an ISO timestamp or datetime as ``target_time``. Naive times are treated as UTC. For each site choose the closest scan within ``tolerance_minutes`` minutes. Return a list of records with station ID, path, scan time and absolute difference in seconds. No match raises ``ValueError``.

.. py:function:: build_latlon_grid(lon_min, lon_max, lat_min, lat_max, lon_res_deg, lat_res_deg)
   :no-index:

   Supply longitude and latitude bounds and positive increments in degrees (floats). Return 1D longitude and latitude axes followed by two (nlat, nlon) coordinate grids.

.. py:function:: load_network_config(config_path, inplace=False)
   :no-index:

   Read a JSON, TOML (tomllib) or YAML (PyYAML) path. Return a dictionary, optionally taken from the ``network`` key. Setting ``inplace=True`` updates process-wide defaults.

Run in a separate directory with the ZG170 file from :doc:`../quickstart`. The time difference is zero. The output volume has shape (4, 51, 51), with 1,635 valid composite reflectivity cells. The script writes ``grid.json`` and ``mosaic.nc`` and checks the saved field.

:download:`Download network.py </examples/api/network.py>`

.. literalinclude:: /examples/api/network.py
   :language: python

Build a 3D mosaic
----------------------------------

.. py:function:: run_radar_network_3d(target_time, config_path=None, radar_dirs=None, lon_min=None, lon_max=None, lat_min=None, lat_max=None, lon_res_deg=None, lat_res_deg=None, level_heights=None, product_level_heights=None, field_names=None, output_products=None, output_path=None, time_tolerance_minutes=None, composite_method=None, influence_radius_m=None, fillvalue=None, effective_earth_radius=None, field_range_mode=None, max_range_km=None, parallel=None, max_workers=None, blind_method=None, use_qc=None, qc_method=None, qc_band=None, qc_use_existing_kdp=None, qc_fallback=None, qc_clear_air_mode=None, qc_clear_air_max_ref=None, qc_clear_air_max_rhohv=None, qc_clear_air_max_phidp_texture=None, qc_clear_air_max_snr=None, plot_overview=None, plot_style=None, plot_canvas_px=None, plot_height_levels=None, plot_output_dir=None, plot_format=None, plot_product_for_levels=None, coverage_policy=None, quality_weight_terms=None, range_decay_m=None, beam_radius_ref_m=None, vertical_gap_ref_deg=None, qc_weight_field=None, blockage_config=None, vil_min_dbz=None, vil_max_dbz_cap=None, et_threshold_dbz=None, pattern=None, lon_0=None, lat_0=None, *, plot=None, missing_color='white', under_color='white', reflectivity_mode='precipitation', transparent=None)
   :no-index:

   Return an ``xarray.Dataset`` with 3D fields on (z, lat, lon), 2D products on (lat, lon) and missing values as NaN. A value of ``None`` generally defers to the configuration file at ``config_path`` or to program defaults. Specify the complete grid and directories when supplying a file.

Before gridding, the routine reads latitude, longitude and altitude from WSR-98D, PA, CC (including ``CINRAD-CC-D``) and SC/CD headers. SAB lacks site coordinates, so the station ID in the filename is used for a table lookup. A failed lookup, a non-finite coordinate or a latitude or longitude outside its valid range raises ``ValueError``. File selection still uses the timestamp in the filename.

Grid and products
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``target_time``, ``radar_dirs``, ``pattern``, ``time_tolerance_minutes``
   As in ``select_radar_files``, with a default pattern of ``*.bin*`` and a 10 min tolerance. The configuration key for the pattern is ``file_pattern``.

``lon_min``, ``lon_max``, ``lat_min``, ``lat_max``, ``lon_res_deg``, ``lat_res_deg``
   As in ``build_latlon_grid``, with a default increment of 0.01°. The projection centre ``lon_0`` and ``lat_0`` (degrees) defaults to the mean of the station coordinates. ``effective_earth_radius`` is in metres.

``level_heights``, ``product_level_heights``
   1D sequences of output and product altitudes (m). With multiple output levels and no explicit product levels, the product grid uses a 500 m step over the output altitude range. The example has four output levels and 13 product levels.

``field_names``, ``field_range_mode``, ``max_range_km``, ``fillvalue``
   A field name or list, default ``dBZ``. Range mode accepts a string or field dictionary. The defaults are ``native`` for ``dBZ`` and ``aligned`` otherwise. The default 460 km limit cannot extend the observed coverage. The internal finite missing sentinel defaults to −999.

``output_products``, ``vil_min_dbz``, ``vil_max_dbz_cap``, ``et_threshold_dbz``
   CR, VIL and ET by default. Supply an empty list to disable them. CR takes the maximum station composite independently of the volume weights. The default VIL limits are 18 and 56 dBZ. ET uses 18 dBZ. See :doc:`grid`.

Compositing and quality control
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``composite_method``, ``influence_radius_m``, ``blind_method``, ``coverage_policy``
   Defaults are ``quality_weighted``, 300,000 m influence radius and ``hybrid`` handling of blind regions. Only ``observable_only`` is supported. Inspect ``coverage_count`` and ``blind_mask``.

``quality_weight_terms``, ``range_decay_m``, ``beam_radius_ref_m``, ``vertical_gap_ref_deg``
   Default terms are ``range``, ``beam``, ``vertical``, ``qc`` and ``blockage``. The first three reference scales are 230,000 m, 3,000 m and 0.5°. ``qc_weight_field`` defaults to ``QC_MASK``. ``blockage_config`` maps site IDs to scalar or 2D blockage weights.

``use_qc``, ``qc_method``, ``qc_band``, ``qc_use_existing_kdp``, ``qc_fallback``
   QC is off by default. Only ``dualpol`` is supported, defaulting to C band and preferring existing KDP. Specify the actual band. The default ``original`` fallback may retain uncorrected data if QC fails. Check the source field per site.

``qc_clear_air_mode``, ``qc_clear_air_max_ref``, ``qc_clear_air_max_rhohv``, ``qc_clear_air_max_phidp_texture``, ``qc_clear_air_max_snr``
   Defaults to ``label`` with upper limits of 15 dBZ, 0.97, 10° and 20 dB. See :doc:`qc_interp` for selection criteria.

Execution and output
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``parallel``, ``max_workers``, ``output_path``
   Parallel processing is enabled by default. Supply a positive integer to limit concurrency. An output path requests a NetCDF file.

``plot``, ``plot_overview``, ``plot_style``, ``plot_canvas_px``
   Use ``plot=False`` to disable all plots. By default an output path triggers plots when dependencies are available. ``plot_overview`` controls the coverage map only. Choose ``reference`` for CR (use 0.01° or finer, default 920 × 790 px) or ``simple``.

``plot_height_levels``, ``plot_output_dir``, ``plot_format``, ``plot_product_for_levels``
   Set a sequence of plot altitudes (m), directory, format (default PNG) and product (default CAPPI). For ``missing_color``, ``under_color``, ``reflectivity_mode`` and ``transparent`` see :doc:`draw`.

.. py:function:: radar_network_3d_to_netcdf(dataset, output_path)
   :no-index:

   Write the network Dataset to ``output_path`` and return the output path as a string.

Multisite weights
----------------------------------

.. py:function:: compose_network_volume(radar_volumes, radar_sites_xy, grid_x, grid_y, fillvalue=-999.0, method='exp_weighted', influence_radius_m=300000.0, weight_cache=None, quality_weights=None)
   :no-index:

   Combine equal-shaped 3D arrays in ``radar_volumes``. Return a composite and valid station count, each shaped (levels, rows, columns). ``radar_sites_xy`` has shape (sites, 2). ``grid_x`` and ``grid_y`` are 2D. All horizontal coordinates are in metres. Cells without contributions receive ``fillvalue``.

Choose ``max``, ``nearest``, ``exp_weighted`` (this function’s default) or ``quality_weighted``. The last two use exp(−4d²/R²), with horizontal distance d and influence radius R. Supply per-site 2D ``weight_cache`` entries (squared distances for nearest) and 3D ``quality_weights`` if needed. Counts precede weighting. See :doc:`the two-site case <../cases/network>`.

.. py:currentmodule:: pycwr.interp.RadarInterp

Gridding and diagnostics
------------------------------------------------

.. py:function:: grid_single_radar_to_latlon_3d(prd, field_name, grid_x, grid_y, level_heights, radar_x, radar_y, fillvalue=-999.0, effective_earth_radius=None, range_mode=None, max_range_km=None, blind_method='mask', return_metadata=False)
                 grid_single_radar_cr_to_latlon(prd, field_name, grid_x, grid_y, radar_x, radar_y, fillvalue=-999.0, effective_earth_radius=None, range_mode=None, max_range_km=None)
   :no-index:

   Supply a ``PRD``, field name, 2D projected coordinates and site offsets in metres. The 3D function takes an altitude vector in metres and returns an array on (z, lat, lon). With ``return_metadata=True`` it also returns a dictionary of range mode and coverage by sweep. The composite function returns a (lat, lon) array. Range and blind-region options are as above.

.. py:function:: build_network_dataset(data_vars, lon, lat, level_heights, selected_radars, target_time, composite_method, influence_radius_m, fillvalue, effective_earth_radius, projection_origin, field_range_mode, blind_method, requested_max_range_km, actual_max_range_km_by_field, actual_max_range_km_by_sweep_by_field, use_qc, qc_method, qc_clear_air_mode, qc_clear_air_max_ref, qc_clear_air_max_rhohv, qc_clear_air_max_phidp_texture, qc_clear_air_max_snr, qc_applied_by_radar, source_field_by_radar, quality_weight_terms, config_path=None)
   :no-index:

   Package ``data_vars`` (field name to 3D array), 1D coordinates, station records and processing options in a Dataset. Supply a datetime for ``target_time`` and a longitude/latitude pair in degrees for ``projection_origin``. Keep coverage limits in km, indexed by field and site. ``source_field_by_radar`` and ``qc_applied_by_radar`` track field provenance and QC. The example gives the full mapping structure.

.. py:function:: plot_network_overview(selected_radars, worker_results, lon_min, lon_max, lat_min, lat_max, output_path, field_name='dBZ')
   :no-index:

   Plot stations and coverage from the selection list, ``worker_results`` records with coordinates and ranges, and geographic bounds. Return the output path string. Rings indicate range limits, not continuous valid echoes.

.. py:function:: plot_network_level_diagnostic(lon, lat, level_height, cappi, coverage_count, blind_mask, output_path, field_title='CAPPI', *, missing_color='white', under_color='white', reflectivity_mode='precipitation', transparent=None)
   :no-index:

   Supply coordinate vectors, altitude (m), a 2D field, valid count and boolean blind mask of matching shape. Return the image path. ``field_title`` sets the title. Colour options follow the network entry point.

The example writes ``extent.png`` and ``diagnostic.png`` on an AEQD grid centred on ZG170. Its illustrative mask marks only the region inside the first gate.

:download:`Download network_parts.py </examples/api/network_parts.py>`

.. literalinclude:: /examples/api/network_parts.py
   :language: python

Scattered data
----------------------------

.. py:function:: get_weight(dist, r, method='barnes')
   :no-index:

   Supply distances ``dist`` and a positive influence radius ``r`` in matching units. Return weights of the same shape. Barnes uses exponential weighting. Cressman uses (r²−d²)/(r²+d²), clipped at zero.

.. py:function:: radar_interp2d(points, values, xi, around_r, influence_radius=None, method='barnes', fill_value=nan)
                 radar_interp2d_var(points, values, xi, bandwidth=1, method='barnes', fill_value=nan)
   :no-index:

   Pass ``points`` of shape (n, D), a vector of n ``values`` and targets ``xi`` with final dimension D or a tuple of grid coordinates. Results retain the target grid shape. With no valid positive-weight samples, cells receive ``fill_value`` (default NaN). Fixed search radius ``around_r`` and weighting radius ``influence_radius`` use coordinate units. By default both radii are equal.

For variable radii use radar-centred coordinates (m) and non-negative beam width ``bandwidth`` (degrees). The default radius in metres is 500 + 50 × horizontal distance (km) × beam width (degrees). Both routines accept ``"barnes"`` or ``"cressman"``. See Barnes (1964), *Journal of Applied Meteorology*, 3, 396–409 and Cressman (1959), *Monthly Weather Review*, 87, 367–374. These functions compute a single weighted average.

:download:`Download gridding.py </examples/api/gridding.py>`

.. literalinclude:: /examples/api/gridding.py
   :language: python
