单雷达风场反演
==================

用单部多普勒雷达反演水平风时，取径向速度远离雷达为正，方位角 α 从正北顺时针量取，仰角为 θ。``pycwr.retrieve`` 在等斜距圈或局地窗口内假设水平风近似均匀，拟合一阶谐波模型。

.. math::

   v_r = (u \sin\alpha + v \cos\alpha)\cos\theta + c

``u``、``v`` 分别为向东、向北的风速分量。常数项 ``radial_offset`` 对应 c，可能含粒子下落等贡献，不能直接解释为垂直风速。``wind_direction`` 表示气象风向（来向），从正北顺时针量取。静风时风向没有物理意义。

:download:`下载 wind.py </examples/api/wind.py>` ，使用 :doc:`快速入门 <../quickstart>` 的 ZG170 资料依次运行各段。先检查速度模糊、非气象回波及方位覆盖。以下函数不会自动进行速度退模糊。

速度场与单圈拟合
--------------------

.. py:currentmodule:: pycwr.retrieve

.. py:function:: select_velocity_field(prd, sweep, field_name=None)

   输入体扫 ``prd`` 与整数层号 ``sweep`` （从 0 起），返回径向速度字段名（字符串）。默认在该层对齐网格中先找 ``Vc``，再找 ``V``。显式指定 ``field_name`` 时先按原名查找。若原名不存在，``velocity`` 和 ``corrected_velocity`` 分别映射为 ``V`` 和 ``Vc``。指定字段缺失时抛出 ``KeyError``，不会在原始量与订正量之间替换。

   若所选字段存在，但已知其物理量并非径向速度（如谱宽 ``W`` 或雷达反射率因子 ``dBZ``），会抛出 ``ValueError``。使用自定义字段时，须自行核实物理量、正负号约定和单位（m/s）。

.. py:currentmodule:: pycwr.retrieve.WindField

.. py:function:: fit_vad_ring(azimuth, elevation, radial_velocity, fillvalue=-999.0, min_valid_fraction=0.5, min_valid_count=16, min_azimuth_coverage_deg=240.0, min_azimuth_sector_count=4, max_condition_number=1000000.0, weights=None)

   从 ``pycwr.retrieve.WindField`` 导入。在一个等斜距圈内作稳健加权最小二乘拟合。初始拟合后，最多按 Huber 权重再迭代五次，以降低大残差的影响。

   .. list-table::
      :header-rows: 1
      :widths: 37 63

      * - 参数
        - 输入与判据
      * - ``azimuth``、``elevation``
        - 方位角和仰角（°）一维数组，每条径向一个值。仰角也可传标量。
      * - ``radial_velocity``、``fillvalue``
        - 等长径向速度数组（m/s）与缺测标记（浮点数）。非有限值也不参与拟合。
      * - ``weights``
        - 可选标量或等长一维数组。仅正、有限权重有效。
      * - ``min_valid_fraction``、``min_valid_count``
        - 有效样本比例下限（浮点数，0–1）和样本数下限（整数）。
      * - ``min_azimuth_coverage_deg``
        - 最小方位覆盖角（浮点数，°）。实际覆盖角为 360° 减去最大方位缺口。
      * - ``min_azimuth_sector_count``
        - 有效样本至少占据的 45° 方位扇区数（整数）。
      * - ``max_condition_number``
        - 加权正规矩阵条件数上限（浮点数）。过大的条件数表示观测几何对解的约束不足。

   返回字典。``u``、``v``、``wind_speed``、``radial_offset`` 和拟合残差均方根 ``fit_rmse`` 的单位均为 m/s，``wind_direction`` 单位为度。诊断量包括 ``valid_count``、``valid_fraction``、``azimuth_coverage_deg``、``azimuth_sector_count``、``condition_number`` 及 ``smallest_singular_value``。拟合未通过时风分量为 NaN。

.. literalinclude:: /examples/api/wind.py
   :language: python
   :lines: 3-14

首层 3 km 斜距圈共有 259 个有效样本，拟合残差均方根为 2.39 m/s。它度量观测径向速度与拟合值的偏差，不能当作水平风的独立验证误差。

扫描层与垂直廓线
--------------------

.. py:currentmodule:: pycwr.retrieve

以下 ``retrieve_*`` 函数均以 :doc:`PRD <prd>` 体扫为首个参数，返回 ``xarray.Dataset``。``field_name``、``fillvalue`` 与拟合门限沿用上述定义，各入口默认值见签名。``range_mode`` 指定 ``'aligned'`` 或 ``'native'``。可选浮点数 ``max_range_km`` 限制斜距（km），包括端点。

.. py:function:: retrieve_vad(prd, sweeps=None, field_name=None, range_mode='aligned', gate_step=1, max_range_km=None, fillvalue=-999.0, min_valid_fraction=0.5, min_valid_count=16, min_azimuth_coverage_deg=240.0, max_condition_number=1000000.0)

   速度方位显示（VAD）。``sweeps`` 可取整数层号、层号序列，省略时遍历所有层。正整数 ``gate_step`` 为距离库采样步长。逐圈拟合沿用至少四个有效方位扇区的要求。

   主要变量维度为 ``(sweep, gate)``。各层距离库数不同时，较短的层补齐至最大长度。读取 ``range`` 和 ``height`` （m）获取实际斜距和海拔。天线海拔未知时，拟合仍可进行，库高度可能缺失。

.. py:function:: retrieve_vvp(prd, sweep, field_name=None, range_mode='aligned', az_num=91, bin_num=9, azimuth_step=1, range_step=1, max_range_km=None, fillvalue=-999.0, min_valid_fraction=0.7, min_valid_count=20, min_azimuth_coverage_deg=0.0, min_azimuth_sector_count=2, max_condition_number=1000000000.0)

   体积速度处理（VVP）。``sweep`` 指定一个扫描层，在该层内用高斯加权滑动窗口拟合水平风。``az_num`` 和 ``bin_num`` 是窗口内的径向数和距离库数，应取正奇数。``azimuth_step``、``range_step`` 为正整数，控制窗口中心间隔，窗口内仍用原始采样。

   返回 ``(azimuth, range)`` 网格上的风分量与拟合诊断。方位边界循环连接，适合完整 PPI。斜距两端无法取得完整窗口处保留 NaN。窗口过窄可能导致病态拟合，过宽则削弱局地风切变信号。

.. py:function:: retrieve_vwp(prd, sweeps=None, field_name=None, range_mode='aligned', height_bins=None, height_step=250.0, max_height_m=None, gate_step=1, max_range_km=None, fillvalue=-999.0, min_valid_fraction=0.4, min_valid_count=12, min_azimuth_coverage_deg=180.0, max_condition_number=1000000.0, vertical_smoothing_bins=3, interpolate_gaps=True, max_gap_bins=2)

   垂直风廓线（VWP）按高度分组汇总各圈的 VAD 结果。``sweeps`` 和 ``gate_step`` 同 ``retrieve_vad``。权重随有效样本比例、方位覆盖增大，随残差均方根增大而减小。需可靠的天线海拔。

   - ``height_bins`` 为严格递增的一维海拔分层边界（m）。省略时从海拔 0 m 起，按正浮点层厚 ``height_step`` （m）分层。上限由 ``max_height_m`` （m）或有效库高度最大值决定。
   - ``vertical_smoothing_bins`` 指定垂直平滑窗口的层数，建议用奇数，设为 1 可关闭平滑。平滑保留空层。
   - 布尔参数 ``interpolate_gaps`` 控制是否线性插补上下均有值且连续空层数不超过整数 ``max_gap_bins`` 的缺口。插补层的 ``sample_count`` 仍为 0。

   输出维度 ``height`` 为各层中点海拔（m）。分层左闭右开。``sample_count`` 统计每层贡献的有效距离圈数，``sample_weight`` 为权重之和。

.. literalinclude:: /examples/api/wind.py
   :language: python
   :lines: 17-25

本例首层 40 km 内有 165 个有效 VAD 距离圈、219 个有效 VVP 窗口中心。前三个扫描层汇总的 VWP 各层样本数为 ``[323, 273, 149, 52, 0, 0]``。最高两层无有效反演，不能按静风解释。

多高度水平风网格
--------------------

.. py:function:: retrieve_wind_volume_xy(prd, XRange, YRange, level_heights, sweeps=None, field_name=None, range_mode='aligned', az_num=91, bin_num=9, azimuth_step=3, range_step=3, max_range_km=None, fillvalue=-999.0, min_valid_fraction=0.7, min_valid_count=20, min_azimuth_coverage_deg=0.0, min_azimuth_sector_count=2, max_condition_number=1000000000.0, horizontal_radius_m=None, max_horizontal_radius_m=None, horizontal_min_neighbors=3, vertical_tolerance_m=None, max_vertical_gap_m=None, workers=1, max_selected_sweeps=6, sweep_min_valid_fraction=0.01, sweep_min_valid_count=8, sweep_min_azimuth_sector_count=2, sweep_max_median_fit_rmse=10.0, sweep_max_condition_number=None)

   在多层 VVP 结果上重建定高水平风。水平方向采用结合样本质量的反距离平方加权。垂直方向优先合并高度容差内的样本，否则在上下两个有效高度之间线性插值。先核实天线海拔。窗口、采样和拟合判据同 ``retrieve_vvp``，这里两个采样步长默认均为 3。

   .. list-table::
      :header-rows: 1
      :widths: 42 58

      * - 参数
        - 类型与约束
      * - ``XRange``、``YRange``、``level_heights``
        - 一维数组，依次为向东、向北的站心距离和严格递增的海拔高度（m）。
      * - ``sweeps``
        - 整数或层号序列指定扫描层。``'all'`` 使用所有层。``None`` 和 ``'auto'`` 启用自动选层。
      * - ``horizontal_radius_m``、``max_horizontal_radius_m``、``horizontal_min_neighbors``
        - 初始和最大搜索半径（浮点数，m）及最少邻点数（正整数）。默认初始半径取较粗网格间距的 2.5 倍，至少 1500 m。邻点不足时默认扩大至两倍，仍不足则保留缺测。
      * - ``vertical_tolerance_m``、``max_vertical_gap_m``
        - 合并样本的高度容差和允许线性插值的最大高度间隔（正浮点数，m）。省略时按目标层间距确定，单个高度时分别为 500 m 和 1000 m。
      * - ``workers``、``max_selected_sweeps``
        - 正整数，分别为并行进程数和自动选取的最大层数。
      * - ``sweep_min_valid_fraction``、``sweep_min_valid_count``
        - 自动选层时，有限 VVP 结果的最小占比（浮点数）与个数（整数）。
      * - ``sweep_min_azimuth_sector_count``、``sweep_max_median_fit_rmse``、``sweep_max_condition_number``
        - 自动选层时，扇区数中位数下限、残差均方根中位数上限（m/s）、条件数中位数上限。最后一项省略时沿用 ``max_condition_number``。

   自动选层时若全部不满足门限，仍可能选取有有限结果且得分最高的一层。检查 ``attrs["selected_sweeps"]`` 和 ``attrs["rejected_sweep_reasons"]``。

   输出维度为 ``(z_wind, x_wind, y_wind)``。除水平风外，检查 ``source_sweep_count``、``neighbor_count`` 和 ``sweep_spread_m``。``quality_score`` 为 0–100 的经验评分。``quality_flag`` 为 0、1、2、3 时依次表示无效、低可信度、可用、高可信度。

.. py:function:: retrieve_wind_volume_lonlat(prd, XLon, YLat, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)

   ``XLon``、``YLat`` 分别为经度、纬度一维数组（°）。需有效的雷达经纬度与海拔。其余参数及关键字选项同 ``retrieve_wind_volume_xy``。输出维度为 ``(z_wind_geo, lon_wind, lat_wind)``，经度在纬度之前。

.. literalinclude:: /examples/api/wind.py
   :language: python
   :lines: 28-36

两份结果均为 ``(2, 11, 11)``，有效东向风分量分别为 152 和 167 个。两套网格的实际采样位置不同。

数组兼容接口
----------------

.. py:function:: vad(azimuth, elevation, PPI_Vr, fillvalue=-999.0)

   对单圈的 ``PPI_Vr`` 一维速度数组（m/s）拟合。角度、缺测标记同 ``fit_vad_ring``。返回浮点数元组 ``(u, v)`` （m/s），未通过拟合时抛出 ``ValueError``。

.. py:function:: VAD(azimuth, elevation, PPI_Vr, fillvalue=-999.0)

   ``vad`` 的兼容写法，输入与返回值相同。

.. py:function:: vvp(azimuth, elevation, PPI_Vr, az_num, bin_num, fillvalue=-999.0)

   输入已经按方位排列的二维速度数组 ``PPI_Vr`` （径向，距离库），单位 m/s。``azimuth``、``elevation`` 为角度数组（°），仰角也可用标量。两个窗口尺寸同 ``retrieve_vvp``。返回同形 float32 数组 ``(u, v)`` （m/s）。无效值以 ``fillvalue`` 填充。

.. py:function:: VVP(azimuth, elevation, PPI_Vr, az_num, bin_num, fillvalue=-999.0)

   ``vvp`` 的兼容写法，输入与返回值相同。

.. literalinclude:: /examples/api/wind.py
   :language: python
   :lines: 39-43

参考文献
------------

.. py:data:: WIND_REFERENCE_NOTES

   按方法名索引文献字符串列表的字典。以下文献介绍单雷达风场反演的理论背景，程序中的局地窗口和筛选方法见上文。

- Browning, K. A. & R. Wexler (1968). The determination of kinematic properties of a wind field using Doppler radar. *Journal of Applied Meteorology*, 7, 105–113.
- Waldteufel, P. & H. Corbin (1979). On the analysis of single-Doppler radar data. *Journal of Applied Meteorology*, 18, 532–542.

相关案例见 :doc:`../VR`。绘制速度场和风廓线见 :doc:`draw`。
