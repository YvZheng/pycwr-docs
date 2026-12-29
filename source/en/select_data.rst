Select fields and gates
==============================================

The ``range`` coordinate is slant range along the beam in metres. Use the ZG170 sample from :doc:`quickstart` to subset the first sweep by range and check the polarimetric measurements.

Extract the first 40 km
-----------------------

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   sweep = radar.fields[0]
   dbz = radar.get_sweep_field(0, "dBZ", range_mode="aligned")
   near = dbz.sel(range=slice(0, 40_000))
   print(near.shape, near.range[-1].item())
   print(int((sweep["CC"] > 1).sum()))
   print(radar.scan_info[["fixed_angle", "nyquist_velocity"]])

The first line reads ``(363, 533) 39975.0``. Each ray retains 533 gates. The first and last gate centres are at slant ranges of 75 m and 39,975 m.

The field ``sweep["dBZ"]`` shares the ``aligned`` range grid used here. Select ``range_mode="native"`` to keep native coverage or pass ``sort_by_azimuth=True`` to sort by azimuth.

In ``scan_info``, ``fixed_angle`` gives the nominal fixed angle in degrees and ``nyquist_velocity`` the Nyquist velocity in m/s. For sweep 0 these are about 1.8° and 31.59 m/s. The elevation recorded for each ray is about 1.73°, available in ``sweep.elevation``.

- Site and instrument parameters include ``longitude`` and ``latitude`` in degrees, ``altitude`` in metres and ``frequency`` in GHz.
- Scan parameters include ``scan_type``, volume ``start_time`` and ``end_time`` in UTC, ``rays_per_sweep`` and ``unambiguous_range`` in metres.

Field names
------------

Common WSR-98D fields are listed below. Names are case-sensitive. In Py-ART, ``dBT`` maps to ``total_power`` and still represents unfiltered radar reflectivity in dBZ. See :doc:`glossary`.

.. list-table::
   :header-rows: 1
   :widths: 20 62 18

   * - Field
     - Quantity
     - Unit
   * - ``dBT``
     - Unfiltered radar reflectivity factor
     - dBZ
   * - ``dBZ``
     - Filtered radar reflectivity factor
     - dBZ
   * - ``V``
     - Radial velocity
     - m/s
   * - ``W``
     - Spectrum width
     - m/s
   * - ``ZDR``
     - Differential reflectivity
     - dB
   * - ``CC``
     - Copolar correlation coefficient magnitude
     - 1
   * - ``PhiDP``
     - Differential phase
     - °
   * - ``KDP``
     - Specific differential phase
     - °/km
   * - ``SNRH``
     - Horizontal signal-to-noise ratio
     - dB
   * - ``SNRV``
     - Vertical signal-to-noise ratio
     - dB

In this sweep, 3,556 gates have ``CC`` above 1, with a maximum near 1.05. The theoretical magnitude lies between 0 and 1. Check the estimator, calibration and encoding before quantitative use. Also check for phase wrapping before deriving ``KDP`` from ``PhiDP``.

``HCL`` identifies a hydrometeor class and ``CF`` a clutter flag. The fields ``Zc``, ``Vc``, ``Wc``, ``ZDRc`` and ``KDPc`` are corrected counterparts of ``dBZ``, ``V``, ``W``, ``ZDR`` and ``KDP``, respectively. Use ``radar.available_fields(sweep=0)`` to check availability and verify the correction method before use.
