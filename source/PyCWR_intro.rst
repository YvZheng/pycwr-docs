PyCWR 简介
=========================

PyCWR 用于在 Python 中读取和分析中国天气雷达基数据。初次使用时，先按 :doc:`安装指南 <installation>` 配置环境，再用一份实测资料 :doc:`绘制第一张 PPI <quickstart>`。

读取一次体积扫描
-----------------------

本手册中的 WSR-98D 指天气雷达基数据标准格式。PyCWR 还支持 SAB、CC、SC 和 PA 等格式。

用 ``read_auto`` 读取一次体积扫描（体扫），得到的 ``PRD`` 对象按扫描层保存观测。每层对应一个 xarray 数据集，可以查看各条径向的时间、方位角、仰角，以及沿波束分布的雷达反射率因子、径向速度等观测量。

同一仰角上，反射率因子和径向速度的库距、探测范围可能不同。要逐库比较两者，先将它们对齐到同一组距离坐标，再核对采样时刻。要查看远处的回波，请选用反射率因子的 :doc:`原生距离库 <data_structure>`。质量控制和衰减订正的结果可保存为单独的字段，便于和原始观测比较。

格点产品可保存为 NetCDF 文件。若要把基数据交给其他软件处理，可转换为 Py-ART 或 xradar 对象，也可按各格式的要求写出 WSR-98D、SAB 或 NEXRAD Level II 文件。

按任务查阅
-----------------------

- 检查自有资料的格式、站址和观测量，见 :doc:`data_read` 和 :doc:`select_data`。
- 比较不同仰角的回波分布，见 :doc:`gallery` 和 :doc:`GUI`。
- 估算路径积分衰减或判别水凝物类别，见 :doc:`PIA` 和 :doc:`HC`。
- 计算组合反射率、回波顶高和垂直积分液态水含量，见 :doc:`CR` 和 :doc:`interp`。
- 从单站径向速度估计水平风，见 :doc:`VR`。
- 选择文件格式或查找参数，见 :doc:`save_data` 和 :doc:`api/index`。

从平面图到垂直剖面
--------------------------------------

.. raw:: html

   <span id="id5"></span>

:doc:`PPI <quickstart>` 显示同一标称仰角的观测。沿同一条径向向远处看，波束中心通常越来越高。要看回波在垂直方向上的分布，可沿指定路径从多个仰角的 PPI :doc:`重建剖面 <gallery>`。

.. figure:: /_static/cases/transect.png
   :name: id6
   :width: 100%
   :alt: 南京站西南至东北方向的垂直剖面，雷达正上方有一处采样空缺。

   南京站，2016 年 7 月 1 日 00:10–00:16 UTC。剖面从西南向东北穿过雷达站，颜色表示雷达反射率因子（dBZ）。横轴为距起点的水平距离，纵轴为海拔高度，单位均为 km。

图中雷达正上方的空白与扫描的最大仰角有关，该处可能仍有回波。沿固定方位从多个 PPI 重建的方位剖面称为伪 RHI。

:doc:`实测 RHI <cases/rhi>` 则由雷达在固定方位附近连续改变仰角扫描获得。

.. raw:: html

   <span id="id7"></span>

要查看同一海拔高度上的回波，可对多个仰角的观测插值，得到 :doc:`CAPPI <CAPPI_product>`。

.. raw:: html

   <span id="id8"></span>

:doc:`水凝物分类图 <cases/polarimetry>` 的颜色表示水凝物类别。读图时按图例查找类别，不能用颜色深浅判断回波强弱。

项目资料
------------

.. image:: /_static/NJIAS.png
   :alt: Nanjing Joint Institute for Atmospheric Sciences（NJIAS）标识
   :width: 366px

郑玉与 PyCWR 社区共同维护本项目。可在 `GitHub <https://github.com/YvZheng/pycwr>`_ 查阅源码和提交问题。
