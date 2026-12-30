Plot your first PPI
===========================

Plot a plan position indicator (PPI) of radar reflectivity at the lowest elevation of a ZG170 volume in China’s standard weather radar base data format (WSR-98D). This example requires PyCWR and Matplotlib.

1. Install the plotting tools
----------------------------------------

Create and activate a virtual environment as described in :doc:`installation`.

.. code-block:: bash

   python -m pip install pycwr==1.1.0 matplotlib

Change to a writable directory outside the source tree. If you skipped activation in PowerShell, continue to use ``& $PythonExe`` to run the script.

2. Download and plot the volume
-------------------------------------------

:download:`Download first_ppi.py </examples/first_ppi.py>` and run ``python first_ppi.py`` in this directory, or copy the code into Python. The first run downloads about 2.4 MiB of compressed data from CINRAD2NEXRAD and verifies the SHA-256 checksum. Keep the sample to repeat the plot offline.

.. literalinclude:: /examples/first_ppi.py
   :language: python

If the automatic download fails, save the
`original sample <https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD/e2e84ff12438ed4db7fbdad668aae8ac1ce446f9/Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2>`_
in your working directory. Keep the original filename and compression. The original observations have no separate licence statement. Check with the provider before redistributing them.

3. Check the result
-----------------------------

Expect ``5 1815`` and ``(363, 973)``. The volume has 5 sweeps and 1,815 rays. The first sweep has 363 rays and 973 range gates per ray.

Open ``ppi.png`` in the working directory. The radar is at the centre, with east to the right and north up. Both axes are in kilometres. The colour scale gives the logarithmic reflectivity factor in dBZ.

.. figure:: /_static/first_ppi.png
   :alt: First-sweep reflectivity at ZG170 with most echoes northwest of the radar
   :width: 560px

   ZG170, 29 March 2026, 06:48 UTC. The nominal elevation is 1.8°. Each ray records an elevation of about 1.73°. The rings mark horizontal distance from the radar.

For your own volume, keep the imports, set ``path`` to your local file, skip the download and checksum, and resume at ``radar = read_auto(str(path))``. Check ``radar.available_fields(sweep=0)`` for ``dBZ``.

Continue with :doc:`data_read` or :doc:`gallery`.
