PyCWR 简介
=========================

PyCWR 是处理中国天气雷达基数据的 Python 库。用 ``read_auto`` 读取一次体积扫描，就能逐层检查雷达反射率因子、径向速度和双偏振参量。初次使用可从 :doc:`安装 <installation>` 和 :doc:`第一张 PPI <quickstart>` 开始。

能力摘要
-----------------------

WSR-98D、SAB、CC、SC 和 PA 基数据读入后，统一用 ``PRD`` 表示体扫。每个扫描层是一个 xarray 数据集，存放观测字段及时间、方位角、仰角和斜距坐标。

比较同一位置的反射率因子和径向速度时，可把两个场对齐到共同的距离坐标。若要保留远距离回波，先检查反射率因子的 :doc:`原生距离库 <data_structure>`。质量控制和衰减订正会产生单独的字段，可与原始观测逐库核对。

格点产品可保存为 NetCDF。需要交换基数据时，可转为 Py-ART 或 xradar 对象，或按目标格式的限制写出 WSR-98D、SAB 和 NEXRAD Level II 文件。

建议阅读路径
-----------------------

- 检查自有资料的格式、站址和观测量，见 :doc:`data_read` 和 :doc:`select_data`。
- 比较不同仰角的回波分布，见 :doc:`gallery` 和 :doc:`GUI`。
- 估算路径积分衰减或判别水凝物类别，见 :doc:`PIA` 和 :doc:`HC`。
- 计算组合反射率、回波顶高和垂直积分液态水含量，见 :doc:`CR` 和 :doc:`interp`。
- 从单站径向速度估计水平风，见 :doc:`VR`。
- 选择文件格式或查找参数，见 :doc:`save_data` 和 :doc:`api/index`。

示意图
-----------------------

.. raw:: html

   <span id="id5"></span>

:doc:`PPI <quickstart>` 显示同一标称仰角的观测，波束中心高度通常随距离增加。实测 RHI 则在固定方位角附近改变仰角。

.. figure:: /_static/cases/dow8-rhi.png
   :name: id6
   :width: 100%
   :alt: DOW8 雷达实测 RHI，距站约 60 至 65 km 处的回波向上伸展。

   DOW8 雷达，2021 年 10 月 11 日 20:17 UTC。方位角约 030° 的 :doc:`实测 RHI <cases/rhi>` 显示雷达反射率因子（dBZ）随水平距离与海拔高度的变化。横纵轴比例不同。

.. raw:: html

   <span id="id7"></span>

要查看同一海拔高度上的回波，可对多个仰角的观测插值，得到 :doc:`CAPPI <CAPPI_product>`。

.. raw:: html

   <span id="id8"></span>

:doc:`水凝物分类图 <cases/polarimetry>` 用颜色区分离散类别，读图时须查对类别编号。

项目资料
------------

.. image:: /_static/NJIAS.png
   :alt: Nanjing Joint Institute for Atmospheric Sciences（NJIAS）标识
   :width: 366px

郑玉与 PyCWR 社区共同维护本项目。可在 `GitHub <https://github.com/YvZheng/pycwr>`_ 查阅源码和提交问题。
