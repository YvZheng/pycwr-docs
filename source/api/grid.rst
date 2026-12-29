极坐标插值与雷达产品
========================

.. py:currentmodule:: pycwr.core.RadarGrid

从单站极坐标观测生成站心平面网格时，先用 ``radar.get_vol_data("dBZ")`` 准备数据，再从 ``radar.vol`` 取出按仰角排列的体积扫描资料。若需经纬度网格或多站质量加权，见 :doc:`network`。

输入约定
------------------------

``vol_azimuth``、``vol_range``、``vol_value``
   逐层数组序列。每层按方位角（°）递增排列，斜距（m）递增，数值矩阵形状为（径向，距离库）。方位角按整圈处理，扇扫缺口可能被跨越。

``fix_elevation``、``radar_height``、``effective_earth_radius``
   递增标称仰角向量（°）、天线海拔（浮点数，m）与可选的等效地球半径（m），见 :doc:`coordinates`。

``GridX``、``GridY``、``fillvalue``
   同形二维东向、北向网格（m）。下例使用 ``indexing="ij"``。缺测用统一的有限浮点数编码。调用编译扩展时数组用 ``float64``，显式传入缺测值。

单层采样
------------------------

.. py:function:: antenna_to_cartesian(ranges, azimuths, elevations, h, effective_earth_radius=None)
                 xy_to_azimuth(x, y)

   前者按 :doc:`coordinates` 中的地基波束模型返回 (x, y, z)，单位 m。后者从东、北偏移量算方位角（°），站点正上方无物理方位。反算入口 ``xye_to_antenna``、``cartesian_to_antenna`` 分别对应已知仰角或已知高度的反算。

.. py:function:: interp_azimuth(az, az_0, az_1, dat_0, dat_1, fillvalue=-999.0)

   在 ``az_0`` 与 ``az_1`` 两个方位角之间，按目标方位角 ``az`` 对标量 ``dat_0`` 和 ``dat_1`` 线性插值。角度单位为度。单端缺测时取另一端，双端缺测或角间距为零时返回缺测值。

.. py:function:: interp_ppi(az, r, az_0, az_1, r_0, r_1, mat_00, mat_01, mat_10, mat_11, fillvalue=-999.0)

   在方位角（°）和距离（m）的区间内插值，``mat_ij`` 为第 i 个方位与第 j 个距离处的标量。四角有效时做双线性插值，否则尝试沿完整边插值。返回值与输入物理量同单位。

在 :doc:`../quickstart` 的 ZG170 样本上，两种实现得到的边中点和单元中心值分别为 31.75 和 32.875 dBZ。这里直接对 dBZ 插值，线性反射率因子平均会给出不同结果。

:download:`下载 interpolation.py </examples/api/interpolation.py>`

.. literalinclude:: /examples/api/interpolation.py
   :language: python

平面与定高网格
------------------------

.. py:function:: ppi_to_grid(azimuth, ranges, elevation, mat_ppi, radar_height, GridX, GridY, fillvalue=-999.0, effective_earth_radius=None, blind_method='mask')

   将一层观测投到网格。输入是一维方位角、斜距、标量仰角和二维观测值，单位同上。返回形状与 ``GridX`` 一致的数组。

   插值先沿方位角、再沿斜距进行。目标恰落在内部采样点时，从该点向坐标增大的方向取相邻区间。方位角在正北处循环。若一端缺测，插值可采用另一端的有效值。因此网格值可能与同一位置的原始缺测记录不同。检查观测缺测率时应使用原始极坐标数组。

   为消除坐标往返变换产生的舍入误差，距离差不超过 10⁻⁹ m、角度差不超过 10⁻¹⁰° 时按同一采样点处理。角度容差也用于定高插值的仰角判定。

.. py:function:: get_CR_xy(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, fillvalue=-999.0, effective_earth_radius=None)

   逐仰角插值后取各网格点的最大有效值，返回二维组合反射率（CR）（输入为 dBZ 时输出仍为 dBZ）。

.. py:function:: get_CAPPI_xy(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, level_height, fillvalue=-999.0, effective_earth_radius=None, blind_method='mask', beam_width_deg=1.0)
                 get_CAPPI_3d(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, level_heights, fillvalue=-999.0, effective_earth_radius=None, blind_method='mask')

   在单个海拔高度 ``level_height`` 或一维高度序列 ``level_heights`` （m）上插值。返回二维平面或 (高度, nx, ny) 数组。单层观测时，二维入口按 ``beam_width_deg`` 的一半选择目标仰角，容差不小于 0.1°。

   单层观测传入非正或非有限波束宽度时，程序发出 ``RuntimeWarning`` 并按 1° 全宽计算。多层观测按相邻标称仰角插值，不使用该宽度。

``blind_method`` 默认 ``"mask"``。``"nearest_gate"`` 用首库补近距离盲区。定高插值时 ``"lowest_sweep"`` 允许用最低仰角向下外推，``"hybrid"`` 同时处理上述两类盲区，``"nearest_valid"`` 还允许用最高仰角向上外推。外推值不代表目标高度的直接观测。

.. py:function:: get_mosaic_CAPPI_3d(vol_azimuth, vol_range, fix_elevation, vol_value, radar_x, radar_y, radar_height, GridX, GridY, level_heights, fillvalue=-999.0, effective_earth_radius=None)

   四个观测参数外层按雷达分组。``radar_x``、``radar_y``、``radar_height`` 是同一投影与高度基准下各站坐标及海拔向量（m）。逐站生成定高网格并取有效最大值，返回 (高度, nx, ny) 数组。

垂直积分与回波顶
------------------------

.. py:currentmodule:: pycwr.core.RadarProduct

输入 ``volume`` 为首维对应海拔高度的雷达反射率因子数组（dBZ）。``level_heights`` 为对应的不重复、有限海拔高度向量（m）。下列归约函数均移除高度维，整列无有效贡献时返回 NaN。

.. py:function:: dBZ_to_linear(dbz)

   将数值或数组 D（dBZ）按 10 的 D/10 次方转换为线性反射率因子（mm⁶ m⁻³）。先掩蔽有限缺测码。

.. py:function:: derive_cr(volume, fillvalue=-999.0)

   沿高度取有效最大值（dBZ）。本入口只使用提供的高度层，结果可能与直接从各仰角计算的组合反射率不同。

.. py:function:: derive_vil(volume, level_heights, fillvalue=-999.0, min_dbz=18.0, max_dbz_cap=56.0)

   按 ``min_dbz`` 和 ``max_dbz_cap`` （dBZ）筛选和截断，再按下式以线性 Z 估算液态水含量，沿高度做梯形积分得到垂直积分液态水含量（kg m⁻²）。缺测和低于阈值的层贡献为零。不足两层时返回 NaN。

.. math::

   \mathrm{VIL} = 3.44 \times 10^{-6} \int Z^{4/7}\, dz

.. py:function:: derive_et(volume, level_heights, fillvalue=-999.0, threshold_dbz=18.0, return_topped=False)

   取最高达到 ``threshold_dbz`` （dBZ）的高度。若相邻上层有效且低于阈值，在 dBZ 上线性插值。``return_topped=True`` 时返回高度（m）和同形 ``uint8`` 标志。标志 1 表示最高输入层仍达阈值，只能确定下限。

核验两个实现
------------------------

ZG170 样本在 1–4 km 海拔范围内有 7 个网格层。493 根垂直柱有有效组合反射率，18 根柱在 4 km 仍达到 18 dBZ。此例的积分范围有限，不能当作整层大气的液态水总量。单站合成只核对坐标偏移与数组形状，双站示例见 :doc:`../cases/network`。

:download:`下载 grid.py </examples/api/grid.py>`

.. literalinclude:: /examples/api/grid.py
   :language: python

编译扩展
------------------------

.. py:currentmodule:: pycwr.core.RadarGridC

以下 ``RadarGridC`` 函数与上文的计算步骤对应。四个几何函数接受标量，返回浮点数或浮点元组。插值与网格计算的 ``fillvalue`` 必须显式给出。未加载编译扩展时使用 Python 实现。

.. py:function:: antenna_to_cartesian(ranges, azimuth, elevation, h, effective_earth_radius=None)
                 xye_to_antenna(x, y, elevation, h, effective_earth_radius=None)
                 cartesian_to_antenna(x, y, z, h, effective_earth_radius=None)
                 xy_to_azimuth(x, y)

   依次返回直角坐标、方位角与斜距和高度、方位角与斜距和仰角、方位角。各角度单位为度，距离为米。

.. py:function:: interp_ppi(az, r, az_0, az_1, r_0, r_1, mat_00, mat_01, mat_10, mat_11, fillvalue)
                 interp_azimuth(az, az_0, az_1, dat_0, dat_1, fillvalue)

   四点和两点标量插值。输入顺序见上方 ``interpolation.py``。

.. py:function:: ppi_to_grid(azimuth, ranges, elevation, mat_ppi, radar_height, GridX, GridY, fillvalue, effective_earth_radius=None, blind_method='mask')
                 get_CR_xy(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, fillvalue, effective_earth_radius=None)
                 get_CAPPI_xy(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, level_height, fillvalue, effective_earth_radius=None, blind_method='mask', beam_width_deg=1.0)

   分别计算单个仰角、组合最大值和单一高度上的二维网格。

.. py:function:: get_CAPPI_3d(vol_azimuth, vol_range, fix_elevation, vol_value, radar_height, GridX, GridY, level_heights, fillvalue, effective_earth_radius=None, blind_method='mask')
                 get_mosaic_CAPPI_3d(vol_azimuth, vol_range, fix_elevation, vol_value, radar_x, radar_y, radar_height, GridX, GridY, level_heights, fillvalue, effective_earth_radius=None)

   返回单站或多站定高网格。数组约定和可复现实例见 ``grid.py``。

方法文献
------------------------

Greene & Clark (1972), *Monthly Weather Review* **100**, 548–552（VIL）。Lakshmanan et al. (2013), *Weather and Forecasting*, DOI 10.1175/WAF-D-12-00084.1（回波顶）。具体阈值与截断规则见上文。
