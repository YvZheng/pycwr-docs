Volume structure
================================

.. raw:: html

   <span id="data-structure"></span>

The ``PRD`` returned by ``read_auto`` stores data by sweep. Ray count, gate spacing and maximum range can vary between sweeps. Before comparing reflectivity with radial velocity, check where the two fields were sampled.

Download the `Nanjing Z9250 volume <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_ from PyRadar and keep its filename. This volume covers 00:10–00:16 UTC on 1 July 2016. See :doc:`cases/volume` for data usage notes. Run these examples in order in the download directory.

Volumes and sweeps
------------------

.. raw:: html

   <span id="main-parts-of-prd"></span><span id="most-useful-inspection-methods"></span>

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
   print(radar.summary()["site"])
   print(radar.nsweeps, radar.nrays)
   print(radar.sweep_summary()[0])
   print(radar.available_fields(sweep=0))

This volume has 9 sweeps and 3,313 rays after pairing. At a nominal elevation of 0.5°, the first sweep contains 370 rays and three fields, ``dBZ``, ``V`` and ``W``.

- ``radar.fields[i]`` is an ``xarray.Dataset`` for sweep i. The fields have dimensions ``time`` and ``range`` and share an aligned range axis.
- ``radar.scan_info`` contains the site, volume times and sweep parameters.
- ``radar.extended_fields`` holds native fields with distinct range axes. Use ``get_sweep_field`` to retrieve them.
- ``radar.product`` stores computed products such as :doc:`CR`.

Native and aligned range gates
------------------------------

.. raw:: html

   <span id="aligned-vs-native"></span><span id="fields-remain-separate-variables"></span><span id="related-pages"></span>

.. code-block:: python

   native = radar.get_sweep_field(0, "dBZ", range_mode="native")
   aligned = radar.get_sweep_field(0, "dBZ", range_mode="aligned")
   for field in (native, aligned):
       spacing = field.range[1].item() - field.range[0].item()
       print(field.shape, spacing, field.range[-1].item() / 1000)

The columns show array shape, gate spacing in metres and slant range to the last gate centre in kilometres.

.. code-block:: text

   (370, 460) 1000.0 460.0
   (370, 920) 250.0 230.0

The native reflectivity grid has 1 km spacing out to 460 km. Aligning it with Doppler measurements gives 250 m spacing out to only 230 km. Resampling increases the gate count without improving the original range resolution.

The method ``radar.get_native_sweep_field(0, "dBZ")`` also returns native gates. For gate-by-gate comparisons, use ``range_mode="aligned"`` for both reflectivity and radial velocity.

Native refers only to range. The 366 reflectivity rays in the first file sweep have already been matched by azimuth to the 370 Doppler rays in the next sweep. See :doc:`cases/volume` for acquisition order and timing.

Raw and corrected fields remain distinct. See :doc:`select_data` and :doc:`api/prd`.
