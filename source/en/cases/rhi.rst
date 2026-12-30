Plot an observed RHI at fixed azimuth
=============================================

The ARM Southern Great Plains C-SAPR radar recorded this range–height indicator (RHI) scan at 189°. The MDV sample bundled with Py-ART retains the first 125 gates of each ray. Use the :doc:`full installation <../installation>` with Python 3.10 or later. Download :download:`rhi.py </examples/cases/rhi.py>` and run ``python rhi.py``. No separate data download is needed.

.. figure:: /_static/cases/sgp-rhi.png
   :width: 100%
   :alt: Stronger echoes at a ground range of about 2–4 km and an altitude near 3 km.

   ARM SGP C-SAPR, 20 May 2011, 11:00 UTC. Reflectivity (dBZ) at 189°, plotted against horizontal range and altitude above mean sea level.

Preserve the scan geometry
-------------------------------

Py-ART assigns equally spaced ray times between the start and end of the scan. These times are estimates.

Py-ART reads the MDV file. PyCWR extracts and plots the section. The last of the 283 rays crosses the zenith at 90.1°. Retain rays at or below 90° so that all gates lie on the same side of the radar. Py-ART does not return a frequency value, so the script uses ``np.nan``.

.. literalinclude:: /examples/cases/rhi.py
   :language: python

Check coverage
---------------------------

The output has 282 rays and 125 gates per ray. The maximum is 48.58 dBZ. The script checks all reflectivity values and missing gates against the input.

The lowest beam, at 19.6°, passes above the blank area at lower right. The outer arc marks the sample cutoff at about 15 km slant range. Neither blank area establishes the absence of precipitation.

Here ``fixed_angle`` denotes azimuth. With PPI volumes, :doc:`specify an azimuth <../draw>` to reconstruct a section. Allow for storm motion between successive sweeps.
