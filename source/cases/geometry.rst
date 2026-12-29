定位低仰角最强回波
==================================

在南京站标称仰角 0.5° 的 PPI 上找到雷达反射率因子最大的距离库，把库中心的经纬度标到地图上，并检查它相对雷达的水平距离和海拔高度。

**资料**　`南京 Z9250 站 SAB 基数据 <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_，2016 年 7 月 1 日 00:10 UTC。PyRadar 仓库未单列原始资料许可，再分发前请向提供方确认。

**运行**　按 :doc:`../installation` 安装含 Cartopy 的完整依赖。将 :download:`geometry.py </examples/cases/geometry.py>` 与原文件放在同一目录，运行 ``python geometry.py``。

.. figure:: /_static/cases/peak.png
   :width: 100%
   :alt: 墨卡托投影图中，空心圆位于黑色三角形以东略偏南。

   南京站 2016 年 7 月 1 日 00:10 UTC，0.5° 雷达反射率因子（dBZ）。三角形为雷达位置，空心圆为最大值所在的距离库。

从距离库到地图
----------------------

``np.nanargmax`` 在全部首层有效值中定位最大值。``peak.range`` 为斜距，``peak.z`` 为海拔高度。
以雷达为中心的方位等距投影给出向东和向北的距离。绘图采用墨卡托投影，标记点仍以经纬度输入，由 ``transform`` 声明其坐标系。

.. literalinclude:: /examples/cases/geometry.py
   :language: python

定位结果与误差
----------------------

最大值为 63 dBZ，斜距 28 km，估算海拔 378 m。库中心约为 118.996°E、32.168°N，位于雷达以东 27.90 km、以南 2.38 km。

该 SAB 文件使用站表中的站点位置和天线海拔。原始反射率径向的方位角为 94.4824°，仰角为 0.4395°。配对后采用多普勒径向的方位角 94.8779° 和仰角 0.3955°。378 m 是按配对后的仰角和默认的 4/3 地球半径模型估算的。站表精度、波束宽度及 :doc:`分层扫描的方位匹配 <volume>` 都会影响定位，保留三位小数只为复核计算。

参阅 :doc:`../api/coordinates`、:doc:`../api/draw` 和 :doc:`../glossary`。
