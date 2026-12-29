波束几何与投影
========================

.. py:currentmodule:: pycwr.core.transforms

计算距离库位置前先确定高度基准。地基雷达接口使用斜距 ``ranges`` （m）、自正北顺时针量取的方位角 ``azimuths`` （°）、仰角 ``elevations`` （°）和天线海拔 ``h`` （m）。返回的 ``x`` 向东、``y`` 向北，``z`` 与 ``h`` 使用同一高度基准。

从斜距到海拔高度
------------------------

等效地球半径模型用常量 *R* 近似折射效应。给定斜距 *r* 和仰角 θ，距离库中心高度为

.. math::

   z = \sqrt{(R+h+r\sin\theta)^2 + (r\cos\theta)^2} - R

计算时先将单精度的距离和高度提升到双精度，再与地球半径运算。返回数组仍可能是 ``float32``。从站心坐标反算斜距时，使用半角公式 :math:`1-\cos\phi=2\sin^2(\phi/2)`，其中 φ 为地心角。这能减小短距离处的舍入误差。观测的空间分辨率仍受脉冲宽度、距离库间距及天线波束宽度等因素限制。

对流层折射率梯度异常时，默认半径可能造成波束高度偏差。几何模型见 Doviak & Zrnić (1993), *Doppler Radar and Weather Observations*, 2nd ed., p. 21。

下例用一段 5 cm 的地表弧长检验反算精度。设地表弧长为 *s*，则 :math:`\phi=s/R`。两个端点都位于海拔 *h* 时，斜距是弦长 :math:`2(R+h)\sin(\phi/2)`。这个数值测试与雷达实际采样的首库距离无关。

.. py:data:: DEFAULT_EFFECTIVE_EARTH_RADIUS

   默认值为 4/3 × 6 371 000 m（浮点数）。

.. py:function:: resolve_effective_earth_radius(effective_earth_radius=None)

   传入正的有限数值（m），返回浮点半径。省略时取上述常量。无效半径触发 ``ValueError``。

.. py:function:: antenna_to_cartesian_cwr(ranges, azimuths, elevations, h, effective_earth_radius=None)
                 antenna_to_cartesian(ranges, azimuths, elevations, effective_earth_radius=None)

   输入标量或可广播的 NumPy 数组，按元素返回 ``(x, y, z)``。不带 ``h`` 的调用取天线高度为零。

.. py:function:: cartesian_xyz_to_antenna(x, y, z, h, effective_earth_radius=None)

   将站心坐标（m）反算为 ``(方位角, 斜距, 仰角)``，单位依次为度、米、度。当 ``x = y = 0`` 时，方位角无物理意义，斜距为 ``abs(z - h)``。天线正上方和正下方的仰角分别为 +90° 和 −90°。在天线位置（``z = h``），斜距为 0，仰角为 NaN。

.. py:function:: cartesian_xy_elevation_to_range_z(x, y, elevation, h, effective_earth_radius=None)

   已知水平位置（m）和仰角（°），返回 ``(方位角, 斜距, 高度)``，单位依次为度、米、米。当 ``x = y = 0`` 且波束竖直时，仅凭仰角无法确定斜距。已知高度时改用 ``cartesian_xyz_to_antenna``。保留别名 ``cartesian_to_antenna_cwr``。

扫描层与波束边界
------------------------

.. py:function:: antenna_vectors_to_cartesian_cwr(ranges, azimuths, elevations, h=0, edges=False, effective_earth_radius=None)
                 antenna_vectors_to_cartesian(ranges, azimuths, elevations, edges=False, effective_earth_radius=None)

   输入一维斜距向量和逐径向方位角、仰角向量，返回三个形状为（径向，距离库）的数组。``edges=True`` 将非单点轴插值到库边界，在两端外推。

.. py:function:: antenna_vectors_to_cartesian_rhi(ranges, azimuths, elevations, h, BeamWidth=1, effective_earth_radius=None)

   给定一条径向的一维斜距数组和两个长度为 1 的角度数组。按仰角上下各半个 ``BeamWidth`` （浮点数，°）计算波束边界，返回三个 (2, 距离库数) 数组。

.. py:function:: antenna_vectors_to_cartesian_vcs(ranges, azimuths, elevations, h, BeamWidth=1, effective_earth_radius=None)

   为剖面上 N 个采样点提供等长的一维斜距和角度数组，返回上下边界的三个 (2, N) 数组。波束宽度单位为度。

经纬度与投影坐标
------------------------

``lon``、``lat`` 分别为经度和纬度（°），输入为标量或形状相容的数组。``projparams`` 为投影参数字典或 pyproj 接受的投影定义。``proj="pyart_aeqd"`` 指定球面方位等距投影，投影中心为 ``lon_0``、``lat_0`` （°）。投影球体半径 ``R`` （m）与波束传播的等效半径不同。

.. py:function:: geographic_to_cartesian(lon, lat, projparams)
                 geographic_to_cartesian_aeqd(lon, lat, lon_0, lat_0, R=6370997.0)

   返回平面坐标 ``(x, y)``。内置 AEQD 以米为单位，其他投影遵循指定投影的单位。

.. py:function:: cartesian_to_geographic(x, y, projparams)
                 cartesian_to_geographic_aeqd(x, y, lon_0, lat_0, R=6370997.0)

   将平面坐标还原为 ``(经度, 纬度)``，单位为度。正反算应使用同一投影。

.. py:function:: cartesian_vectors_to_geographic(x, y, projparams, edges=False)

   以两个一维坐标轴生成形状为 (ny, nx) 的经纬度网格。``edges=True`` 时在非单点轴上返回边界。

核验 ZG170 距离库位置
----------------------------

在 :doc:`../quickstart` 样本目录运行。首条径向上斜距 30 km 的距离库东向 29 192.9 m、北向 6 836.4 m、海拔 1 058.6 m。脚本还检查首库（75 m）的单精度输入、天线所在垂线上的反算和距离库边界。波束边界示例采用 ``scan_info.beam_width`` 估算的方位角间距。定量分析需使用天线实际波束宽度。

:download:`下载 coordinates.py </examples/api/coordinates.py>`

.. literalinclude:: /examples/api/coordinates.py
   :language: python

机载雷达坐标约定
------------------------

以下三个函数的斜距输入均为 **千米**。``rot`` 为旋转角，``tilt`` 为倾角，``roll`` 为横滚角，``pitch`` 为俯仰角，``drift`` 为偏流角，``heading`` 为自北顺时针量取的航向角。各角度以度为单位。使用可广播的数值数组，返回三个相对位移分量（m）。参见 Lee et al. (1994), *Journal of Atmospheric and Oceanic Technology*, 11, 572–596。

.. py:function:: antenna_to_cartesian_aircraft_relative(ranges, rot, tilt)

   只使用天线旋转角与倾角，返回相对于机体的分量。

.. py:function:: antenna_to_cartesian_track_relative(ranges, rot, roll, drift, tilt, pitch)

   使用飞机姿态和偏流角，返回相对于航迹的分量。

.. py:function:: antenna_to_cartesian_earth_relative(ranges, rot, roll, heading, tilt, pitch)

   使用航向角计算地球坐标系中的偏移量，未加上飞机的位置和高度。

以下为零姿态的单位检查。未用机载实测资料验证姿态订正。

:download:`下载 airborne.py </examples/api/airborne.py>`

.. literalinclude:: /examples/api/airborne.py
   :language: python

:doc:`grid` · :doc:`../cases/geometry` · :doc:`../glossary`
