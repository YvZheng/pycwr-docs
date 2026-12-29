Check sweeps and range gates
====================================

The Nanjing file records 11 sweeps, but ``read_auto`` returns nine in the ``PRD`` object. Check the sampling times and ranges before comparing reflectivity and radial velocity gate by gate.

**Data** · `Nanjing Z9250 SAB volume <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_, 1 July 2016, 00:10–00:16 UTC. PyRadar lists no separate licence for the observations. Check with the provider before redistribution.

**Run** · Use the :doc:`base installation <../installation>`. Save :download:`volume.py </examples/cases/volume.py>` beside the original file and run ``python volume.py`` there.

From recorded sweeps to PRD
--------------------------------

Use ``SABBaseData`` to inspect ray times in this format. List the moments in each recorded sweep with ``iter_sweeps`` and compare with the result of ``read_auto``.

.. literalinclude:: /examples/cases/volume.py
   :language: python

The radar recorded reflectivity and Doppler moments successively at the same nominal elevation of 0.5°. The table includes only the two requested fields. Shapes are rays × gates per ray.

The SAB ray header gives a day number relative to 1970 and milliseconds since midnight, with no time zone. The Nanjing examples interpret these times as UTC. The first ray at 00:10:05.352 falls in the same minute as the file name time of 00:10:00. Agreement alone cannot establish the time zone.

.. list-table::
   :header-rows: 1

   * - File index
     - Time span (UTC)
     - Field
     - Shape
   * - 0
     - 00:10:05.352–00:10:37.131
     - ``dBZ``
     - 366 × 460
   * - 1
     - 00:10:37.699–00:11:09.767
     - ``V``
     - 370 × 920

The first four sweeps form two pairs of split cuts. For each Doppler ray, ``read_auto`` selects reflectivity at the closest azimuth. Pairing reduces 4,046 rays to 3,313. The first time coordinate in the paired volume, 00:10:37.699, belongs to the Doppler scan. Recover the original reflectivity times from the file.

Which gates can be compared?
--------------------------------

The two first-gate offsets in the SAB headers decode as 0 m and −375 m. For nonpositive offsets PyCWR places the first gate centre one spacing from the radar. Here the first reflectivity and velocity gate centres lie at 1,000 m and 250 m respectively. The ranges quoted below follow that convention.

``range_mode="native"`` retains the range coordinates of each field. After pairing, ``dBZ`` has shape 370 × 460 with 99,990 finite values. Its last gate centre lies at 460 km slant range. The last of the 370 × 920 velocity gates lies at just 230 km. The same column index selects different ranges.

Of the 340,400 velocity gates, 182,266 have finite values, 23,145 fall below threshold and 134,989 are range folded. The last two categories both decode to ``NaN``. Use their separate flags when counting them. Filling them with zero would imply a measured velocity.

See :doc:`../data_structure` and :doc:`../api/io`, or :doc:`locate the strongest echo <geometry>`.
