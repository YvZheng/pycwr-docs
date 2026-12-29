Polarimetric quality control
==============================

.. raw:: html

   <span id="quality-control-and-mosaics"></span>

The functions in ``pycwr.qc`` require the radar band, gate spacing and a check for phase wrapping. Use NaN for missing values. Check the meaning of ``True`` for each mask.

:download:`Download qc.py </examples/api/qc.py>` and run it in the directory containing the ZG170 file from the :doc:`quickstart <../quickstart>`. The examples run in sequence on the first X-band sweep.

.. py:currentmodule:: pycwr.qc

Dual-polarization QC
----------------------

.. py:function:: run_dualpol_qc(ref, zdr=None, phidp=None, kdp=None, rhohv=None, snr=None, dr=0.075, band='C', use_existing_kdp=True, clear_air_mode='label', clear_air_max_ref=15.0, clear_air_max_rhohv=0.97, clear_air_max_phidp_texture=10.0, clear_air_max_snr=20.0)
   :no-index:

   Select meteorological echoes, remove small isolated regions and estimate two-way attenuation from specific differential phase. Supply real arrays on one grid, usually (rays, gates), with slant range increasing along the last axis.

   .. list-table::
      :header-rows: 1
      :widths: 33 67

      * - Parameters
        - Type and convention
      * - ``ref``, ``zdr``
        - Required reflectivity (dBZ) and optional differential reflectivity (dB).
      * - ``phidp``, ``kdp``
        - Differential phase (°) and specific differential phase (°/km). Supply at least one. The boolean ``use_existing_kdp`` defaults to true and selects the supplied KDP field as a whole. Setting it to false requires phase.
      * - ``rhohv``, ``snr``
        - Optional copolar correlation coefficient (dimensionless) and signal-to-noise ratio (dB).
      * - ``dr``, ``band``
        - Positive gate spacing (float, km) and band string ``'S'``, ``'C'`` or ``'X'``. The defaults are 0.075 km and C band.
      * - ``clear_air_mode``
        - ``'label'`` flags likely clear-air echoes. ``'mask'`` also rejects them before despeckling. ``'ignore'`` skips this diagnostic.
      * - ``clear_air_max_*``
        - Upper limits for reflectivity (dBZ), correlation coefficient, phase texture (°) and signal-to-noise ratio (dB). See ``build_clear_air_mask``.

   Returns a dictionary of arrays matching ``ref``. The boolean arrays ``meteo_mask``, ``clear_air_mask`` and ``qc_mask`` identify candidate weather echoes, likely clear-air echoes and retained gates. ``phidp_smooth`` and ``phidp_texture`` are in degrees. ``kdp_used`` contains the actual KDP input to the correction. Rejected gates have NaN in ``ref_corrected`` (dBZ), ``zdr_corrected`` (dB), ``pia`` and ``pia_zdr`` (dB).

.. py:function:: apply_dualpol_qc(prd, sweeps=None, inplace=False, band='C', use_existing_kdp=True, clear_air_mode='label', clear_air_max_ref=15.0, clear_air_max_rhohv=0.97, clear_air_max_phidp_texture=10.0, clear_air_max_snr=20.0)
   :no-index:

   Apply the same processing to a :doc:`PRD volume <prd>`. Pass zero-based indices in ``sweeps`` or omit for all sweeps. Returns a deep copy unless ``inplace=True``, which modifies and returns the input. Other options follow ``run_dualpol_qc``.

   Each aligned sweep needs ``dBZ`` and at least one of ``KDP`` and ``PhiDP``. The function uses ``ZDR``, ``CC`` and ``SNRH`` if present. Spacing comes from the median difference in ``range`` and requires two or more gates. Results replace fields of the same name on selected sweeps. Output names are ``Zc``, ``ZDRc``, ``KDPc``, ``PIA``, ``PIA_ZDR``, ``PhiDP_smooth``, ``PhiDP_texture``, ``METEO_MASK``, ``CLEAR_AIR_MASK`` and ``QC_MASK``.

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 3-14

QC retains 64,663 gates, but only 63,440 have a finite attenuation estimate. Where an accepted gate lacks KDP, ``Zc`` retains the input value. Check ``PIA`` when counting gates with an attenuation estimate.

3D mosaics
-------------

Before compositing, check the data quality, timing and scan strategy of each radar. See :doc:`network` for file selection, interpolation and export with ``select_radar_files``, ``run_radar_network_3d`` and ``radar_network_3d_to_netcdf``.

Phase smoothing and estimation
--------------------------------

These three functions operate along the last axis of real arrays and return floating-point arrays of the same shape. Windows are positive integer gate counts. Even widths increase by one. At the edges, windows use NaN padding. Reductions ignore missing gates.

.. py:function:: smooth_phidp(phidp, mask=None, median_window=5, fit_window=7, enforce_monotonic=True)
   :no-index:

   Pass differential phase ``phidp`` in degrees. A true value in the optional boolean ``mask`` includes a gate. A ``median_window``-gate median filter precedes a ``fit_window``-gate moving mean. By default, ``enforce_monotonic=True`` constrains each finite segment to be nondecreasing. The output is in degrees.

   Smoothing can fill gaps using neighbouring values. Unwrap the phase separately if needed. The monotonic constraint can suppress physical negative gradients, for example in ice.

.. py:function:: kdp_from_phidp(phidp_smooth, dr, fit_window=7)
   :no-index:

   Fit a line by least squares to ``phidp_smooth`` (°) over ``fit_window`` gates. Set ``dr`` to the uniform, positive gate spacing (float, km). Returns half the phase slope with range (°/km), or NaN for windows with fewer than two valid points.

.. py:function:: phidp_texture(phidp, window=7)
   :no-index:

   Compute the population standard deviation of ``phidp`` over ``window`` gates (°). The QC pipeline passes smoothed phase. When transferring thresholds, match the gate spacing and window length.

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 17-21

The 405 consecutive gates run from 7.275 to 37.575 km slant range at about 344° azimuth. The 95th percentile of phase texture after smoothing is 0.319°.

Echo selection
----------------

.. py:function:: build_meteo_mask(ref, rhohv=None, phidp_texture=None, snr=None, min_ref=0.0, min_rhohv=0.85, max_phidp_texture=20.0, min_snr=3.0)
   :no-index:

   Supply ``ref`` and optional collocated arrays ``rhohv``, ``phidp_texture`` and ``snr``. The output is a boolean array of the same shape. All supplied values must be finite. A gate must meet the lower limits ``min_ref`` (dBZ), ``min_rhohv`` (dimensionless), ``min_snr`` (dB) and the upper limit ``max_phidp_texture`` (°). Limits are inclusive floats. Omitted fields impose no test.

.. py:function:: build_clear_air_mask(ref, rhohv=None, phidp_texture=None, snr=None, max_ref=15.0, max_rhohv=0.97, max_phidp_texture=10.0, max_snr=20.0)
   :no-index:

   Input types and units follow ``build_meteo_mask``. The inclusive upper limits ``max_ref``, ``max_rhohv``, ``max_phidp_texture`` and ``max_snr`` select likely clear-air echoes in a boolean array of the same shape. Without an active diagnostic in addition to ``ref``, all values are false. Some weak precipitation may meet these criteria.

.. py:function:: despeckle_mask(mask, min_size=9, connectivity=8)
   :no-index:

   Retain connected components containing at least ``min_size`` true elements of the boolean input ``mask``. Returns a boolean array of the same shape. For 2D data the integer ``connectivity`` can be 4 (edges) or 8 (edges and corners). The first and last rays are separate boundaries.

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 24-28

Candidate meteorological echoes can overlap the clear-air mask. Rejecting the overlap before despeckling retains 62,489 gates.

Attenuation and differential attenuation
-------------------------------------------

.. py:function:: resolve_kdp_coefficients(band='C', gamma=None, beta=None)
   :no-index:

   Return two float coefficients (γ, β) in dB/° for the string ``band``. Defaults are (0.02, 0.002) for S band, (0.08, 0.02) for C band and (0.28, 0.04) for X band. Supply ``gamma`` or ``beta`` to override them. Evaluate the empirical coefficients for the wavelength, precipitation regime and temperature.

.. py:function:: pia_from_kdp(kdp, dr, gamma=0.08, mask=None, clip_negative=True)
   :no-index:

   Integrate the specific differential phase array ``kdp`` (°/km) along each ray. ``dr`` is the positive gate spacing (float, km). ``gamma`` relates specific attenuation to KDP. Each gate contributes 2 γ KDP Δr, including the current gate. Returns a floating-point array of the same shape in dB.

   By default ``clip_negative=True`` treats negative KDP as zero. Non-finite values or false entries in the optional boolean ``mask`` produce NaN and end the integral. Each new valid segment starts at zero, without carrying over prior attenuation.

.. py:function:: correct_attenuation_kdp(ref, kdp, dr, zdr=None, gamma=0.08, beta=0.02, mask=None)
   :no-index:

   Supply ``ref``, ``kdp`` and optional ``zdr`` and ``mask`` on one grid. Units for ``dr``, ``gamma`` and ``beta`` are as above. The calculation clips negative KDP to zero and applies γ to reflectivity and β to differential reflectivity.

   Returns a tuple of four floating-point arrays on the input grid, in order of corrected reflectivity (dBZ), two-way attenuation (dB), corrected differential reflectivity (dB) and two-way differential attenuation (dB). Omitting ``zdr`` fills the last two with NaN. Where no correction is possible, the input value remains and the corresponding attenuation is NaN.

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 31-37

Single-polarization methods
-------------------------------

.. py:function:: correct_attenuation_HB(Ref, a=0.000167, b=0.7, gate_length=0.075, thrs=59)
   :no-index:

   Hitschfeld–Bordan recursion. Supply ``Ref`` in dBZ with range last. The floats ``a`` and ``b`` define specific attenuation k = a Zᵇ for linear reflectivity Z in mm⁶ m⁻³ and k in dB/km. ``gate_length`` is the positive gate spacing (float, km).

   Returns two arrays of the input shape, corrected reflectivity (dBZ) and two-way attenuation (dB). Each gate uses attenuation accumulated at preceding gates. If corrected reflectivity exceeds ``thrs`` (float, dBZ), both results become NaN through the end of that finite segment. A missing gate resets the recursion. Errors can grow rapidly along strongly attenuated paths.

.. py:function:: correct_attenuation(ref, wavelength='C', rscale=0.075)
   :no-index:

   Legacy interface. Supply 2D reflectivity ``ref`` (dBZ), a band string ``wavelength`` and positive gate spacing ``rscale`` (float, km). The method estimates rain rate R (mm/h) from Z = 200 R¹·⁶ and accumulates contributions above 4 dBZ. Missing gates add nothing and leave prior attenuation in the sum.

   Returns corrected reflectivity (dBZ) and a dimensionless quality index of the same shape. The index decreases linearly from 1 to 0 as attenuation increases from 1 to 5 dB. Use the index only as a quality measure.

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 40-42

The example demonstrates both calls. Validate the coefficients separately. When supplied a DataArray with multiple ``range`` values in m, both single-polarization functions and ``pia_from_kdp`` infer spacing from the median coordinate difference. For NumPy arrays, specify the correct spacing explicitly.

References and examples
--------------------------

.. py:data:: QC_REFERENCE_NOTES
   :no-index:

   Dictionary of references keyed by source. Assess the default thresholds against radar noise, gate spacing and the intended application.

- Hitschfeld, W. & J. Bordan (1954). Errors inherent in the radar measurement of rainfall at attenuating wavelengths. *Journal of Meteorology*, 11, 58–67.
- See :doc:`../glossary` for polarimetric definitions and propagation effects. See :doc:`../PIA` and :doc:`../select_data` for volume processing and field selection.
