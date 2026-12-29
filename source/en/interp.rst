Radar mosaics
==========================

Start with one radar to check scan selection, grid coverage and product levels before adding stations. Put the ZG170 volume from :doc:`quickstart` in a separate writable directory. Check that you can write ``network.nc`` without losing an existing file.

This example targets 29 March 2026 at 06:48 UTC and uses a horizontal spacing of 0.01°. See :doc:`installation` for NetCDF support.

Grid a reflectivity volume
--------------------------

.. code-block:: python

   from pycwr.interp import run_radar_network_3d

   ds = run_radar_network_3d(
       target_time="2026-03-29T06:48:00Z",
       radar_dirs=["."], pattern="*ZG170*.bin.bz2",
       lon_min=112.8, lon_max=113.3, lat_min=22.9, lat_max=23.4,
       lon_res_deg=0.01, lat_res_deg=0.01,
       level_heights=[1000, 3000, 5000, 7000],
       field_names=["dBZ"], output_products=["CR", "VIL", "ET"],
       parallel=False, plot=False, output_path="network.nc",
   )
   print(ds["dBZ"].shape, int(ds["CR"].count()))
   print(ds["dBZ"].count(dim=("lat", "lon")).values)
   print(round(ds.CR.max().item(), 2), round(ds.dBZ.max().item(), 2))

The ``dBZ`` array has shape ``(4, 51, 51)`` along altitude in metres above mean sea level, latitude and longitude. Select the 1 km CAPPI with ``ds["dBZ"].isel(z=0)``. The 1, 3, 5 and 7 km levels contain 1,060, 118, 0 and 0 valid points, respectively. The last two levels lack beam coverage in this domain. Missing values at these heights do not imply an absence of echoes.

- **Composite reflectivity** (``CR``) has 1,635 valid points and a maximum of about 52.01 dBZ. PyCWR computes CR from each radar’s sweeps and takes the maximum across sites at each point. Taking the maximum over the four output levels alone would give 37.01 dBZ.
- **Vertically integrated liquid** (``VIL``, kg/m²) and echo top height use a separate altitude grid set by ``product_level_heights``. The defaults here give 13 levels from 1 to 7 km at 500 m intervals. The height limits and missing data affect the integral.
- **Echo top height** (``ET``, m) uses an 18 dBZ threshold. Where ``ET_TOPPED`` is 1, the highest calculation level still reaches the threshold, so the reported height is a lower bound.

Add stations
------------

Use one directory per station. Adjust ``radar_dirs``, ``pattern`` and the domain bounds. The selector uses filename timestamps to choose the nearest volume in each directory within ten minutes of the target time. Set ``time_tolerance_minutes`` to change this interval. Check ``ds.attrs["radar_files"]`` against file headers, especially near midnight or across time zones.

``coverage_count`` gives the number of radars with coverage at each grid point. A ``blind_mask`` value of 1 marks a blind zone. Even within beam coverage, input data can be missing.

Reflectivity uses native gates by default. Override with ``field_range_mode``. For dual-polarisation QC, set ``use_qc=True`` and supply the actual radar band in ``qc_band``. Radial velocity projects motion along different beams at each station, so the network interface does not combine those velocities directly. See :doc:`cases/network` and :doc:`api/network`.
