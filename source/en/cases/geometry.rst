Locate the strongest low-level echo
===========================================

Find the gate with the largest reflectivity factor on Nanjing’s nominal 0.5° PPI. Plot its centre in geographic coordinates and check the offset from the radar and the height above sea level.

**Data** · `Nanjing Z9250 SAB volume <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_, 1 July 2016, 00:10 UTC. PyRadar lists no separate licence for the observations. Check with the provider before redistribution.

**Run** · Use the :doc:`full installation <../installation>` with Cartopy. Save :download:`geometry.py </examples/cases/geometry.py>` beside the original file and run ``python geometry.py`` there.

.. figure:: /_static/cases/peak.png
   :width: 100%
   :alt: The open circle lies slightly south of due east from the black triangle on a Mercator map.

   Nanjing, 1 July 2016, 00:10 UTC. Reflectivity factor in dBZ at 0.5°. The triangle marks the radar and the circle the gate with the largest value.

From range gates to a map
-------------------------------

``np.nanargmax`` locates the maximum over the first sweep, ignoring missing data. ``peak.range`` is slant range and ``peak.z`` is altitude above mean sea level.
A radar-centred azimuthal equidistant projection gives eastward and northward offsets. The display uses a Mercator projection. The markers take longitude and latitude, with ``transform`` specifying the input coordinate system.

.. literalinclude:: /examples/cases/geometry.py
   :language: python

Position and uncertainty
-------------------------------

The maximum is 63 dBZ at a slant range of 28 km and an estimated altitude of 378 m. The gate centre lies near 118.996°E, 32.168°N, about 27.90 km east and 2.38 km south of the radar.

For this SAB file, PyCWR obtains the site position and antenna altitude from its station table. The original reflectivity ray has azimuth 94.4824° and elevation 0.4395°. After sweep pairing, the gate uses the Doppler ray coordinates (94.8779°, 0.3955°). The 378 m estimate uses this paired elevation and the default 4/3 Earth radius model. The station coordinates, beamwidth and :doc:`azimuth matching between split cuts <volume>` limit positional accuracy. The extra digits help reproduce the calculation.

See :doc:`../api/coordinates`, :doc:`../api/draw` and :doc:`../glossary`.
