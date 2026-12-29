双站拼图与重叠区差异
===================================

两部雷达在同一高度观测的雷达反射率因子相差多少？将 KBMX 和 KGWX 的体扫分别插值到同一网格，保留各站结果。在重叠区比较两站数值，再合成为一幅图。

**资料**　`NOAA NEXRAD Level II 公开资料 <https://www.ncei.noaa.gov/products/radar/next-generation-weather-radar>`_，由 Open Radar Data 提供样本。下载 `KBMX <https://raw.githubusercontent.com/openradar/open-radar-data/012b4d52fa65ef778980cfe8ebfdb77b3ab87803/data/KBMX20220330_235713_V06>`_ 和 `KGWX <https://raw.githubusercontent.com/openradar/open-radar-data/012b4d52fa65ef778980cfe8ebfdb77b3ab87803/data/KGWX20220330_235959_V06>`_，保留文件名。引用或再利用时请注明 NOAA 来源并遵守原资料使用条款。

**运行**　按 :doc:`../installation` 安装含 Py-ART 的完整依赖。将 :download:`network.py </examples/cases/network.py>` 与两个原文件放在同一目录，运行 ``python network.py``。本例在 Python 3.12 下实测进程峰值内存约 4.2 GiB。

.. figure:: /_static/cases/network.png
   :width: 100%
   :alt: 海拔 2 km 的双站雷达拼图中，西侧有一条近南北向的强回波带，黑色三角形表示雷达站。

   2022 年 3 月 30 日，KBMX 与 KGWX 分别于 23:57:13 和 23:59:59 UTC 开始体扫。海拔 2 km 的雷达反射率因子（dBZ），横轴向东、纵轴向北，单位为 km。

统一坐标和高度
-------------------------

Py-ART 解码两站的 Level II 文件，采用 ``Barnes2`` 权重和 1.5 km 固定影响半径，分别将以 dBZ 表示的观测值插值到海拔 2、4、6 km 三层。方位等距投影中心为 33.5°N、87.55°W，水平网格间距 2 km。两个数组的轴顺序均为高度、南北、东西。

PyCWR 将站点经纬度投影到同一平面，``compose_network_volume`` 逐格选择有有效值且水平距离最近的雷达。``count`` 表示该格点有数值的站数。两站均缺测时保留 ``NaN``。

.. literalinclude:: /examples/cases/network.py
   :language: python

量化站间差异
-------------------------

拼图尺寸为 3 × 121 × 151。自下而上三层的最大值分别为 57.1、55.8 和 52.1 dBZ。海拔 2 km 处两站均有数值的格点共 7,792 个，两站读数之差的绝对值中位数为 2.9 dB。

色标从 5 dBZ 起，图中白色区域既可能是缺测，也可能有低于 5 dBZ 的回波。重叠区的统计以插值数组中两站均有非缺测值的格点为准。

两站起扫相差 166 秒，体扫都跨越 UTC 午夜。未做回波平移订正，且两站波束高度、采样体积和观测时刻均有差异。仅凭重叠区的差值不能确定标定偏差。

参阅 :doc:`../interp` 和 :doc:`../api/network`。
