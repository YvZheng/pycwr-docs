Identifying an Aksu CC volume
==============================

The filename ``2023072515C.06V`` omits the station ID. The model field at byte offset 116 reads ``CINRAD-CC-D``. The site ID in the header is Z9997. File size confirms a 1,024-byte header followed by 4,608 records of 3,000 bytes each.

Download the Aksu volume from the `pinned repository revision <https://raw.githubusercontent.com/Mly66/Mly66/ad6bf4d40b3ed1e5840ba41dac253789fa5c778b/2023072515C.06V>`_. No separate licence is listed for the observations. Check with the provider before redistribution. Install the plotting dependencies in :doc:`../installation`, place :download:`cc.py </examples/cases/cc.py>` in the data directory and run ``python cc.py``.

Check the first ray
---------------------

Each ray in this file contains 500 gates of reflectivity, radial velocity and spectrum width. Each field occupies 1,000 bytes. Read the first block independently as little-endian signed 16-bit integers, masking the missing code −32768.

.. literalinclude:: /examples/cases/cc.py
   :language: python

The :doc:`low-level CC example <../api/readers/cc>` compares all three fields at all elevations. The volume has nine sweeps with 512 rays each. Gate centres run from 300 m to 150 km in steps of 300 m.

Interpret the first sweep
-----------------------------

.. figure:: /_static/cases/aksu.png
   :width: 100%
   :alt: Reflectivity echoes northeast, southwest and southeast of Aksu with the reflectivity scale.

   Aksu Z9997, 25 July 2023. The file records the start of the volume as 15:06:32 without a verified time zone. Reflectivity (dBZ) at 0.5° nominal elevation, in radar-relative coordinates (km).

The first sweep contains 19,276 non-missing samples and peaks at 51.2 dBZ. The decoder spaces azimuths uniformly around a full circle and assigns equal time intervals between the recorded start and end. Verify scan direction, starting azimuth and clock reference before precise registration.

:doc:`volume` · :doc:`sc` · :doc:`../api/io`
