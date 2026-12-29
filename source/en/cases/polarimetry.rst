Check polarimetric QC and hydrometeor classes
===========================================================

Can every gate retained by quality control be corrected for attenuation? Use the lowest X-band sweep at ZG170 to count accepted gates, valid attenuation estimates and classified gates separately.

**Data** · `ZG170 WSR-98D volume <https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD/e2e84ff12438ed4db7fbdad668aae8ac1ce446f9/Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2>`_, 29 March 2026, 06:48 UTC. CINRAD2NEXRAD lists no separate licence for the observations. Check with the provider before redistribution.

**Run** · :doc:`Install PyCWR and Matplotlib <../installation>`. Save :download:`polarimetry.py </examples/cases/polarimetry.py>` beside the original compressed file and run ``python polarimetry.py`` there.

.. figure:: /_static/cases/classification.png
   :width: 100%
   :alt: Green and cyan areas northwest of ZG170 are classified as rain and dry snow aggregates.

   ZG170, 29 March 2026, 06:48 UTC, elevation 1.8°. Axes show distances east and north in km. Colours identify categories with dimensionless codes.

Check attenuation correction
---------------------------------

The header reports 9.464 GHz, so select ``band="X"``. The first sweep has 363 rays with 973 gates each at 75 m spacing.
The default procedure uses the existing specific differential phase ``KDP`` in °/km when available. It accumulates two-way path-integrated attenuation (PIA) over each continuous segment of valid gates. The increment per gate is :math:`2\gamma\max(K_{DP},0)\,\Delta r`, with :math:`\gamma` = 0.28 dB/° and :math:`\Delta r` = 0.075 km here. Accumulation restarts after an invalid gate.

.. literalinclude:: /examples/cases/polarimetry.py
   :language: python

Of 77,932 gates with finite ``dBZ``, ``QC_MASK`` retains 64,663. Of these, 63,440 have finite ``PIA``, with a median of 1.91 dB. At the other 1,223 gates, ``KDP`` is missing and ``Zc`` retains the input ``dBZ`` value. Check ``PIA`` when evaluating corrections from ``Zc``.

At 3,469 retained gates, the copolar correlation coefficient ``CC`` exceeds its theoretical upper limit of one. Review the estimator, calibration and data encoding before using these observations quantitatively.

Interpret the classes
-----------------------------

Classification follows quality control and gives priority to ``Zc``, ``ZDRc`` and ``KDPc``. This example supplies no temperature field. The classifier scores the available variables using fuzzy membership functions. ``HCL`` holds the winning category and ``HCL_CONF`` the highest score. The scores have no probability calibration.

Ice crystals (3) and vertically oriented ice crystals (6) share a colour, as do low-density (7) and high-density (8) graupel. Read the numerical ``HCL`` codes to distinguish these classes.

Across the entire sweep, 30,981 gates fall in the rain class (2) and 14,054 in dry snow aggregates (4). The figure shows only part of the sweep. Gate counts cannot establish precipitation area at the surface. To assess the ice classifications, check beam height, a temperature profile and independent observations.

See :doc:`../api/qc_interp`, :doc:`../api/retrieve` and :doc:`../HC`.
