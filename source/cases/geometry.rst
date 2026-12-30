定位低仰角最强回波
==================================

南京站最低仰角（标称 0.5°）的最强回波在哪里？先从平面位置显示（PPI）对应的扫描层中找出雷达反射率因子最大的距离库，再把库中心标在地图上，计算距站水平距离和海拔高度。

**资料**　`南京 Z9250 站 SAB 基数据 <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_，2016 年 7 月 1 日 00:10 UTC。PyRadar 仓库未单列原始资料许可，再分发前请向提供方确认。

**运行**　按 :doc:`../installation` 安装含 Cartopy 的完整依赖。将 :download:`geometry.py </examples/cases/geometry.py>` 与原文件放在同一目录，运行 ``python geometry.py``。

.. figure:: /_static/cases/peak.png
   :width: 100%
   :alt: 墨卡托投影图中，空心圆位于黑色三角形以东略偏南。

   南京站 2016 年 7 月 1 日 00:10 UTC，0.5° 雷达反射率因子（dBZ）。三角形为雷达位置，空心圆为最大值所在的距离库。

从距离库到地图
----------------------

``np.nanargmax`` 跳过缺测值，返回最大值在一维展开数组中的位置。``np.unravel_index`` 将这个位置换算为径向号和距离库号。``peak.range`` 表示雷达到库中心的斜距，``peak.z`` 表示库中心的海拔高度。
计算水平距离时，以雷达为中心作方位等距投影，得到向东和向北的距离。绘图时改用墨卡托投影。标记点传入的是经纬度，因此要用 ``transform=ccrs.PlateCarree()`` 指明输入坐标系。

.. literalinclude:: /examples/cases/geometry.py
   :language: python

定位结果与误差
----------------------

最大值为 63 dBZ，斜距 28 km，估算海拔 378 m。库中心约为 118.996°E、32.168°N，位于雷达以东 27.90 km、以南 2.38 km。

PyCWR 从站表读取雷达经纬度和天线海拔。原始反射率径向的方位角为 94.4824°，仰角为 0.4395°。配对后采用多普勒径向的方位角 94.8779° 和仰角 0.3955°。估算海拔 378 m 时，用的是配对后的仰角和默认的 4/3 等效地球半径模型。

站表精度、波束宽度及 :doc:`分层扫描的方位匹配 <volume>` 都会影响定位。经纬度保留三位小数便于复算，实际定位精度还受这些因素限制。

参阅 :doc:`../api/coordinates`、:doc:`../api/draw` 和 :doc:`../glossary`。
