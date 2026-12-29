Radial records and headers
==========================

Use :doc:`io` for routine analysis. To inspect sweep pairing, record boundaries or encodings, load the format-specific ``BaseData`` class and convert it to a :doc:`PRD <prd>` with the corresponding ``2NRadar`` class. The low-level representations follow the source format. Check units before comparing attributes across formats.

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Layout
     - Identifying features
   * - :doc:`readers/wsr98d`
     - ``RSTM`` generic header. Type 1 indicates base data and type 2 a product.
   * - :doc:`readers/sab`
     - Fixed-length ray records without a separate site header. Preserve the site ID in the filename.
   * - :doc:`readers/cc`
     - 1,024-byte header and 3,000-byte ray records.
   * - :doc:`readers/sc`
     - 1,024-byte header and 4,000-byte ray records.
   * - :doc:`readers/pa`
     - Type 16 with separate beam and sweep configurations.
   * - :doc:`readers/layouts`
     - Inspect offsets, byte counts and NumPy data types.

Compare raw and paired sweeps
-----------------------------

Get the ZG170 standard-format volume from the :doc:`quickstart <../quickstart>` and the Z9250 SAB file from the :doc:`Nanjing case <../gallery>`. Keep the original names and run the scripts in that directory.

:download:`Download readers.py </examples/api/readers.py>`

.. literalinclude:: /examples/api/readers.py
   :language: python

Nanjing contains 4,046 rays in 11 original sweeps. Reflectivity-only sweeps 0 and 2 pair with Doppler sweeps 1 and 3 respectively, leaving 3,313 rays in nine sweeps. The first recorded ray is at 00:10:05.352 UTC on 1 July 2016. The first retained ray is at 00:10:37.699 UTC. ZG170 retains all 1,815 rays in five sweeps.

Compatibility names
-------------------

Historical capitalization and spellings remain available to existing scripts. This check compares the old and current entry points without manually pairing sweeps.

:download:`Download readers_legacy.py </examples/api/readers_legacy.py>`

.. toctree::
   :hidden:
   :maxdepth: 1

   readers/wsr98d
   readers/sab
   readers/cc
   readers/sc
   readers/pa
   readers/layouts
