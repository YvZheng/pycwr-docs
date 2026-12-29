Single-Doppler wind retrieval
===============================

The retrieval in ``pycwr.retrieve`` uses radial velocity positive away from the radar. Azimuth α increases clockwise from north and θ is elevation. The first-harmonic fit assumes approximately uniform horizontal wind on each slant-range ring or within each local window.

.. math::

   v_r = (u \sin\alpha + v \cos\alpha)\cos\theta + c

``u`` and ``v`` are the eastward and northward wind components. The intercept ``radial_offset`` (c) may include particle fall speed contributions. It gives no direct estimate of vertical wind. ``wind_direction`` is the direction from which the wind blows, clockwise from north. The direction of calm wind is undefined.

:download:`Download wind.py </examples/api/wind.py>` and run the sections in order with the ZG170 file from the :doc:`quickstart <../quickstart>`. Check for aliased velocities, non-meteorological echoes and gaps in azimuth. These functions do not perform velocity dealiasing.

Velocity selection and ring fitting
-------------------------------------

.. py:currentmodule:: pycwr.retrieve

.. py:function:: select_velocity_field(prd, sweep, field_name=None)
   :no-index:

   Supply a volume ``prd`` and zero-based integer ``sweep``. Return the radial velocity field name as a string. The default search checks ``Vc`` first, then ``V`` on the aligned grid. An explicit ``field_name`` selects an exact match first, with ``velocity`` and ``corrected_velocity`` also accepted for ``V`` and ``Vc`` respectively. A missing selection raises ``KeyError`` without switching between raw and corrected velocities.

   Selecting a known non-velocity field present on the sweep, such as spectrum width ``W`` or reflectivity ``dBZ``, raises ``ValueError``. For custom names, verify the quantity, sign convention and units (m/s) yourself.

.. py:currentmodule:: pycwr.retrieve.WindField

.. py:function:: fit_vad_ring(azimuth, elevation, radial_velocity, fillvalue=-999.0, min_valid_fraction=0.5, min_valid_count=16, min_azimuth_coverage_deg=240.0, min_azimuth_sector_count=4, max_condition_number=1000000.0, weights=None)
   :no-index:

   Import from ``pycwr.retrieve.WindField``. Fit the model to one slant-range ring by robust weighted least squares. After the initial fit, up to five Huber reweighting iterations reduce the influence of large residuals.

   .. list-table::
      :header-rows: 1
      :widths: 37 63

      * - Parameters
        - Inputs and acceptance criteria
      * - ``azimuth``, ``elevation``
        - 1D angle arrays (°), one value per ray. Elevation can also be scalar.
      * - ``radial_velocity``, ``fillvalue``
        - Matching velocity vector (m/s) and floating-point missing-value marker. Non-finite values are excluded.
      * - ``weights``
        - Optional scalar or matching 1D array. Only finite positive weights contribute.
      * - ``min_valid_fraction``, ``min_valid_count``
        - Minimum valid fraction (float, 0–1) and number of samples (int).
      * - ``min_azimuth_coverage_deg``
        - Minimum azimuthal coverage (float, °). Coverage equals 360° minus the largest azimuth gap.
      * - ``min_azimuth_sector_count``
        - Minimum number of occupied 45° azimuth sectors (int).
      * - ``max_condition_number``
        - Maximum condition number of the weighted normal matrix (float). A large value indicates poorly constrained geometry.

   Returns a dictionary. ``u``, ``v``, ``wind_speed``, ``radial_offset`` and root-mean-square residual ``fit_rmse`` are in m/s, and ``wind_direction`` in degrees. Diagnostics include ``valid_count``, ``valid_fraction``, ``azimuth_coverage_deg``, ``azimuth_sector_count``, ``condition_number`` and ``smallest_singular_value``. Rejected fits return NaN for the wind components.

.. literalinclude:: /examples/api/wind.py
   :language: python
   :lines: 3-14

At 3 km slant range, 259 valid samples in the first sweep give a root-mean-square residual of 2.39 m/s. This quantifies departures from the fitted radial velocity. Independent wind errors require a separate reference.

Sweep retrievals and vertical profiles
-----------------------------------------

.. py:currentmodule:: pycwr.retrieve

Each ``retrieve_*`` function takes a :doc:`PRD volume <prd>` as its first argument and returns an ``xarray.Dataset``. The definitions of ``field_name``, ``fillvalue`` and the fit thresholds are as above. Defaults vary by function. Set ``range_mode`` to ``'aligned'`` or ``'native'``. The optional float ``max_range_km`` gives an inclusive upper bound on slant range in km.

.. py:function:: retrieve_vad(prd, sweeps=None, field_name=None, range_mode='aligned', gate_step=1, max_range_km=None, fillvalue=-999.0, min_valid_fraction=0.5, min_valid_count=16, min_azimuth_coverage_deg=240.0, max_condition_number=1000000.0)
   :no-index:

   Velocity azimuth display (VAD). Supply an integer sweep index or sequence in ``sweeps``, or omit for all sweeps. The positive integer ``gate_step`` subsamples range gates. Each ring fit requires at least four occupied sectors.

   Most variables use dimensions ``(sweep, gate)``. Shorter sweeps are padded. Use ``range`` and ``height`` (m) for actual slant range and altitude. Unknown antenna altitude can leave gate heights missing while still permitting a fit.

.. py:function:: retrieve_vvp(prd, sweep, field_name=None, range_mode='aligned', az_num=91, bin_num=9, azimuth_step=1, range_step=1, max_range_km=None, fillvalue=-999.0, min_valid_fraction=0.7, min_valid_count=20, min_azimuth_coverage_deg=0.0, min_azimuth_sector_count=2, max_condition_number=1000000000.0)
   :no-index:

   Volume velocity processing (VVP). Select one integer ``sweep`` for a local fit with Gaussian window weights. Choose positive odd ray and gate counts ``az_num`` and ``bin_num``. Positive integer strides ``azimuth_step`` and ``range_step`` control window centres and retain the original sampling within each window.

   The output contains wind components and fit diagnostics on an ``(azimuth, range)`` grid. Azimuth wraps at the boundaries, as appropriate for a complete PPI. Incomplete windows at the range limits retain NaN. Narrow sectors can produce an ill-conditioned fit, while wide sectors can smooth local shear.

.. py:function:: retrieve_vwp(prd, sweeps=None, field_name=None, range_mode='aligned', height_bins=None, height_step=250.0, max_height_m=None, gate_step=1, max_range_km=None, fillvalue=-999.0, min_valid_fraction=0.4, min_valid_count=12, min_azimuth_coverage_deg=180.0, max_condition_number=1000000.0, vertical_smoothing_bins=3, interpolate_gaps=True, max_gap_bins=2)
   :no-index:

   The vertical wind profile (VWP) groups VAD estimates by height. ``sweeps`` and ``gate_step`` follow ``retrieve_vad``. Weights increase with valid fraction and coverage and decrease as the root-mean-square residual grows. Verify the antenna altitude first.

   - ``height_bins`` specifies strictly increasing altitude edges (1D, m). If omitted, bins start at 0 m above sea level with positive floating-point increment ``height_step`` (m). The upper limit follows ``max_height_m`` (m) or the highest valid gate altitude.
   - ``vertical_smoothing_bins`` sets the smoothing window in levels. Choose an odd integer, or 1 to turn off smoothing. Smoothing preserves empty levels.
   - The boolean ``interpolate_gaps`` allows linear interpolation across interior gaps of at most ``max_gap_bins`` consecutive levels. Interpolated bins retain a ``sample_count`` of zero.

   The coordinate ``height`` gives bin centres (m). Each interval includes the lower edge and excludes the upper. ``sample_count`` counts contributing rings per bin and ``sample_weight`` sums their weights.

.. literalinclude:: /examples/api/wind.py
   :language: python
   :lines: 17-25

Within 40 km the first sweep yields 165 valid VAD rings and 219 valid VVP centres. Using the first three sweeps gives VWP counts of ``[323, 273, 149, 52, 0, 0]``. The top two levels lack retrievals. They give no evidence of calm wind.

Gridded horizontal winds at multiple altitudes
-------------------------------------------------

.. py:function:: retrieve_wind_volume_xy(prd, XRange, YRange, level_heights, sweeps=None, field_name=None, range_mode='aligned', az_num=91, bin_num=9, azimuth_step=3, range_step=3, max_range_km=None, fillvalue=-999.0, min_valid_fraction=0.7, min_valid_count=20, min_azimuth_coverage_deg=0.0, min_azimuth_sector_count=2, max_condition_number=1000000000.0, horizontal_radius_m=None, max_horizontal_radius_m=None, horizontal_min_neighbors=3, vertical_tolerance_m=None, max_vertical_gap_m=None, workers=1, max_selected_sweeps=6, sweep_min_valid_fraction=0.01, sweep_min_valid_count=8, sweep_min_azimuth_sector_count=2, sweep_max_median_fit_rmse=10.0, sweep_max_condition_number=None)
   :no-index:

   Reconstruct horizontal winds from several VVP sweeps. Horizontal interpolation weights local estimates by inverse squared distance and sample quality. Vertical processing combines samples within the height tolerance, otherwise interpolating linearly between bracketing heights. Verify antenna altitude. Window sizes, strides and fit tests follow ``retrieve_vvp``, with both strides defaulting to 3 here.

   .. list-table::
      :header-rows: 1
      :widths: 42 58

      * - Parameters
        - Types and constraints
      * - ``XRange``, ``YRange``, ``level_heights``
        - 1D arrays of eastward distance, northward distance and strictly increasing altitude, all in m.
      * - ``sweeps``
        - Integer or sequence for explicit selection. ``'all'`` uses every sweep. ``None`` and ``'auto'`` enable automatic selection.
      * - ``horizontal_radius_m``, ``max_horizontal_radius_m``, ``horizontal_min_neighbors``
        - Initial and maximum radii (float, m) and minimum neighbour count (positive int). The initial default is 2.5 times the coarser grid spacing with a floor of 1500 m. Too few neighbours trigger a larger search, twice the initial radius by default. Insufficient support leaves a gap.
      * - ``vertical_tolerance_m``, ``max_vertical_gap_m``
        - Height tolerance for merging and maximum interpolation span (positive floats, m). Defaults depend on level spacing. A single level gives 500 m and 1000 m respectively.
      * - ``workers``, ``max_selected_sweeps``
        - Positive integer process count and maximum number of automatically selected sweeps.
      * - ``sweep_min_valid_fraction``, ``sweep_min_valid_count``
        - Minimum fraction (float) and count (int) of finite VVP estimates for automatic selection.
      * - ``sweep_min_azimuth_sector_count``, ``sweep_max_median_fit_rmse``, ``sweep_max_condition_number``
        - Lower bound on median sector count and upper limits on median fit residual (m/s) and median condition number. The last defaults to ``max_condition_number``.

   If all sweeps fail automatic screening, the highest-scoring sweep with finite estimates may still be used. Inspect ``attrs["selected_sweeps"]`` and ``attrs["rejected_sweep_reasons"]``.

   Output dimensions are ``(z_wind, x_wind, y_wind)``. Check ``source_sweep_count``, ``neighbor_count`` and ``sweep_spread_m`` alongside the winds. ``quality_score`` is a heuristic score from 0 to 100. ``quality_flag`` values 0, 1, 2 and 3 denote invalid, low confidence, usable and high confidence.

.. py:function:: retrieve_wind_volume_lonlat(prd, XLon, YLat, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)
   :no-index:

   Supply 1D longitude and latitude vectors ``XLon`` and ``YLat`` (°). Valid radar coordinates and altitude are needed. All remaining arguments and keyword options follow ``retrieve_wind_volume_xy``. Output dimensions are ``(z_wind_geo, lon_wind, lat_wind)`` with longitude before latitude.

.. literalinclude:: /examples/api/wind.py
   :language: python
   :lines: 28-36

Both arrays have shape ``(2, 11, 11)``. The Cartesian and geographic grids have 152 and 167 valid eastward components respectively. Their sampling locations differ.

Array compatibility functions
--------------------------------

.. py:function:: vad(azimuth, elevation, PPI_Vr, fillvalue=-999.0)
   :no-index:

   Fit a single ring of 1D velocities ``PPI_Vr`` (m/s). Angles and missing values follow ``fit_vad_ring``. Returns two floats ``(u, v)`` in m/s. A rejected fit raises ``ValueError``.

.. py:function:: VAD(azimuth, elevation, PPI_Vr, fillvalue=-999.0)
   :no-index:

   Compatibility spelling of ``vad`` with identical inputs and outputs.

.. py:function:: vvp(azimuth, elevation, PPI_Vr, az_num, bin_num, fillvalue=-999.0)
   :no-index:

   Supply an azimuth-ordered 2D velocity array ``PPI_Vr`` (rays, gates) in m/s. ``azimuth`` and ``elevation`` are angle arrays in degrees. Elevation may also be scalar. The two window sizes follow ``retrieve_vvp``. Returns float32 arrays ``(u, v)`` of the input shape in m/s, with invalid values set to ``fillvalue``.

.. py:function:: VVP(azimuth, elevation, PPI_Vr, az_num, bin_num, fillvalue=-999.0)
   :no-index:

   Compatibility spelling of ``vvp`` with identical inputs and outputs.

.. literalinclude:: /examples/api/wind.py
   :language: python
   :lines: 39-43

References
-------------

.. py:data:: WIND_REFERENCE_NOTES
   :no-index:

   Dictionary mapping method names to lists of references. The following papers describe the single-Doppler theory. The local windows and acceptance criteria are specific to this implementation.

- Browning, K. A. & R. Wexler (1968). The determination of kinematic properties of a wind field using Doppler radar. *Journal of Applied Meteorology*, 7, 105–113.
- Waldteufel, P. & H. Corbin (1979). On the analysis of single-Doppler radar data. *Journal of Applied Meteorology*, 18, 532–542.

See :doc:`../VR` for an application and :doc:`draw` for velocity and wind profile plots.
