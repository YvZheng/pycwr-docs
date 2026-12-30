双站拼图与重叠区差异
===================================

在两部雷达都能观测到的区域，雷达反射率因子相差多少？先将 KBMX 和 KGWX 两站的体扫分别插值到同一网格，在相同海拔高度逐点比较两站的结果，再生成双站拼图。

**资料**　`NOAA NEXRAD Level II 公开资料 <https://www.ncei.noaa.gov/products/radar/next-generation-weather-radar>`_，由 Open Radar Data 提供样本。下载 `KBMX <https://raw.githubusercontent.com/openradar/open-radar-data/012b4d52fa65ef778980cfe8ebfdb77b3ab87803/data/KBMX20220330_235713_V06>`_ 和 `KGWX <https://raw.githubusercontent.com/openradar/open-radar-data/012b4d52fa65ef778980cfe8ebfdb77b3ab87803/data/KGWX20220330_235959_V06>`_，保留文件名。引用或再利用时请注明 NOAA 来源并遵守原资料使用条款。

**运行**　按 :doc:`../installation` 安装含 Py-ART 的完整依赖。将 :download:`network.py </examples/cases/network.py>` 与两个原文件放在同一目录，运行 ``python network.py``。本例在 Python 3.12 下实测进程峰值内存约 4.2 GiB。

.. figure:: /_static/cases/network.png
   :width: 100%
   :alt: 海拔 2 km 的双站雷达拼图中，西侧有一条近南北向的强回波带，黑色三角形表示雷达站。

   2022 年 3 月 30 日，KBMX 与 KGWX 分别于 23:57:13 和 23:59:59 UTC 开始体扫。海拔 2 km 的雷达反射率因子（dBZ），横轴向东、纵轴向北，单位为 km。

统一坐标和高度
-------------------------

Py-ART 解码两站的 Level II 文件，采用 ``Barnes2`` 权重和 1.5 km 固定影响半径，分别将以 dBZ 表示的观测值插值到海拔 2、4、6 km 三层。方位等距投影中心为 33.5°N、87.55°W，水平网格间距 2 km。两个数组的轴顺序均为高度、南北、东西。

PyCWR 将两站的位置投影到同一平面。对每个格点，``compose_network_volume`` 从能提供有效数据的雷达中选取水平距离最近的一部。``count`` 记录每个格点有多少部雷达提供了有效数据。两站都缺测时，拼图保留 ``NaN``。

.. literalinclude:: /examples/cases/network.py
   :language: python

量化站间差异
-------------------------

拼图数组的形状为 3 × 121 × 151。海拔 2、4、6 km 各层的最大值分别为 57.1、55.8 和 52.1 dBZ。海拔 2 km 这一层共有 7,792 个格点满足 ``count == 2``。逐点计算两站插值结果之差的绝对值，其中位数为 2.9 dB。

图中色标从 5 dBZ 起，白色区域既可能缺测，也可能有低于 5 dBZ 的回波。统计重叠区时应根据 ``count`` 选取格点，以免漏掉弱回波。

两站起扫相差 166 秒，体扫都跨越 UTC 午夜。未做回波平移订正，且两站波束高度、采样体积和观测时刻均有差异。仅凭重叠区的差值不能确定标定偏差。

参阅 :doc:`../interp` 和 :doc:`../api/network`。
