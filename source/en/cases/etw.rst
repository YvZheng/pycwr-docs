Inspecting an ETW NetCDF file
==============================

The record layout determines whether ``read_PA`` can read a volume. The supplied file ``Z_RADR_I_FSM00_20210902123230_O_DOR_ETW_CAP_FMT.nc`` is NetCDF4, with ``RadType=ETW``, ``RadScan=VPPI`` and ``TaskName=FSM001``. These attributes do not establish whether the instrument uses a phased array.

For this file ``radar_format`` returns ``None`` and ``read_auto`` raises ``TypeError``. The :doc:`PA reader <../api/readers/pa>` expects binary base data with the ``RSTM`` identifier and generic type 16. Use netCDF4 here to inspect the variables and coverage.

Dimensions and missing values
-------------------------------

The data provider supplied this file for testing. It is not distributed with the manual. Install the full dependencies in :doc:`../installation`. Place :download:`etw.py </examples/cases/etw.py>` beside the original file and run ``python etw.py``. The script masks ``_FillValue=-999``.

.. literalinclude:: /examples/cases/etw.py
   :language: python

.. figure:: /_static/cases/etw-counts.png
   :width: 100%
   :alt: ref has non-missing values in layers 0 to 41. Layers 42 to 63 are empty.

   FSM001, 2 September 2021 at 12:32:30 according to the filename. Number of non-missing ref samples by Dim1 index.

All seven observation variables have shape (64, 320, 1500). Only indices 0 through 41 contain non-missing samples. For ``ref``, 3,629,419 of 30,720,000 entries are populated, including 84,142 in the first layer. This count makes no claim about data quality.

What needs confirmation
-------------------------

- Coordinate values span 0–70.875, 0.5625–359.4375 and 30–45,000. The file lacks units for the coordinates and observations. Confirm the dimension meanings, units and gate locations with the provider before producing a georeferenced PPI.
- Interpreting ``RadTime=1630585950`` as Unix seconds gives a UTC time matching the filename. Every non-missing ``tim`` entry equals −1,630,553,216. It cannot reconstruct ray times.
- In ``rhv``, 91 non-missing values exceed 1 and the maximum is 2.5. If this variable represents the copolar correlation coefficient, check its encoding and quality flags before use. This example leaves the values unchanged.

See :doc:`../data_read` and :doc:`../glossary`.
