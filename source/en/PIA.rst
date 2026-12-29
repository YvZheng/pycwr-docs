Attenuation correction
============================================

.. raw:: html

   <span id="where-it-fits-in-the-workflow"></span>

Use specific differential phase (KDP) to estimate two-way path-integrated attenuation (PIA) and correct radar reflectivity and differential reflectivity. The coefficients depend on radar band. Phase quality and gaps along the ray also affect the result.

Run the examples in order in the ZG170 sample directory from :doc:`quickstart`. The file header reports 9.464 GHz, so set ``band="X"``.

Correct one sweep
-----------------

.. raw:: html

   <span id="inputs-and-outputs"></span><span id="raw-vs-corrected-behavior"></span><span id="quick-start"></span><span id="prd-workflow-example"></span>

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   qc = radar.apply_dualpol_qc(sweeps=[0], inplace=False, band="X")
   raw = qc.get_sweep_field(0, "dBZ", range_mode="aligned")
   corrected = qc.get_sweep_field(0, "Zc", range_mode="aligned")
   pia = qc.get_sweep_field(0, "PIA", range_mode="aligned")
   kept = qc.fields[0]["QC_MASK"].astype(bool)
   no_pia = kept & pia.isnull()
   print(int(kept.sum()), int(pia.count()), int(no_pia.sum()))
   print(int((no_pia & (raw == corrected)).sum()))

Of the 64,663 gates retained by ``QC_MASK``, 63,440 have valid ``PIA``. The remaining 1,223 lack valid ``KDP`` and retain the input ``dBZ`` in ``Zc``. Check both ``QC_MASK`` and ``PIA`` before computing correction statistics.

``Zc`` and ``ZDRc`` store corrected reflectivity (dBZ) and differential reflectivity (dB). The original ``dBZ`` and ``ZDR`` remain available. Inspect ``PIA`` and ``PIA_ZDR`` for path-integrated attenuation and differential attenuation, both in dB. The fields ``KDPc`` and ``PhiDP_smooth`` contain the KDP used and the smoothed differential phase.

Of the retained gates, 3,469 still have ``CC`` above 1. Verify the correlation estimator and encoding before quantitative use. See :doc:`cases/polarimetry`.

Run quality control on arrays
-----------------------------

.. raw:: html

   <span id="array-level-api-example"></span><span id="downstream-usage"></span>

Use two-dimensional arrays sharing a common grid, with range on the last axis. Specify gate spacing ``dr`` in km, here 0.075 km.

The default prefers ``KDP`` from the file. If that field is absent, the routine can estimate it from smoothed differential phase ``PhiDP``. Check raw phase for wrapping first. Smoothing across a wrap can create spurious gradients. This method requires at least one of the two fields.

.. code-block:: python

   from pycwr.qc import run_dualpol_qc

   s = radar.fields[0]
   dr = (s.range[1] - s.range[0]).item() / 1000
   result = run_dualpol_qc(
       ref=s.dBZ.values, zdr=s.ZDR.values, phidp=s.PhiDP.values,
       kdp=s.KDP.values, rhohv=s.CC.values, dr=dr, band="X",
   )
   print(result["ref_corrected"].shape)

The corrected field has shape ``(363, 973)``. Supply ``snr`` if signal-to-noise ratios are available. With quality-controlled KDP, the correction can also be run separately.

.. code-block:: python

   from pycwr.qc import correct_attenuation_kdp, resolve_kdp_coefficients

   gamma, beta = resolve_kdp_coefficients("X")
   zc, pia_array, zdrc, pia_zdr = correct_attenuation_kdp(
       ref=s.dBZ.values, kdp=result["kdp_used"], zdr=s.ZDR.values,
       dr=dr, gamma=gamma, beta=beta,
   )
   print(gamma, beta)

The X-band coefficients ``gamma`` and ``beta`` are 0.28 and 0.04 dB/°, respectively. Negative KDP contributes zero to the integral. Accumulation restarts after an invalid gate. The standalone function can retain input values at uncorrected gates, so apply the quality mask separately.

Choose fields explicitly for plotting and :doc:`export <save_data>`. See :doc:`api/qc_interp` for the assumptions and parameters of the single-polarisation methods ``correct_attenuation`` and ``correct_attenuation_HB``.
