Identify an SC record layout
==========================================

The ``SC`` token in a filename describes the radar model. The binary layout determines the reader. This Z9240 volume uses 3,132 bytes per ray, a fixed-length layout in the SAB family.

**Data**　The project maintainer supplied the 3 July 2019 Z9240 volume for verification. The original file is not redistributed. Reproducing these numbers requires the same sample. The :doc:`public Nanjing example <volume>` demonstrates a related check on a different layout with different sweep indices.

Choose a reader
----------------------------

Install the core package using :doc:`../installation`. Place :download:`sc.py </examples/cases/sc.py>` beside the original file and run ``python sc.py``. Decompression here only serves to inspect the record length of this small sample. Readers accept the compressed path directly.

.. literalinclude:: /examples/cases/sc.py
   :language: python

``radar_format`` returns ``"SAB"``, the reader family. Within that family, ``record_layout`` returns ``(3132, "SC")``. The 10,147,680 uncompressed bytes contain exactly 3,240 records. The separate ``read_SC`` reader expects an SC/CD 1.0 header of 1,024 bytes and 4,000 bytes per ray. It raises an error on this file.

Check each sweep
----------------------------

Each of the nine sweeps contains 360 rays. Reflectivity, radial velocity and spectrum width have 1,000 gates per ray. Gate centres span 250 m to 250 km in steps of 250 m. All 9,720,000 elements, including missing values, agree across automatic reading, explicit SAB reading and sweep iteration. All three moments are present in each sweep here. Split scans require a separate check of sweep correspondence.

Check the time
----------------------------

The filename contains ``20190703101340``. Every ray header carries the same time, decoded as ``2019-07-03 18:06:33``. This file alone cannot establish the true scan start or individual acquisition times. Confirm the time convention with the provider before compositing or estimating echo motion.

:doc:`../api/io` · :doc:`../api/readers/sab` · :doc:`../api/readers/sc` · :doc:`../gallery`
