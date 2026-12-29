Binary record layouts
=====================

The classes in ``pycwr.io.BaseDataProtocol`` describe field names, offsets and data types. Positions and sizes are integer byte counts. Header offsets start at byte zero of the uncompressed file. Run the script in the :doc:`Nanjing sample directory <../../gallery>`. It uses file size to identify the SAB layout and inspects the other definitions without opening sample files. Use :doc:`../io` to read observations.

:download:`Download readers_layout.py </examples/api/readers_layout.py>`

.. literalinclude:: /examples/api/readers_layout.py
   :language: python

SAB records
---------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SABProtocol

.. py:function:: record_layout(size, data=None)
   :no-index:

   Pass the positive uncompressed byte count as ``size`` and optionally the complete binary buffer as ``data``. The result is a pair of record length and family. Candidates in order are ``(2432, "SAB")``, ``(4132, "CB")`` and ``(3132, "SC")``. The last differs from the SC/CD layout below.

   If multiple lengths divide the file size, omitting ``data`` selects the first matching length. With ``data``, each ray in the selected layout must have the little-endian two-byte flag 1 at offset 14. Unsupported sizes and unresolved layouts raise ``ValueError``.

.. py:class:: SABFormat()
   :no-index:

   Describe the header and moment blocks of a :doc:`sab` ray.

.. py:method:: SABFormat.RadialHeader()
   :no-index:

   Return an ordered tuple of field names paired with binary format codes.

.. py:method:: SABFormat.RadialData(rnumber, vnumber)
   :no-index:

   Pass integer gate counts for reflectivity and Doppler moments as ``rnumber`` and ``vnumber``. Return a ``numpy.dtype`` with sequential unsigned-byte arrays for ``dBZ``, ``V`` and ``W``. Use the header pointers to locate the actual data.

.. py:attribute:: SABFormat.RadialHeaderSize
                  SABFormat.InfSize
   :no-index:

   The ray header occupies 128 bytes. Moment pointers are relative to byte 28 of the ray. Add ``InfSize`` (28 bytes) to obtain the offset from the start of the ray.

WSR-98D records
---------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.WSR98DProtocol

.. py:class:: WSR98DFormat()
   :no-index:

   Describe the file, ray and moment headers of :doc:`wsr98d`.

.. py:method:: WSR98DFormat.RadialHeader()
               WSR98DFormat.RadialData()
   :no-index:

   Return ordered (name, format code) tuples for a ray header and a moment header respectively. ``RadialData`` describes the moment header. Read ``BinLength`` for the actual gate word size.

.. py:attribute:: WSR98DFormat.BaseDataHeader
   :no-index:

   Dictionary of header fields and configuration block dtypes keyed by block name.

.. py:attribute:: WSR98DFormat.flag2Product
   :no-index:

   Mapping from integer moment codes to field names, for example 2 to ``dBZ``.

.. py:attribute:: WSR98DFormat.GenericHeaderBlockPos
                  WSR98DFormat.SiteConfigurationBlockPos
                  WSR98DFormat.TaskConfigurationBlockPos
   :no-index:

   Generic, site and task header offsets are 0, 32 and 160 respectively.

.. py:attribute:: WSR98DFormat.CutConfigurationBlockPos
   :no-index:

   The first sweep configuration begins at offset 416.

.. py:attribute:: WSR98DFormat.CutConfigurationBlockSize
                  WSR98DFormat.RadialHeaderBlockSize
                  WSR98DFormat.MomentHeaderBlockSize
   :no-index:

   Sweep configuration, ray and moment header sizes are 256, 64 and 32 bytes respectively.

PA records
---------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.PAProtocol

.. py:class:: PAFormat()
   :no-index:

   Describe the file, ray and moment headers of :doc:`pa`.

.. py:method:: PAFormat.RadialHeader()
               PAFormat.RadialData()
   :no-index:

   Return ordered (name, format code) tuples for a ray header and a moment header respectively. ``RadialData`` describes the moment header. Read ``BinLength`` for the actual gate word size.

.. py:attribute:: PAFormat.BaseDataHeader
   :no-index:

   Dictionary of header fields and configuration block dtypes keyed by block name.

.. py:attribute:: PAFormat.flag2Product
   :no-index:

   Mapping from integer moment codes to field names, for example 2 to ``dBZ``.

.. py:attribute:: PAFormat.GenericHeaderBlockPos
                  PAFormat.SiteConfigurationBlockPos
                  PAFormat.TaskConfigurationBlockPos
   :no-index:

   Generic, site and task header offsets are 0, 32 and 160 respectively.

.. py:attribute:: PAFormat.BeamConfigurationBlockPos
                  PAFormat.BeamConfigurationBlockSize
   :no-index:

   Beam configuration starts at 416 with 640 bytes per block. Sweep configuration follows the last beam block.

.. py:attribute:: PAFormat.CutConfigurationBlockSize
                  PAFormat.RadialHeaderBlockSize
                  PAFormat.MomentHeaderBlockSize
   :no-index:

   Sweep configuration, ray and moment header sizes are 256, 128 and 32 bytes respectively.

CC records
---------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.CCProtocol

.. py:class:: CCFormat()
   :no-index:

   Describe the volume header and ray data of :doc:`cc`.

.. py:method:: CCFormat.RadialData(radialnumber)
   :no-index:

   Here ``radialnumber`` is an integer gate count. Return a ``numpy.dtype`` containing signed 16-bit arrays for ``dBZ``, ``V`` and ``W``. The Aksu example has 500 gates per moment, occupying 3,000 bytes in total.

.. py:attribute:: CCFormat.BaseDataHeader
   :no-index:

   Dictionary of field descriptions and sweep layouts indexed by header block.

.. py:attribute:: CCFormat.BaseDataHeaderSize
                  CCFormat.PerRadialSize
   :no-index:

   The file header is 1,024 bytes and each record is 3,000 bytes.

.. py:attribute:: CCFormat.HeaderSize1_pos
                  CCFormat.CutSize_pos
                  CCFormat.HeaderSize2_pos
   :no-index:

   Offsets of the first observation block, sweep configurations and second observation block are 0, 218 and 878.

.. py:attribute:: CCFormat.HeaderSize1
                  CCFormat.CutSize
                  CCFormat.HeaderSize2
   :no-index:

   Those three blocks occupy 218, 660 and 146 bytes respectively.

SC records
---------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SCProtocol

.. py:class:: SCFormat()
   :no-index:

   Describe volume, ray and gate layouts of :doc:`sc`.

.. py:method:: SCFormat.RadialHeader()
   :no-index:

   Return a tuple describing the initial and final azimuths and elevations. The ray header occupies 8 bytes. The remaining 3,992 bytes hold up to 998 gates.

.. py:method:: SCFormat.RadialData()
   :no-index:

   Return a ``numpy.dtype`` for one gate. The fields ``dBZ``, ``V``, ``dBT`` and ``W`` each occupy one unsigned byte, in that order.

.. py:attribute:: SCFormat.BaseDataHeader
   :no-index:

   Dictionary describing site, instrument, observation and sweep metadata.

.. py:attribute:: SCFormat.BaseDataHeaderSize
                  SCFormat.PerRadialSize
   :no-index:

   The file header is 1,024 bytes and each ray record is 4,000 bytes.

.. py:attribute:: SCFormat.RadarSitePos
                  SCFormat.RadarPerformanceParamPos
   :no-index:

   The site and performance blocks begin at offsets 0 and 170.

.. py:attribute:: SCFormat.RadarObserationParamPos_1
                  SCFormat.LayerParamPos
                  SCFormat.RadarObserationParamPos_2
   :no-index:

   The first observation block, sweep configuration and second observation block begin at 201, 217 and 847 respectively. The API retains the original spelling.

:doc:`../readers` · :doc:`../io`
