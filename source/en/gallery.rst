Scientific gallery
====================================

Follow one volume from Nanjing at fixed elevation, along a vertical section and at constant altitude. Start with a research question below or continue to the four plots on this page.

.. container:: case-list

   - :doc:`Identify standard-format base data (WSR-98D) <cases/wsr98d>`
     Check the moments and gate count in the first ZG170 sweep.
   - :doc:`Identify SC records <cases/sc>`
     Why use ``read_SAB`` for a filename containing SC?
   - :doc:`Read a CC volume <cases/cc>`
     Identify a radar model and check the first ray.
   - :doc:`Inspect a volume <cases/volume>`
     Why do 11 recorded sweeps become nine at Nanjing?
   - :doc:`Read an XAD sweep <cases/xad>`
     Extract a PPI from a 1.52 GB volume.
   - :doc:`Locate a reflectivity maximum <cases/geometry>`
     Map a radar gate from range and azimuth.
   - :doc:`Plot an observed RHI <cases/rhi>`
     Examine echo depth at a fixed azimuth.
   - :doc:`Check polarimetric data <cases/polarimetry>`
     Evaluate attenuation correction and hydrometeor classes.
   - :doc:`Retrieve horizontal wind <cases/wind>`
     Test a VAD fit against radial velocities.
   - :doc:`Combine two radars <cases/network>`
     Compare measurements in the overlap region.
   - :doc:`Verify exported data <cases/export>`
     Check ranges and observations after WSR-98D and NetCDF export.

**Nanjing Z9250 · 1 July 2016, 00:10–00:16 UTC**

Follow :doc:`installation` to install PyCWR 1.1.0 and Matplotlib.
Download the `Nanjing volume from PyRadar <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_ and :download:`nanjing.py </examples/cases/nanjing.py>` without renaming them.
Run ``python nanjing.py`` in the download directory or execute the blocks below in a single Python session. The repository lists no separate licence for the observations. Check with the provider before redistribution.

01 · Base reflectivity
----------------------

.. figure:: /_static/observation.png
   :width: 100%
   :alt: A band of strong echoes extends from southwest to northeast across Nanjing.

   Nanjing, 00:10 UTC. Radar reflectivity factor in dBZ at a nominal elevation of 0.5°. Ground-range rings mark 100, 200, 300, 400 and 460 km.

The first sweep peaks at 63 dBZ. As the beam rises with range, even the two ends of the same band may sample precipitation at different heights.

.. literalinclude:: /examples/cases/nanjing.py
   :language: python
   :end-before: # Doppler

This code uses the default frame. To reproduce the rings and horizontal scale above, run the :download:`homepage plotting script </_static/examples/observation.py>` in the same directory.

02 · Radial velocity
--------------------

.. figure:: /_static/cases/velocity.png
   :width: 100%
   :alt: Negative radial velocities southwest of Nanjing and positive values northeast of the radar. Purple marks range-folded gates.

   Nanjing, 00:10–00:11 UTC. Radial velocity in m/s at a nominal elevation of 0.5°. RF denotes range folding.

Negative velocities indicate motion toward the radar, positive velocities away. Purple gates contain no usable velocity.
The radar measured reflectivity and Doppler moments on separate sweeps at 1 km and 250 m gate spacing, respectively. :doc:`Check the range coordinates <data_structure>` and account for the :doc:`time difference <cases/volume>` before comparing gates.

.. literalinclude:: /examples/cases/nanjing.py
   :language: python
   :start-after: # Doppler
   :end-before: # Transect

03 · Vertical section
---------------------

.. figure:: /_static/cases/transect.png
   :width: 100%
   :alt: A southwest to northeast section shows gaps above the radar and between sampled elevations.

   Nanjing, 00:10–00:16 UTC. Reflectivity factor in dBZ. The axes show ground distance from the start and altitude above mean sea level, both in km.

The transect starts 130 km west and 80 km south of the radar and ends 130 km east and 80 km north. The highest tilt limits coverage above the midpoint. A gap there need not indicate echo-free air.
Compare this section reconstructed from successive PPIs with an :doc:`observed RHI <cases/rhi>`.

.. literalinclude:: /examples/cases/nanjing.py
   :language: python
   :start-after: # Transect
   :end-before: # CAPPI

04 · Constant-altitude PPI
--------------------------

.. figure:: /_static/cases/nanjing-cappi-3km.png
   :width: 100%
   :alt: A circular gap surrounds the radar on a reflectivity map at 3 km altitude.

   Nanjing, 00:10–00:16 UTC. Reflectivity CAPPI in dBZ at 3 km above mean sea level. The 1 km grid spans 300 km on each axis.

Of the 301 × 301 grid points, 76,383 have finite values. The maximum is 56.2 dBZ. Coverage at this altitude can be incomplete near the radar and at long range. Compare interpolation at a :doc:`fixed altitude <CAPPI_product>` with the :doc:`vertical maximum <CR>`.

.. literalinclude:: /examples/cases/nanjing.py
   :language: python
   :start-after: # CAPPI

.. toctree::
   :hidden:

   cases/volume
   cases/sc
   cases/cc
   cases/wsr98d
   cases/xad
   cases/geometry
   cases/rhi
   cases/polarimetry
   cases/wind
   cases/network
   cases/export
