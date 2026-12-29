Verify WSR-98D and NetCDF exports
========================================

Write a ZG170 volume to compressed WSR-98D and grouped NetCDF, then check reflectivity and radial velocity on every sweep. Compare each output with the reference grid used for that export. The native and aligned grids coincide for both fields on all five sweeps of this volume.

**Data** · `ZG170 WSR-98D volume <https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD/e2e84ff12438ed4db7fbdad668aae8ac1ce446f9/Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2>`_, 29 March 2026, 06:48–06:49 UTC. CINRAD2NEXRAD lists no separate licence for the observations. Check with the provider before redistribution.

**Run** · Use the :doc:`full installation <../installation>` with xradar and NetCDF4. Save :download:`export.py </examples/cases/export.py>` beside the original compressed file in a writable directory. Run ``python export.py`` there. The script creates ``ZG170-export`` and stops if that directory already exists to protect previous results.

Choose the reference arrays
--------------------------------

- ``to_wsr98d`` enables bzip2 compression from the ``.bin.bz2`` suffix. This example uses compression level 5. Read the file with ``read_auto`` and compare ``dBZ`` and ``V`` on their respective ``native`` range coordinates.
- ``to_xradar`` puts both fields on the shared ``aligned`` range grid of each sweep. Save the data tree, then use xarray to read ``DBZ`` in dBZ and ``VR`` in m/s from each group.

.. literalinclude:: /examples/cases/export.py
   :language: python

Readback results
-----------------------------

``ZG170-copy.bin.bz2`` contains five sweeps and 1,815 rays. In ``ZG170.nc`` each group from ``sweep_0`` to ``sweep_4`` contains two 363 × 973 arrays. Ranges are in metres. For both exports, the ranges, values and locations of missing data match the corresponding reference arrays.

The check covers two fields in this volume. Comparing ``NaN`` locations alone cannot distinguish below-threshold signals from range folding. Other fields, metadata and byte-level identity remain untested. With other inputs, also check quantisation and the range of representable values.

See :doc:`../save_data` and :doc:`../api/exchange`.
