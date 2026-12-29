Hydrometeor classification
====================================================

The classifier scores candidate hydrometeor classes using polarimetric signatures for the selected radar band. A temperature field matched to the observation time and location can help separate ice and liquid phases.

Run this example on the first sweep of the X-band ZG170 volume from :doc:`quickstart`. It uses the input fields directly, without an external temperature profile or a prior attenuation correction.

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   hcl = radar.classify_hydrometeors(
       sweeps=[0], band="X", inplace=False, confidence_field="HCL_CONF",
   )
   classes = hcl.fields[0]["HCL"]
   print(int(classes.count()), int((classes == 2).sum()))
   print(classes.attrs["flag_meanings"])

Interpret the fields
--------------------

The classifier assigns a class to 69,681 gates, including 22,617 labelled rain (ID 2). Gate counts cannot be converted directly to precipitation area because projected gate area varies with range.

- ``HCL`` stores discrete class IDs. Match ``flag_values`` to ``flag_meanings``, preserve missing values and avoid averaging the IDs.
- ``HCL_CONF`` is the highest fuzzy membership score among the candidate classes. It has no probability calibration. Even a score close to 1 requires checks on input quality. This sample contains :doc:`correlation coefficients outside the theoretical range <select_data>`.
- The default palette uses one colour for ice crystals (3) and vertical ice (6), and another shared colour for low- and high-density graupel (7 and 8). Read the ``HCL`` values to distinguish these classes.

With a suitable sounding or model profile, pass one-dimensional ``profile_height`` and ``profile_temperature`` arrays of equal length. The defaults assume altitude in metres above mean sea level and temperature in °C. Set ``temperature_field="HCL_T"`` to retain the gate temperatures. Without temperature data, the classifier omits this term.

The classifier prefers corrected ``Zc``, ``ZDRc`` and ``KDPc`` fields when available. See :doc:`cases/polarimetry` for classification after quality control. The array function ``pycwr.retrieve.classify_hydrometeors`` and volume method ``radar.add_hydrometeor_classification`` are documented in :doc:`api/retrieve`.
