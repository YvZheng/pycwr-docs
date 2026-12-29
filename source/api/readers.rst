逐径向记录与文件头
==================

日常分析直接使用 :doc:`io`。检查扫描层配对、记录边界或原始编码时，先读 ``BaseData`` 类，再使用对应的 ``2NRadar`` 类构造 :doc:`PRD <prd>`。底层类保留文件结构，不宜假设不同格式的同名属性采用相同单位。

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 文件结构
     - 判断依据
   * - :doc:`readers/wsr98d`
     - ``RSTM`` 通用头，基数据类型为 1。类型 2 表示产品。
   * - :doc:`readers/sab`
     - 文件无独立站址头，按径向定长记录排列。核对文件名中的站号。
   * - :doc:`readers/cc`
     - 1024 字节头，径向长 3000 字节。
   * - :doc:`readers/sc`
     - 1024 字节头，径向长 4000 字节。
   * - :doc:`readers/pa`
     - 类型 16，含独立波束配置和扫描层配置。
   * - :doc:`readers/layouts`
     - 检查字段偏移、字节数及 NumPy 数据类型。

核对原始层与配对层
------------------

从 :doc:`入门教程 <../quickstart>` 获取 ZG170 标准格式基数据，从 :doc:`南京观测案例 <../gallery>` 获取 Z9250 的 SAB 文件。保留原文件名，在资料目录运行脚本。

:download:`下载 readers.py </examples/api/readers.py>`

.. literalinclude:: /examples/api/readers.py
   :language: python

南京原始记录有 11 个扫描层、4046 条径向。第 0、2 层只含雷达反射率因子，分别与第 1、3 层的多普勒观测配对。配对后有 9 个扫描层、3313 条径向。原始首条径向为 2016 年 7 月 1 日 00:10:05.352 UTC，配对后首条径向为 00:10:37.699 UTC。ZG170 则保留原有的 5 层、1815 条径向。

兼容名称
---------------

保留历史大小写和拼写以支持已有脚本。下面的检查比较原名与现名的输出，无需调用手动配对方法。

:download:`下载 readers_legacy.py </examples/api/readers_legacy.py>`

.. toctree::
   :hidden:
   :maxdepth: 1

   readers/wsr98d
   readers/sab
   readers/cc
   readers/sc
   readers/pa
   readers/layouts
