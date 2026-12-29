固定方位角的实测 RHI
=====================================

距离–高度显示（RHI）用同一方位角附近连续改变仰角的观测描述回波的垂直结构。美国伊利诺伊州的 DOW8 雷达在约 030° 方位完成了这次俯仰扫描。与 :doc:`从多个 PPI 重建的剖面 <../gallery>` 相比，本例可直接查看各条径向的仰角和采样时间。

**资料**　`DOW8 的 Cf/Radial 文件 <https://raw.githubusercontent.com/openradar/open-radar-data/012b4d52fa65ef778980cfe8ebfdb77b3ab87803/data/cfrad.20211011_201733.023_to_20211011_201745.299_DOW8_RHI.nc>`_，2021 年 10 月 11 日 20:17:33–20:17:45 UTC。文件来自 Open Radar Data，原始观测未单列许可，再分发前请向资料提供方确认。

**运行**　按 :doc:`../installation` 安装含 NetCDF4 和 Matplotlib 的完整依赖。将 :download:`rhi.py </examples/cases/rhi.py>` 与原文件放在同一目录，运行 ``python rhi.py``。

.. figure:: /_static/cases/dow8-rhi.png
   :width: 100%
   :alt: 约 25 至 30 km 处的较强回波集中在低层，约 60 至 65 km 处回波向上伸展。

   DOW8，2021 年 10 月 11 日 20:17 UTC，方位角约 030°。雷达反射率因子（dBZ）随水平距离和海拔高度的变化，纵横比例不同。

读取径向并保留扫描几何
-------------------------------------

本例由 xarray 解码 Cf/Radial 1.4 文件，再将 ``DBZHC`` （dBZ）及坐标传入 PyCWR 的 ``PRD``。该文件不能直接交给 ``read_auto``。原文件有 160 条径向。先排除 18 条标记为天线过渡状态的径向，再排除 3 条负仰角径向。

测站约为 40.0148°N、88.3318°W。扫描时记录的位置变化约为米量级，用各坐标的中位数近似固定站址。``fixed_angle`` 表示方位角。频率由 Hz 换算为 GHz，起止径向下标均包含在内。

.. literalinclude:: /examples/cases/rhi.py
   :language: python

检查覆盖范围
----------------------------

保留的 139 条径向跨越 20:17:36–20:17:45 UTC，仰角为 0.5°–69.5°，每条径向有 1,984 个距离库。``extract_rhi`` 提取的数值与传入的扫描层一致，最大值约 48.68 dBZ。

图中仅显示水平距离 0–70 km、海拔 0–14 km 的部分。距站约 25–30 km 处的较强回波集中在低层，60–65 km 处则向上伸展。仰角覆盖之外、资料缺测处和低于色标下限 5 dBZ 的区域都可能留白。

参阅 :doc:`../api/prd` 和 :doc:`../api/draw`。
