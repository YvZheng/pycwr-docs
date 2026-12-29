Frequently asked questions
====================================

Why does my .bin file fail to open?
-----------------------------------------------

Check that the file contains :doc:`radar base data <data_read>`, then verify file size and archive integrity. Derived operational products can also end in ``.bin``. The base data readers cannot open them.

The radar model alone does not identify the format. For example, the :doc:`Z9240 SC radar file <cases/sc>` uses fixed 3,132-byte SAB records. Use ``read_auto`` or ``read_SAB`` for that sample. The separate ``read_SC`` reader handles SC/CD 1.0 files.

Why are the coordinates missing?
-----------------------------------------------

SAB records contain no site coordinates. The reader extracts the site ID from the filename and looks it up in the station table. If the lookup fails and you have not supplied a complete site location, the reader warns and leaves unknown coordinates and frequency as ``NaN``.

Keep the original filename and check ``radar.summary()["site"]``. Read the file again with verified longitude ``station_lon`` and latitude ``station_lat`` in degrees and antenna altitude ``station_alt`` in metres. Verify the frequency separately for band-dependent calculations.

Why is velocity missing in the first sweep?
-------------------------------------------------------

Use ``radar.available_fields(sweep=0)`` for the first sweep and change the index to inspect the others. Some scan strategies collect reflectivity and Doppler measurements separately. A ``PRD`` can pair these sweeps, while ``iter_sweeps`` retains acquisition order. See :doc:`cases/volume`.

If ``V`` is present but contains ``NaN``, check flags for signals below threshold and for range folding. A missing value cannot be interpreted as zero velocity.

Why is read_array missing?
-----------------------------------------------

Check ``sys.executable`` and ``pycwr.__file__``. Reinstall PyCWR 1.1.0 in the same environment and restart the Python session. See :doc:`installation`.

Why did no plot window appear?
-----------------------------------------------

The :doc:`quickstart` uses ``save="ppi.png"`` to write an image in the current working directory. For interactive plots on a desktop, pass ``show=True``. For batch processing on a server, use the Matplotlib Agg backend.
