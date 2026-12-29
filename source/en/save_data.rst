Export and exchange
======================================

.. raw:: html

   <span id="export-data"></span><span id="recommended-object-style-export"></span>

Place the ZG170 sample from :doc:`quickstart` in a separate writable directory and run the examples in order. Verify the site, frequency and range coordinates first.

The WSR-98D, SAB and NEXRAD writers reject existing output paths by default. Check the NetCDF filenames before writing as well. After each conversion, reopen the file to verify fields, units, timestamps, range coordinates and missing values.

Compressed WSR-98D
------------------

.. raw:: html

   <span id="wsr98d-nexrad-export"></span>

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   path = radar.to_wsr98d("volume.bin.bz2", compresslevel=5)
   restored = read_auto(path)
   print(restored.nsweeps, restored.nrays)
   print(restored.available_fields(sweep=0))

The file reads back as 5 sweeps and 1,815 rays, with 8 fields on the first sweep. For a gate-by-gate check, see :doc:`cases/export`.

A ``.bz2`` suffix or ``compression="bz2"`` enables bzip2. Set ``compresslevel`` to an integer from 1 to 9. Each sweep supports one uniformly spaced grid for intensity fields and another for Doppler fields. Export conflicting grids separately. Using ``range_mode="aligned"`` drops observations beyond the shared range axis.

Use ``radar.to_sab`` for SA, SB or CB fixed records. The target layout limits fields, spacing and values. It cannot represent the 75 m spacing in this example. Preserve the site ID in the filename. See the :doc:`Nanjing SAB export example <api/exchange>`. Raw and corrected fields remain separate in the ``PRD``.

Py-ART and xradar
-----------------

.. raw:: html

   <span id="py-art-cfradial"></span>

Use a full installation on Python 3.10 or later. Py-ART writes a Cf/Radial file. The xradar tree stores one group per sweep and requires a NetCDF backend that supports groups.

.. code-block:: python

   import pyart
   import xarray as xr

   external = radar.to_pyart_radar(use_external=True, strict=True)
   pyart.io.write_cfradial("cfradial.nc", external)
   cf = pyart.io.read_cfradial("cfradial.nc")
   print(cf.nsweeps, cf.nrays)

   tree = radar.to_xradar()
   tree.to_netcdf("sweeps.nc")
   with xr.open_dataset("sweeps.nc", group="sweep_0") as first:
       print(first["DBZ"].shape)

The Cf/Radial file contains 5 sweeps and 1,815 rays. In the grouped file, ``DBZ`` in ``sweep_0`` has shape ``(363, 973)`` along ``time`` and ``range``. The same reflectivity field is called ``dBZ`` in PyCWR, ``reflectivity`` in Py-ART and ``DBZ`` in this xradar tree.

To write individual sweeps, access the datasets with ``radar.to_xradar_sweeps()`` and call ``to_netcdf`` on each. NetCDF encoding preserves time units and calendar information.

NEXRAD Level II
---------------

.. raw:: html

   <span id="notes"></span><span id="related-pages"></span>

.. code-block:: python

   radar.to_nexrad_level2_msg31("volume.ar2v", field_names=["dBZ", "V", "W"])
   check = pyart.io.read_nexrad_archive("volume.ar2v")
   print(check.nsweeps, check.nrays)

PyCWR supports NEXRAD Level II export only. Py-ART reads back 5 sweeps and 1,815 rays from this MSG31 file. Gate starts and spacing must be representable in whole metres. MSG31 and WSR-98D select offsets and storage widths per field and reject unrepresentable values.

The ``to_nexrad_level2_msg1`` method omits full site coordinates and warns when gates beyond record capacity are truncated.

For ``write_wsr98d``, ``write_sab``, ``write_nexrad_level2_msg31`` and ``write_nexrad_level2_msg1`` see :doc:`api/exchange`. See :doc:`api/prd` for object methods.
