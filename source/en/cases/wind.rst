Test a VAD wind retrieval
=======================================

If horizontal wind is nearly uniform around a range ring, radial velocity should vary approximately sinusoidally with azimuth. Test that assumption at 20 km slant range on the lowest Nanjing sweep.

**Data** · `Nanjing Z9250 SAB volume <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_, 1 July 2016, 00:10–00:11 UTC. PyRadar lists no separate licence for the observations. Check with the provider before redistribution.

**Run** · :doc:`Install PyCWR and Matplotlib <../installation>`. Save :download:`wind.py </examples/cases/wind.py>` beside the original file and run ``python wind.py`` there.

.. figure:: /_static/cases/vad.png
   :width: 100%
   :alt: A first harmonic fit to the observed radial velocities at 20 km shows a large departure in the southwest sector.

   Nanjing, 1 July 2016, 00:10–00:11 UTC, nominal elevation 0.5°. Blue dots show observed radial velocities in m/s and the orange line the VAD fit.

Estimate horizontal components
----------------------------------

The velocity azimuth display (VAD) method fits a first harmonic on each range ring. Let :math:`A` be azimuth clockwise from north and :math:`e` elevation. The eastward and northward wind components are :math:`u` and :math:`v`, and :math:`c` is a constant radial velocity offset.

.. math::

   V_r = (u\sin A + v\cos A)\cos e + c

Run ``retrieve_vad`` out to 40 km and select the ring at 20 km. Reconstruct radial velocities from the fitted components to check the root mean square error independently.

.. literalinclude:: /examples/cases/wind.py
   :language: python

Evaluate the fit
-----------------------------

At this range, 361 of 370 rays have finite velocities, with 356.1° azimuth coverage. PyCWR uses iterative Huber weighting. The fitted components are 3.63 m/s eastward and 8.48 m/s northward. The root mean square error in radial velocity is 3.03 m/s.

Observed velocities lie systematically above the fit between about 220° and 250°. Even with nearly complete azimuth coverage, a single horizontal vector misses local variations. This example takes ``V`` directly without dealiasing. Check for aliasing and nonmeteorological echoes before interpreting the residuals. The retrieved wind represents the sampled ring above ground.

**Reference** · Browning, K. A., and R. Wexler, 1968. The determination of kinematic properties of a wind field using Doppler radar. *Journal of Applied Meteorology*, **7**, 105–113.

See :doc:`../VR` and :doc:`../api/wind`.
