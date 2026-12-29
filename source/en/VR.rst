Single-radar winds
====================================

Doppler radar measures scatterer motion along the beam. Estimating horizontal wind from one radar requires adequate azimuthal coverage and a nearly uniform horizontal wind over the fitted region. Velocity aliasing, non-meteorological echoes and local shear can bias the result.

Use the ZG170 volume from :doc:`quickstart` and restrict slant range to 40 km. The default prefers ``Vc`` and falls back to ``V``. This example uses ``V`` without velocity dealiasing.

Choose a retrieval
------------------

- Velocity azimuth display (VAD) fits radial velocity as a function of azimuth on each slant-range ring.
- Volume velocity processing (VVP) here fits local windows within one sweep. This example spaces window centres 12 rays and 10 range gates apart.
- A vertical wind profile (VWP) aggregates VAD estimates by altitude. This example uses 500 m bins and the first three sweeps.

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   vad = radar.retrieve_vad(sweeps=[0], max_range_km=40)
   vvp = radar.retrieve_vvp(0, azimuth_step=12, range_step=10, max_range_km=40)
   vwp = radar.retrieve_vwp(sweeps=[0, 1, 2], max_range_km=40,
                            height_step=500, interpolate_gaps=False)
   print(int(vad.u.count()), int(vvp.u.count()))
   print(vwp[["u", "v", "sample_count", "fit_rmse"]])

Check retrieval quality
-----------------------

On sweep 0, VAD returns estimates on 165 rings and VVP in 219 windows. Components ``u`` and ``v`` are eastward and northward wind in m/s. Check ``valid_count``, ``azimuth_coverage_deg`` and ``condition_number`` together with the root-mean-square residual ``fit_rmse`` in m/s. Even with broad coverage, systematic residuals can challenge the uniform wind assumption. See :doc:`cases/wind`.

From bottom to top, ``sample_count`` is 323, 273, 149, 52, 0 and 0. These are counts of VAD estimates contributing to each bin. The VAD selection thresholds inside VWP differ from the defaults of a standalone ``retrieve_vad`` call.

This example disables gap filling. Both components remain ``NaN`` at 2.25 and 2.75 km above mean sea level. By default, interpolation fills interior gaps of up to two bins with observations on both sides. Interpolated bins retain zero samples.

The methods ``retrieve_wind_volume_xy`` and ``retrieve_wind_volume_lonlat`` reconstruct horizontal components on multiple altitude levels. Particle fall speed can contribute to the fitted intercept ``radial_offset``, so it cannot be interpreted directly as vertical wind. See :doc:`api/wind` for parameters and references.
