Read ZSE01 XAD data one sweep at a time
==============================================

The compressed file is about 11 MB. Its decoded size is 1,522,640,288 bytes. Use ``read_array`` to extract reflectivity at one elevation directly from the archive. With ``iter_sweeps``, the calculation can process one sweep at a time.

**Data** · ``Z_RADR_I_ZSE01_20220810080115_O_DOR_XAD_CAR.bin.bz2`` was supplied for validation and is unavailable for redistribution here. The generic header contains ``RSTM`` and type 1. The site code ``NADPA`` alone does not establish the antenna design. This file uses a WSR-98D variant. For type 16 phased-array records, see :doc:`../api/readers/pa`.

Check the range axis and plot a PPI
-------------------------------------

Place :download:`xad.py </examples/cases/xad.py>` beside the original file and run ``python xad.py``. The array reader returns measurements only. For the plot, the script reads the azimuth and elevation of each ray directly from the headers. The byte offsets apply only to this sample.

.. literalinclude:: /examples/cases/xad.py
   :language: python

.. figure:: /_static/cases/xad-ppi.png
   :width: 100%
   :alt: Reflectivity bands northeast and south of ZSE01 on the lowest sweep.

   ZSE01 reflectivity (dBZ) at approximately 0.90° elevation. The file name gives 10 August 2022, 08:01:15 with no confirmed time zone. The axes show distances east and north of the radar (km).

Each of the 12 sweeps has 400 rays and 14,400 gates per ray. The recorded gate spacing is 30 m. For a zero start range PyCWR places the first gate centre one spacing from the radar. All ``dBZ`` gates beyond 43.2 km are missing on all 12 sweeps. Keeping the first 1,440 gates preserves all 269,454 finite values on the first sweep. The entire volume has 2,833,746 finite values. The range axis ends at 432 km, well beyond the observed echo coverage. The colour scale starts at 5 dBZ. White areas can also contain weaker echoes. Counts use the original array.

Record lengths and quality checks
-------------------------------------

- Each ray contains 11 moments. The ray header counts one byte per gate. All moment headers and payloads use two bytes per gate. The array reader checks the moment sequence, word size and byte lengths on every ray of this layout. It returns 10 named fields. Type 23 has no mapping. The 1 GiB limit on whole-volume ``read_auto`` still applies.
- The file reports a frequency of 9,400 MHz (X band) and the task name ``VCP21D``. The start time of 17,301,504 seconds is 999 seconds later than the time on every ray (17,300,505). Both fall in 1970 if interpreted as Unix timestamps. Neither is a reliable observation time.
- The plot uses the recorded azimuths, spaced 0.9° apart despite a nominal 1° in the sweep configuration.
- Of the finite samples in each field, 1,566,853 ``CC`` values exceed 1 (55.4%) and 567,458 ``W`` values are negative (20.0%). Confirm the encoding and quality flags with the data provider before using these fields.
- ``SNRH`` contains a single finite value. Every raw ``HCL`` code is 5 and decodes to 0. This does not establish that every gate has a valid hydrometeor classification.

See :doc:`../api/io`, :doc:`../api/arrays` and :doc:`../cases/etw`.
