Hydrometeor classification
============================

.. raw:: html

   <span id="classification-and-winds"></span>

The warm-season classifier in ``pycwr.retrieve`` uses band-specific fuzzy membership functions. It assigns each gate to the highest-scoring class. Consider the bright band, the temperature profile and the quality of the observations when interpreting these labels.

:download:`Download hid.py </examples/api/hid.py>` and run the examples in order in the ZG170 directory from the :doc:`quickstart <../quickstart>`. The first sweep has no collocated temperature sounding. These results illustrate the classification procedure without independent evidence of particle phase.

.. py:currentmodule:: pycwr.retrieve

Gate classification
---------------------

.. py:function:: classify_hydrometeors(dBZ=None, ZDR=None, KDP=None, CC=None, LDR=None, T=None, method='hybrid', band='C', weights=None, return_scores=False, return_confidence=False)
   :no-index:

   Calculate class scores from collocated radar moments. Supply real arrays broadcastable to the shape of ``dBZ``. Use NaN for missing values.

   .. list-table::
      :header-rows: 1
      :widths: 31 69

      * - Parameters
        - Types and conventions
      * - ``dBZ``
        - Required reflectivity array in dBZ. Missing gates remain unclassified.
      * - ``ZDR``, ``KDP``, ``CC``, ``LDR``
        - Supply at least one of differential reflectivity (dB), specific differential phase (°/km), copolar correlation coefficient (dimensionless) and linear depolarization ratio (dB).
      * - ``T``
        - Gate temperature (°C). Omitting it removes the temperature constraint.
      * - ``method``, ``band``
        - Method string ``'hybrid'`` or ``'linear'`` and band string ``'S'``, ``'C'`` or ``'X'``.
      * - ``weights``
        - Dictionary of feature weights. Defaults for ``dBZ``, ``ZDR``, ``KDP``, ``CC``, ``LDR`` and ``T`` are 1.5, 0.8, 1.0, 0.8, 0.5 and 0.4, respectively. Negative values become zero.
      * - ``return_scores``, ``return_confidence``
        - Boolean switches for all class scores and the highest score. Both default to false.

   ``'hybrid'`` averages valid polarimetric memberships with weights, then multiplies by the reflectivity membership. A finite temperature with positive weight contributes another multiplicative factor. Reflectivity always contributes in this mode. The temperature weight acts as a switch. ``'linear'`` averages all available features with positive weights. At some gates only reflectivity may contribute.

   Returns a float32 array of class IDs 1–10 with the shape of ``dBZ``. Unclassified gates have NaN. When additional outputs are requested the function returns a tuple, starting with the class array and appending the requested score array (an extra final axis of length 10) and highest-score array (same shape as ``dBZ``) in that order. Use the class array to identify unclassified gates. The highest score has no probability calibration.

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 3-13

The class and score arrays have shapes ``(363, 973)`` and ``(363, 973, 10)``. The classifier assigns labels to 69,681 gates. ``scores[..., 0]`` corresponds to class 1.

Class codes
--------------

.. py:data:: HYDROMETEOR_CLASSES
   :no-index:

   Tuple of English labels in class order. IDs start at 1 and tuple indices at 0.

.. py:data:: HYDROMETEOR_CLASS_IDS
   :no-index:

   Dictionary mapping English labels to integer IDs. Check the encoding separately for external classification products.

.. py:function:: available_hydrometeor_classes()
   :no-index:

   Return ``HYDROMETEOR_CLASSES``, for example to construct a legend.

.. py:function:: hydrometeor_class_name(class_id)
   :no-index:

   Return the English label string for integer ``class_id``. IDs outside 1–10 raise ``ValueError``.

.. list-table::
   :header-rows: 1
   :widths: 12 35 53

   * - ID
     - Chinese name
     - Return value
   * - 1
     - 毛毛雨
     - Drizzle
   * - 2
     - 雨
     - Rain
   * - 3
     - 冰晶
     - Ice Crystals
   * - 4
     - 干雪聚合体
     - Dry Aggregates Snow
   * - 5
     - 湿雪
     - Wet Snow
   * - 6
     - 竖直冰晶
     - Vertical Ice
   * - 7
     - 低密度霰
     - Low-Density Graupel
   * - 8
     - 高密度霰
     - High-Density Graupel
   * - 9
     - 冰雹
     - Hail
   * - 10
     - 大水滴
     - Big Drops

In the default PyCWR classification palette, 3 and 6 share one colour, as do 7 and 8. Class 9 uses the “unknown” colour in QX/T 836—2026 Table 15 and retains its hail ID. Use class IDs for interpretation. Avoid linear interpolation of these codes.

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 16-19

Sweeps and volumes
---------------------

.. py:function:: classify_sweep_hydrometeors(sweep_dataset, band='C', method='hybrid', weights=None, temperature=None, profile_height=None, profile_temperature=None, radar_altitude=0.0, height_reference='asl', return_scores=False, return_confidence=False, field_map=None)
   :no-index:

   Classify one ``xarray.Dataset`` sweep. The ``band``, ``method``, ``weights`` and output switches follow the array interface. The default field selection prefers ``Zc``, ``ZDRc`` and ``KDPc``. Fallback occurs only if a field is absent. Use the ``field_map`` dictionary to supply sequences of candidate field names, for example ``{"dBZ": ("dBZ",)}``.

   Supply a collocated ``temperature`` array (°C) or a pair of arrays ``profile_height`` and ``profile_temperature``. The latter uses the sweep's ``z`` coordinate for interpolation. See the temperature section for ``radar_altitude`` and ``height_reference``. The two input forms are mutually exclusive.

   Returns a dictionary containing ``hcl``, optional ``scores`` and ``confidence``, and ``temperature`` when provided or interpolated. Values are float32 arrays with the same shapes as in gate classification.

.. py:function:: apply_hydrometeor_classification(prd, sweeps=None, inplace=False, band='C', method='hybrid', weights=None, temperature=None, profile_height=None, profile_temperature=None, height_reference='asl', output_field='HCL', confidence_field=None, temperature_field=None, field_map=None)
   :no-index:

   Supply a radar volume ``prd`` and an optional sequence of zero-based sweep indices ``sweeps``. The default processes all sweeps and returns a deep copy. Setting ``inplace=True`` modifies and returns the input. Supply ``temperature`` as a gate field, a dictionary keyed by sweep number or a list with one entry per sweep. For soundings the antenna altitude comes from the volume.

   Set the class field name with ``output_field`` (default ``'HCL'``). The optional strings ``confidence_field`` and ``temperature_field`` name the highest-score field and the temperature field used, when available. Other parameters follow the sweep interface. See :doc:`prd` for the object methods ``classify_hydrometeors`` and ``add_hydrometeor_classification``.

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 22-27

Temperature profiles
-----------------------

.. py:function:: interpolate_temperature_profile(gate_altitude, profile_height, profile_temperature, radar_altitude=0.0, height_reference='asl')
   :no-index:

   Interpolate temperature linearly to the array of gate altitudes ``gate_altitude`` (m above sea level). Supply equal-length 1D arrays ``profile_height`` (m) and ``profile_temperature`` (°C) with at least two finite pairs. Use distinct heights. The function sorts by altitude.

   ``height_reference`` accepts ``'asl'`` and ``'msl'`` for heights above sea level. For ``'agl'`` the function adds ``radar_altitude`` (float, m above sea level), treating heights as relative to the radar. Returns a temperature array (°C) matching ``gate_altitude``. Values outside the profile take the nearest endpoint temperature.

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 30-35

This example uses a reference lapse rate of 6.5 °C/km solely to test interpolation. The classification above excludes these temperatures. For an analysis, match the sounding or model profile to the observation time and location and check its altitude range.

Membership and compatibility functions
-----------------------------------------

.. py:function:: hid_beta_function(x, m, a, b)
   :no-index:

   Compute 1 / (1 + ((x − m) / a)²ᵇ) for the real array ``x``. The centres ``m`` and nonzero widths ``a`` have the units of the input. Shape parameters ``b`` are dimensionless. Supply equal-length 1D parameter arrays with positive integer orders. Returns a membership array with an extra trailing class axis and NaN for non-finite inputs.

.. py:function:: fhc_HCL(dBZ=None, ZDR=None, KDP=None, CC=None, LDR=None, T=None, method='hybrid', band='C', weights={'dBZ': 1.5, 'ZDR': 0.8, 'KDP': 1.0, 'CC': 0.8, 'LDR': 0.5, 'T': 0.4})
   :no-index:

   Compatibility function with the same input units and parameter meanings as ``classify_hydrometeors``. Returns only the class array.

.. py:function:: fhc_hcl(dBZ=None, ZDR=None, KDP=None, CC=None, LDR=None, T=None, method='hybrid', band='C', weights={'dBZ': 1.5, 'ZDR': 0.8, 'KDP': 1.0, 'CC': 0.8, 'LDR': 0.5, 'T': 0.4})
   :no-index:

   Lowercase alias of ``fhc_HCL``.

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 38-41

The illustrative membership curve checks array dimensions. The classifier itself uses the parameters for the selected radar band.

.. py:data:: HID_REFERENCE_NOTES
   :no-index:

   List of reference strings. For band dependence of fuzzy classification see Dolan et al. (2013), *Journal of Applied Meteorology and Climatology*, 52, 2162–2186. See :doc:`../HC` for a radar example.

Single-radar wind retrieval
------------------------------

For horizontal winds from radial velocities see :doc:`wind`. The object interface is documented in :doc:`prd` and worked examples in :doc:`../VR`.
