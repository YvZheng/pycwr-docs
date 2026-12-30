Read data
=======================

PyCWR uses **WSR-98D** for China’s standard weather radar base data format. The ``.bz2`` suffix indicates compression. See :doc:`cases/wsr98d`.

To inspect a volume and its site metadata, use ``read_auto``. It recognises WSR-98D, SAB, CC, SC and PA base data and returns a ``PRD`` volume. Use ``read_array`` for a single field in one sweep. Both readers expect base data and cannot read derived operational products.

Recommended entrypoint
-------------------------------------

Run these examples in order in the directory containing the ZG170 sample from :doc:`quickstart`. Keep its filename and compression.

.. code-block:: python

   from pycwr.io import read_auto

   path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
   radar = read_auto(path)
   print(radar.summary()["site"])
   print(radar.available_fields(sweep=0))

.. _what-read-auto-does:

.. _call-signature:

.. _parameter-notes:

Check site and scan metadata
--------------------------------------

ZG170 is near 113.011°E, 23.145°N at an altitude of about 100 m. Sweeps are numbered from zero. The first sweep has eight fields, including reflectivity ``dBZ``, radial velocity ``V`` and spectrum width ``W``.

- ``filename`` accepts a path or a seekable binary stream. Input may be uncompressed, gzip, bzip2 or a ZIP archive containing one file.
- ``station_lon`` and ``station_lat`` set longitude and latitude in degrees, positive east and north. ``station_alt`` sets the antenna altitude in metres.
- ``effective_earth_radius`` sets the effective Earth radius for beam geometry in metres.

SAB records contain no site coordinates. If the filename and station table cannot resolve the site and the supplied coordinates are incomplete, the reader warns and leaves unspecified values as ``NaN``. :doc:`Verify the site <questions>` before mapping or compositing.

Format-specific readers
---------------------------------

Use ``read_WSR98D``, ``read_SAB``, ``read_CC``, ``read_SC`` or ``read_PA`` for a known record layout. Each returns a ``PRD``. This WSR-98D example reads 5 sweeps and 1,815 rays from ZG170.

.. code-block:: python

   from pycwr.io import read_WSR98D

   volume = read_WSR98D(path)
   print(volume.nsweeps, volume.nrays)

A radar model can produce more than one format. The :doc:`Z9240 SC radar sample <cases/sc>` uses fixed 3,132-byte SAB records. Read it with ``read_auto`` or ``read_SAB``. The ``read_SC`` reader handles SC/CD 1.0 volumes with a 1,024-byte header and 4,000-byte ray records.

The :doc:`ZSE01 XAD volume <cases/xad>` uses a variant of the WSR-98D ray length convention. Read it with ``read_array`` or ``iter_sweeps``. Its decoded size exceeds the whole-volume limit.

Working with Py-ART
-------------------------------

The converter prefers the external Py-ART ``Radar`` class when installed. It can return a bundled compatibility object when the external library is unavailable. See :doc:`save_data` for a strict conversion that requires external Py-ART.

.. code-block:: python

   pyart_radar = radar.to_pyart_radar()
   print(pyart_radar.nrays)

Read selected arrays
----------------------------------

For WSR-98D PPI and fixed-record SAB data, the array readers decode sweeps in acquisition order without station lookup or geographic projection. First select reflectivity gate centres within 40 km slant range on sweep 0. Then read full-range reflectivity and radial velocity sweep by sweep.

.. code-block:: python

   from pycwr import iter_sweeps, read_array

   dbz = read_array(path, "dBZ", sweep=0, max_range_km=40)
   print(dbz.shape, dbz.dtype)

   for index, fields in enumerate(iter_sweeps(path, fields=["dBZ", "V"])):
       print(index, {key: data.shape for key, data in fields.items()})

The first array prints ``(363, 533) float32``. Its dimensions are ray and range gate. Values are in physical units, with ``NaN`` for missing gates. Reading only the first sweep cannot establish the integrity of the whole file.

For ZG170, ``iter_sweeps`` yields five dictionaries, each containing two arrays of shape ``(363, 973)``. Other files may have different gate counts per field. Absent fields are omitted. A ``PRD`` can pair separate reflectivity and Doppler sweeps, so its indices may differ from file sweep indices.

.. _related-pages:

See :doc:`data_structure`, :doc:`api/io` and :doc:`api/prd`.
