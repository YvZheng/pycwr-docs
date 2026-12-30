单雷达风场反演
==============

多普勒雷达测得散射体沿波束方向的速度。用单站资料估计水平风时，需假定拟合区域内水平风近似均匀，且有足够的方位覆盖。速度模糊、非气象回波和局地风切变都可能影响反演。

以下使用 :doc:`quickstart` 的 ZG170 资料，限制斜距不超过 40 km。默认优先使用 ``Vc``，缺少时用 ``V``。本例使用 ``V``，未进行速度退模糊。

选择方法
------------

- 速度方位显示（VAD）按等斜距圈拟合径向速度随方位角的变化。
- 体积速度处理（VVP）通常利用一定体积内的径向速度反演风场。PyCWR 在单个仰角上选取相邻的径向和距离库，估算局地水平风。下例每隔 12 条径向、10 个距离库取一个窗口中心。
- 垂直风廓线（VWP）把多个扫描层的 VAD 结果按海拔高度分组。本例选取前三层，分层厚度为 500 m。

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   vad = radar.retrieve_vad(sweeps=[0], max_range_km=40)
   vvp = radar.retrieve_vvp(0, azimuth_step=12, range_step=10, max_range_km=40)
   vwp = radar.retrieve_vwp(sweeps=[0, 1, 2], max_range_km=40,
                            height_step=500, interpolate_gaps=False)
   print(int(vad.u.count()), int(vvp.u.count()))
   print(vwp[["u", "v", "sample_count", "fit_rmse"]])

检查反演质量
------------

首层有 165 个距离圈得到 VAD 估计，219 个窗口得到 VVP 估计。``u`` 和 ``v`` 分别为向东、向北的风速分量（m/s）。检查 ``valid_count``、``azimuth_coverage_deg`` 和 ``condition_number``，再结合拟合残差的均方根 ``fit_rmse`` （m/s）判断结果是否可信。即使方位覆盖充分，系统性残差仍可能提示均匀风假设不成立，见 :doc:`cases/wind`。

廓线自下而上的 ``sample_count`` 为 323、273、149、52、0、0，统计的是各高度层参与合成的 VAD 估计数。VWP 内部使用的 VAD 筛选阈值与单独调用 ``retrieve_vad`` 的默认值不同。

本例关闭缺层插值，海拔 2.25 和 2.75 km 两层的风分量均为 ``NaN``。默认只插补上下均有观测且连续不超过两层的缺口，插补层样本数仍为零。

``retrieve_wind_volume_xy`` 和 ``retrieve_wind_volume_lonlat`` 可将水平风分量重建到多个定高网格。拟合中的常数项 ``radial_offset`` 还可能受到降水粒子下落速度的影响，不能直接当作垂直风速。参数和方法依据见 :doc:`api/wind`。
