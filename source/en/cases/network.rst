Compare two radars in a mosaic
====================================

How much do KBMX and KGWX differ at the same altitude? Interpolate each volume onto a common grid and keep both single-radar results. Measure their differences in the overlap region before interpreting the mosaic.

**Data** · Public `NOAA NEXRAD Level II observations <https://www.ncei.noaa.gov/products/radar/next-generation-weather-radar>`_ provided through Open Radar Data. Download `KBMX <https://raw.githubusercontent.com/openradar/open-radar-data/012b4d52fa65ef778980cfe8ebfdb77b3ab87803/data/KBMX20220330_235713_V06>`_ and `KGWX <https://raw.githubusercontent.com/openradar/open-radar-data/012b4d52fa65ef778980cfe8ebfdb77b3ab87803/data/KGWX20220330_235959_V06>`_ without renaming them. Credit NOAA and follow the source terms when reusing these data.

**Run** · Use the :doc:`full installation <../installation>` with Py-ART. Save :download:`network.py </examples/cases/network.py>` beside both original files and run ``python network.py`` there. The test process used about 4.2 GiB of memory at peak on Python 3.12.

.. figure:: /_static/cases/network.png
   :width: 100%
   :alt: A nearly north–south band of strong echoes lies in the western part of the mosaic. Black triangles indicate the radar sites.

   KBMX and KGWX started scanning at 23:57:13 and 23:59:59 UTC on 30 March 2022. Reflectivity factor in dBZ at 2 km above mean sea level. Axes give distances east and north in km.

Use a common grid and altitude datum
------------------------------------------

Py-ART reads both Level II files and interpolates reflectivity in dBZ separately onto surfaces 2, 4 and 6 km above mean sea level using ``Barnes2`` weights and a constant 1.5 km radius of influence. Both volumes use an azimuthal equidistant projection centred on 33.5°N, 87.55°W, with 2 km horizontal spacing. Array axes run in the order altitude, northing, easting.

PyCWR projects the radar locations onto the same plane. At each grid point, ``compose_network_volume`` selects the horizontally nearest radar with a valid value. ``count`` records how many radars have a value there. If neither has data, the output remains ``NaN``.

.. literalinclude:: /examples/cases/network.py
   :language: python

Measure differences between radars
------------------------------------------

The mosaic has shape 3 × 121 × 151. From the lowest level upward, maximum values are 57.1, 55.8 and 52.1 dBZ. At 2 km, the two radars have 7,792 grid points in common. The median absolute difference at these points is 2.9 dB.

The colour scale starts at 5 dBZ. White areas can contain missing data or echoes below 5 dBZ. The overlap calculation includes all grid points with finite values from both radars.

The scans started 166 seconds apart and both crossed midnight UTC. The calculation includes no advection correction. Beam heights, sampling volumes and observation times differ between sites, so the differences alone cannot establish a calibration bias.

See :doc:`../interp` and :doc:`../api/network`.
