二进制记录定义
===============

``pycwr.io.BaseDataProtocol`` 中的类描述字段名称、偏移和数据类型。块位置与长度均为整数字节数，文件头偏移从解压后文件的第 0 字节算起。以下示例在 :doc:`南京站数据 <../../gallery>` 目录运行。脚本按文件大小判断 SAB 布局，其余调用仅检查格式定义。读取观测值请用 :doc:`../io`。

:download:`下载 readers_layout.py </examples/api/readers_layout.py>`

.. literalinclude:: /examples/api/readers_layout.py
   :language: python

SAB 定长记录
----------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SABProtocol

.. py:function:: record_layout(size, data=None)

   ``size`` 为解压后总字节数（正整数），``data`` 为可选的完整二进制缓冲区。返回（记录字节数，格式族）元组，依次检查 ``(2432, "SAB")``、``(4132, "CB")``、``(3132, "SC")``。最后一种与下文的 SC/CD 记录结构不同。

   若总长度能被多个候选记录长度整除，省略 ``data`` 将返回首个匹配项。传入 ``data`` 后，要求候选布局的每条径向在偏移 14 字节处的两字节小端标志均为 1。长度不匹配或标志未能确定唯一布局时抛出 ``ValueError``。

.. py:class:: SABFormat()

   构造 :doc:`sab` 径向头与物理量布局。

.. py:method:: SABFormat.RadialHeader()

   返回字段名与二进制格式代码组成的元组序列。

.. py:method:: SABFormat.RadialData(rnumber, vnumber)

   ``rnumber``、``vnumber`` 分别为反射率和多普勒距离库数（整数）。返回顺序容纳 ``dBZ``、``V``、``W`` 三组无符号字节数组的 ``numpy.dtype``。实际数据位置应按记录头中的指针确定。

.. py:attribute:: SABFormat.RadialHeaderSize
                  SABFormat.InfSize

   径向头长 128 字节。各物理量指针以径向内偏移 28 字节处为基准，换算成相对于径向起点的偏移量时需加 ``InfSize`` （28 字节）。

WSR-98D 记录
--------------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.WSR98DProtocol

.. py:class:: WSR98DFormat()

   构造 :doc:`wsr98d` 的文件头、径向头和物理量头布局。

.. py:method:: WSR98DFormat.RadialHeader()
               WSR98DFormat.RadialData()

   分别返回径向头、物理量头的（字段名，格式代码）元组序列。``RadialData`` 描述物理量头，实际观测数组的字长应从 ``BinLength`` 读取。

.. py:attribute:: WSR98DFormat.BaseDataHeader

   按块名索引的字典，含文件头字段定义和配置块的 ``numpy.dtype``。

.. py:attribute:: WSR98DFormat.flag2Product

   物理量编号到程序字段名的字典，如 2 对应 ``dBZ``。

.. py:attribute:: WSR98DFormat.GenericHeaderBlockPos
                  WSR98DFormat.SiteConfigurationBlockPos
                  WSR98DFormat.TaskConfigurationBlockPos

   通用头、站点配置、任务配置的起始偏移依次为 0、32、160。

.. py:attribute:: WSR98DFormat.CutConfigurationBlockPos

   首个扫描层配置起始偏移为 416。

.. py:attribute:: WSR98DFormat.CutConfigurationBlockSize
                  WSR98DFormat.RadialHeaderBlockSize
                  WSR98DFormat.MomentHeaderBlockSize

   单层配置、径向头、物理量头长度依次为 256、64、32 字节。

PA 记录
---------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.PAProtocol

.. py:class:: PAFormat()

   构造 :doc:`pa` 的文件头、径向头和物理量头布局。

.. py:method:: PAFormat.RadialHeader()
               PAFormat.RadialData()

   分别返回径向头、物理量头的（字段名，格式代码）元组序列。``RadialData`` 描述物理量头，实际观测数组的字长应从 ``BinLength`` 读取。

.. py:attribute:: PAFormat.BaseDataHeader

   按块名索引的字典，含文件头字段定义和配置块的 ``numpy.dtype``。

.. py:attribute:: PAFormat.flag2Product

   物理量编号到程序字段名的字典，如 2 对应 ``dBZ``。

.. py:attribute:: PAFormat.GenericHeaderBlockPos
                  PAFormat.SiteConfigurationBlockPos
                  PAFormat.TaskConfigurationBlockPos

   通用头、站点配置、任务配置的起始偏移依次为 0、32、160。

.. py:attribute:: PAFormat.BeamConfigurationBlockPos
                  PAFormat.BeamConfigurationBlockSize

   波束配置起点为 416，每块 640 字节。扫描层配置紧接最后一块波束配置。

.. py:attribute:: PAFormat.CutConfigurationBlockSize
                  PAFormat.RadialHeaderBlockSize
                  PAFormat.MomentHeaderBlockSize

   单层配置、径向头、物理量头长度依次为 256、128、32 字节。

CC 记录
---------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.CCProtocol

.. py:class:: CCFormat()

   构造 :doc:`cc` 的体积扫描头与径向数据布局。

.. py:method:: CCFormat.RadialData(radialnumber)

   ``radialnumber`` 在此表示距离库数（整数）。返回含 ``dBZ``、``V``、``W`` 三个有符号 16 位整数数组的 ``numpy.dtype``。阿克苏样本每个物理量 500 库，共 3,000 字节。

.. py:attribute:: CCFormat.BaseDataHeader

   按头部区块名索引的字段及扫描配置定义字典。

.. py:attribute:: CCFormat.BaseDataHeaderSize
                  CCFormat.PerRadialSize

   文件头长 1024 字节，每条径向记录长 3000 字节。

.. py:attribute:: CCFormat.HeaderSize1_pos
                  CCFormat.CutSize_pos
                  CCFormat.HeaderSize2_pos

   第一观测参数块、扫描层配置区和第二观测参数块起始偏移分别为 0、218、878。

.. py:attribute:: CCFormat.HeaderSize1
                  CCFormat.CutSize
                  CCFormat.HeaderSize2

   上述三个区块的长度分别为 218、660、146 字节。

SC 记录
---------------

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SCProtocol

.. py:class:: SCFormat()

   构造 :doc:`sc` 的体积扫描头、径向头与逐库数据布局。

.. py:method:: SCFormat.RadialHeader()

   返回起止方位角与仰角的编码定义元组。径向头长 8 字节，余下 3,992 字节最多容纳 998 个距离库。

.. py:method:: SCFormat.RadialData()

   返回单个距离库的 ``numpy.dtype``，顺序为 ``dBZ``、``V``、``dBT``、``W``，各占一个无符号字节。

.. py:attribute:: SCFormat.BaseDataHeader

   站址、性能、观测和逐层配置的字段定义字典。

.. py:attribute:: SCFormat.BaseDataHeaderSize
                  SCFormat.PerRadialSize

   文件头长 1024 字节，每条径向记录长 4000 字节。

.. py:attribute:: SCFormat.RadarSitePos
                  SCFormat.RadarPerformanceParamPos

   站点和雷达性能参数起始偏移分别为 0、170。

.. py:attribute:: SCFormat.RadarObserationParamPos_1
                  SCFormat.LayerParamPos
                  SCFormat.RadarObserationParamPos_2

   两个观测参数块和中间的逐层配置按文件顺序起始于 201、217、847。属性名保留源码拼写。

:doc:`../readers` · :doc:`../io`
