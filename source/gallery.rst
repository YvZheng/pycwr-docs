科学绘图案例
================

同一次体积扫描，为什么低仰角图上有回波，3 km 等高面上却看不到？本页用南京站的四幅图说明仰角、探测高度和回波分布的关系。初次接触基数据，可先从下面的格式识别和体扫检查开始。

.. container:: case-list

   - :doc:`识别标准格式基数据（WSR-98D） <cases/wsr98d>`
     从 ZG170 站的资料中查看首层观测量和距离库数。
   - :doc:`识别 SC 记录 <cases/sc>`
     文件名中的 SC 指雷达型号。怎样判断径向记录的格式？
   - :doc:`读取阿克苏 CC 资料 <cases/cc>`
     核对型号标识和首条径向。
   - :doc:`检查基数据 <cases/volume>`
     为什么南京站记录了 11 层扫描，读入后只有 9 层？
   - :doc:`逐层读取 XAD <cases/xad>`
     从解压后 1.52 GB 的资料中提取一幅 PPI。
   - :doc:`定位强回波 <cases/geometry>`
     从斜距和方位角确定距离库的地理位置。
   - :doc:`绘制实测 RHI <cases/rhi>`
     沿固定方位角查看回波的垂直结构。
   - :doc:`双偏振质量控制 <cases/polarimetry>`
     检查衰减订正和水凝物分类结果。
   - :doc:`反演水平风 <cases/wind>`
     用径向速度随方位角的变化检验 VAD 拟合。
   - :doc:`制作双站拼图 <cases/network>`
     比较重叠区内两部雷达的观测。
   - :doc:`导出并回读 <cases/export>`
     核对 WSR-98D 和 NetCDF 的距离坐标与观测值。

**南京 Z9250 · 2016 年 7 月 1 日 00:10–00:16 UTC**

按 :doc:`installation` 安装 PyCWR 1.1.0 和 Matplotlib。
下载 `PyRadar 仓库中的南京站基数据 <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_ 和 :download:`nanjing.py </examples/cases/nanjing.py>`，保留原文件名。
在下载目录运行 ``python nanjing.py``，或在同一 Python 会话中依次运行下列代码。原始资料未单列许可，再分发前请向提供方确认。

01 · 基本反射率
----------------------

.. figure:: /_static/observation.png
   :width: 100%
   :alt: 南京站西南至东北方向有一条强回波带。

   南京站 00:10 UTC，标称仰角 0.5°。雷达反射率因子以 dBZ 表示，水平距离圈依次为 100、200、300、400 和 460 km。

首层最大值为 63 dBZ。随距离增大，波束中心逐渐升高。即使在同一条回波带上，远近两端也可能采样到不同高度的降水粒子。

.. literalinclude:: /examples/cases/nanjing.py
   :language: python
   :end-before: # Doppler

上述代码使用默认图框。要重现图中的距离圈和水平色标，在同一目录运行 :download:`首页绘图脚本 </_static/examples/observation.py>`。

02 · 径向速度
----------------------

.. figure:: /_static/cases/velocity.png
   :width: 100%
   :alt: 南京站西南侧以负径向速度为主，东北侧以正值为主。外围有大面积紫色距离折叠区。

   南京站 00:10–00:11 UTC，标称仰角 0.5°，径向速度单位为 m/s。RF 表示距离折叠。

负值表示散射体接近雷达，正值表示远离。紫色距离库没有可用的速度值。
雷达反射率因子和多普勒参量分两次扫描取得，库距分别为 1 km 和 250 m。逐库比较前先 :doc:`核对距离坐标 <data_structure>`，同时考虑 :doc:`扫描时间差 <cases/volume>`。

.. literalinclude:: /examples/cases/nanjing.py
   :language: python
   :start-after: # Doppler
   :end-before: # Transect

03 · 垂直剖面
----------------------

.. figure:: /_static/cases/transect.png
   :width: 100%
   :alt: 沿西南至东北方向的垂直剖面，雷达上空和相邻仰角之间可见采样空隙。

   南京站 00:10–00:16 UTC，雷达反射率因子（dBZ）。横轴为距起点的水平距离，纵轴为海拔高度，单位均为 km。

从雷达以西 130 km、以南 80 km 处出发，至以东 130 km、以北 80 km 处。剖面中点上方的空白受最大仰角限制，不能据此判断没有回波。
该剖面由不同时间的多个 PPI 重建，可与 :doc:`实测 RHI <cases/rhi>` 对照。

.. literalinclude:: /examples/cases/nanjing.py
   :language: python
   :start-after: # Transect
   :end-before: # CAPPI

04 · 等高平面显示
----------------------

.. figure:: /_static/cases/nanjing-cappi-3km.png
   :width: 100%
   :alt: 海拔 3 km 的反射率因子平面分布，站点附近有圆形采样空缺。

   南京站 00:10–00:16 UTC，海拔 3 km 的 CAPPI（dBZ）。东西、南北各 300 km，网格间距 1 km。

301 × 301 个格点中有 76,383 个取得有效值，最大值约 56.2 dBZ。近站和远距离处可能缺少该高度的采样。比较 :doc:`CAPPI_product` 和 :doc:`CR` 时，需区分定高插值与垂直方向取最大值。

.. literalinclude:: /examples/cases/nanjing.py
   :language: python
   :start-after: # CAPPI

.. toctree::
   :hidden:

   cases/volume
   cases/sc
   cases/cc
   cases/wsr98d
   cases/xad
   cases/geometry
   cases/rhi
   cases/polarimetry
   cases/wind
   cases/network
   cases/export
