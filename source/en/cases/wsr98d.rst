Identify standard-format radar base data (WSR-98D)
====================================================

Which moments are available in a file ending in ``_FMT.bin.bz2``? Use the ZG170 volume recorded at 06:48 UTC on 29 March 2026 to identify the format and check the first sweep.

Download the ZG170 file from :doc:`../quickstart`. Save :download:`wsr98d.py </examples/cases/wsr98d.py>` in the same directory and run ``python wsr98d.py``. Keep the original filename and leave the data compressed.

.. literalinclude:: /examples/cases/wsr98d.py
   :language: python

Interpret the output
----------------------

PyCWR reports ``WSR98D`` for China's standard weather radar base data format. The ``.bz2`` suffix indicates bzip2 compression. In routine use, call ``read_auto`` directly.

The second line, ``5 1815``, gives the number of sweeps and the total ray count. The first sweep (``sweep=0``) contains eight fields, including reflectivity ``dBZ``, radial velocity ``V``, spectrum width ``W`` and differential reflectivity ``ZDR``.

The final line, ``(363, 973)``, gives the number of rays and gates per ray for reflectivity in the first sweep. Check gate spacing and the first gate centre for each moment before comparing fields. See :doc:`../data_structure`.

When the filename is ambiguous
--------------------------------

Radar model, record layout and compression are separate properties. For example, the :doc:`Z9240 file <sc>` has ``SC`` in its name but uses fixed-length SAB records. See :doc:`../api/readers/wsr98d` for the header layout.
