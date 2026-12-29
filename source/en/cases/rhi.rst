Plot an observed RHI at fixed azimuth
=============================================

In a range–height indicator (RHI) scan, the antenna changes elevation at nearly constant azimuth. DOW8 recorded this scan near 030° in Illinois, USA. Compare its ray elevations and times with a :doc:`section reconstructed from several PPIs <../gallery>`.

**Data** · `DOW8 Cf/Radial file <https://raw.githubusercontent.com/openradar/open-radar-data/012b4d52fa65ef778980cfe8ebfdb77b3ab87803/data/cfrad.20211011_201733.023_to_20211011_201745.299_DOW8_RHI.nc>`_, 11 October 2021, 20:17:33–20:17:45 UTC. Open Radar Data lists no separate licence for these observations. Check with the provider before redistribution.

**Run** · Use the :doc:`full installation <../installation>` with NetCDF4 and Matplotlib. Save :download:`rhi.py </examples/cases/rhi.py>` beside the original file and run ``python rhi.py`` there.

.. figure:: /_static/cases/dow8-rhi.png
   :width: 100%
   :alt: Stronger echoes remain at low levels around 25 to 30 km and extend farther aloft around 60 to 65 km.

   DOW8, 11 October 2021, 20:17 UTC. Reflectivity factor in dBZ near azimuth 030°. Ground range and altitude above mean sea level have different scales.

Preserve the scan geometry
-------------------------------

Use xarray to decode this Cf/Radial 1.4 file, then pass ``DBZHC`` in dBZ and its coordinates to PyCWR’s ``PRD``. ``read_auto`` cannot read this file directly. Of the 160 rays, exclude 18 flagged as antenna transitions and three remaining rays below the horizon.

The radar was near 40.0148°N, 88.3318°W. Recorded positions vary by about a metre, so coordinate medians approximate a fixed site. In an RHI, ``fixed_angle`` is azimuth. Convert frequency from Hz to GHz and use inclusive start and end ray indices.

.. literalinclude:: /examples/cases/rhi.py
   :language: python

Check coverage
---------------------------

The 139 retained rays span 20:17:36–20:17:45 UTC and elevations of 0.5°–69.5°, with 1,984 gates per ray. The values returned by ``extract_rhi`` match those in the input sweep, with a maximum of 48.68 dBZ.

The plot covers 0–70 km ground range and 0–14 km altitude. Stronger echoes are concentrated at low levels around 25–30 km and extend farther aloft at 60–65 km. Blank areas may indicate unsampled elevations, missing data or values below the lower colour limit of 5 dBZ.

See :doc:`../api/prd` and :doc:`../api/draw`.
