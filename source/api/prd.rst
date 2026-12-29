体积扫描对象 PRD
====================

.. raw:: html

   <span id="prd-api"></span>

.. py:currentmodule:: pycwr.core.NRadar

``pycwr.core.NRadar.PRD`` 保存一次体积扫描的观测、坐标和派生产品。通常使用 :doc:`read_auto <io>` 创建对象。扫描层从 0 编号，分离扫描配对后的编号可能与文件中的原始编号不同。

从 :doc:`入门教程 <../quickstart>` 获取 ZG170 标准格式基数据，从 :doc:`南京观测案例 <../gallery>` 获取 Z9250 的 SAB 文件。保留原文件名，在资料目录运行脚本。

属性与扫描信息
---------------

.. py:attribute:: PRD.scan_info

   ``xarray.Dataset``，包含站址、频率（GHz）、扫描方式、起止时间和逐层参数。``fixed_angle`` 为 PPI 的仰角或 RHI 的方位角（°）。``nyquist_velocity`` 单位为 m/s，``unambiguous_range`` 单位为 m。``beam_width`` 由 360° 除以该层径向数估算，不能替代天线标定波束宽度。

   ``unambiguous_range`` 的物理含义取决于原始记录。SAB 的 ``URange`` 表示不模糊距离。WSR-98D 和 PA 取第一脉冲重复频率对应的最大可探测距离 ``MaximumRange``，SC/CD 和 CC 取该层最大可测距离。以 ZG170 首层为例，记录的最大可探测距离为 73,000 m，末库中心斜距为 72,975 m。计算采样位置时应读取相应物理量的 ``range`` 坐标。

.. py:attribute:: PRD.fields

   逐层 ``xarray.Dataset`` 的列表。各物理量共用该层的对齐网格，通常以 ``time`` 和 ``range`` 为维度。距离为斜距（m），``x``、``y`` 分别为站心东、北坐标（m），``z`` 为海拔高度（m）。``spot_blank`` 如存在，为逐径向消隐标志。

   ``dBT``、``dBZ``、``CC``、``ZDR``、``ZDRc``、``KDP`` 和 ``KDPc`` 的默认属性中省略了 ``valid_min`` 和 ``valid_max``，避免在回读 NetCDF 文件时自动屏蔽超出参考范围的观测值或质控结果。使用前仍需检查数据质量。

.. py:attribute:: PRD.extended_fields

   按字段名与层号索引的字典，保存与对齐网格不同的原生观测和距离坐标。使用 ``get_native_sweep_field`` 读取。

.. py:attribute:: PRD.sitename

   站名字符串。不能据此判定经纬度是否有效。

.. py:attribute:: PRD.nsweeps
                  PRD.nrays

   整数，分别为扫描层数和整次体扫径向数。

.. py:attribute:: PRD.effective_earth_radius

   用于波束几何计算的等效地球半径（浮点数，m）。

.. py:attribute:: PRD.metadata

   描述体积扫描、站点和来源格式的字典。可用键随源文件而异。

.. py:attribute:: PRD.product

   存储组合反射率、等高面产品和风场等结果的 ``xarray.Dataset``，初始为空。

.. py:attribute:: PRD.PyartRadar

   可选的 Radar 对象或 ``None``，用于缓存或补充导出元数据。需要指定字段和距离轴时调用 ``to_pyart_radar``。

.. py:method:: PRD.summary()

   返回整次体扫摘要字典，键包括 ``site``、``scan_type``、``fields`` 和 ``sweeps``。该结果会缓存，直接修改摘要不会更新观测。

.. py:method:: PRD.sweep_summary()

   返回逐层字典列表。每项包含固定角、径向数、对齐与原生字段及各自末库中心斜距（m）。

.. py:method:: PRD.available_fields(sweep=None, range_mode=None)

   返回字段名列表。``sweep`` 为整数，省略时取各层并集。``range_mode`` 默认为对齐网格，``"native"`` 也检查原生网格。字段存在不保证含有有效观测。

距离库与特殊码
---------------

``sweep`` 为层号（整数），``field_name`` 为实际字段键（字符串）。用同一距离模式和排序顺序提取观测与掩码。若需要逐库比较多个物理量，应选 ``range_mode="aligned"`` 并核对坐标。

.. py:classmethod:: PRD.field_alias_candidates(field_name)

   类方法，输入字段名或元数据名，按优先顺序返回候选名元组。例如 ``"Zc"`` 的候选项为 ``("Zc", "dBZ")``，``"reflectivity"`` 的候选项为 ``("reflectivity", "dBZ", "Zc")``。

.. py:method:: PRD.resolve_field_name(field_name, sweep=None, range_mode=None, required=True)

   返回指定层或整次体扫中第一个可用的候选名（字符串）。未找到时默认抛出 ``KeyError``，``required=False`` 时返回 ``None``。原始场与订正场可互为候选。需要区分两者时，先核对返回的实际字段名，再传给 ``get_sweep_field``。

.. py:method:: PRD.get_sweep_field(sweep, field_name, range_mode=None, sort_by_azimuth=False)

   返回二维 ``xarray.DataArray`` （径向、距离库）。``range_mode=None`` 对 ``dBZ``、``Zc`` 优先使用原生距离库，其余使用对齐网格。``sort_by_azimuth=True`` 按方位角升序返回。缺测为 NaN，字段名不匹配时抛出 ``KeyError``。

.. py:method:: PRD.get_native_sweep_field(sweep, field_name)

   返回原生距离库上的二维 ``xarray.DataArray``。未单独保留原生网格时，返回 ``fields[sweep][field_name]``。

.. py:method:: PRD.has_extended_field(sweep, field_name)

   有单独保存的原生网格时返回 ``True``，否则返回 ``False``。

.. py:method:: PRD.get_vol_data(field_name='dBZ', fillvalue=-999.0, range_mode=None, max_range_km=None)

   按固定角和方位角排序，将 ``field_name`` 的数据写入 ``vol``，返回 ``None``。``fillvalue`` 为替换 NaN 的浮点数。``max_range_km`` 限制斜距（km），若限距小于首库中心，仍保留首库。

.. py:attribute:: PRD.vol

   最近一次 ``get_vol_data`` 生成的元组，未生成时为 ``None``。依次为逐层方位角、逐层斜距、固定角数组、逐层观测矩阵、海拔（m）、经度（°）、纬度（°）。

:download:`下载 prd_fields.py </examples/api/prd_fields.py>`

.. literalinclude:: /examples/api/prd_fields.py
   :language: python

南京首层原生雷达反射率因子有 460 库，库距 1 km，末库中心为 460 km。对齐至多普勒网格后有 920 库，库距 250 m，末库中心为 230 km。重采样增加库数，未增加独立观测。

识别距离库状态
^^^^^^^^^^^^^^^

.. py:attribute:: PRD.gate_flags
                  PRD.below_threshold
                  PRD.range_folded

   ``gate_flags`` 为按特殊码、字段和层号组织的位压缩掩码字典。后两项为码 0 和 1 的字典视图，缺少对应标志时为空。使用以下方法取得逐库布尔值。

.. py:method:: PRD.get_gate_mask(sweep, field_name, code, range_mode=None, sort_by_azimuth=False)

   返回与 ``get_sweep_field`` 同形状、同次序的布尔 ``numpy.ndarray``。整数 ``code`` 可取 0（信号低于门限）、1（距离折叠）、2（未扫描）或 4（保留）。后两项仅在有相应记录时可识别。没有对应标记时全为 ``False``。普通 NaN 和补齐的空库不能还原特殊码。

.. py:method:: PRD.get_below_threshold(sweep, field_name, range_mode=None, sort_by_azimuth=False)
               PRD.get_range_folded(sweep, field_name, range_mode=None, sort_by_azimuth=False)

   分别等价于指定码 0 和码 1。距离折叠与多普勒速度模糊属于不同现象。

.. py:method:: PRD.ordered_az(inplace=False)

   按方位角稳定排序。默认返回对齐网格上的 ``AzimuthSortedPRD`` 视图；``inplace=True`` 修改当前对象并返回 ``None``。

.. py:class:: AzimuthSortedPRD(scan_info=None, fields=None, product=None, effective_earth_radius=None, *, metadata=None, gate_flags=None)

   ``ordered_az`` 的返回类型，兼容名称为 ``PRD_AZ``。构造参数与同名属性对应，直接构造时不会自动排序。优先由 PRD 完成观测和标志的同步排序。

.. py:attribute:: AzimuthSortedPRD.fields
                  AzimuthSortedPRD.scan_info
                  AzimuthSortedPRD.product

   依次为排序后的逐层数据集列表、扫描信息数据集及产品数据集。``ordered_az()`` 返回的视图初始无产品。

.. py:attribute:: AzimuthSortedPRD.metadata
                  AzimuthSortedPRD.effective_earth_radius
                  AzimuthSortedPRD.gate_flags

   元数据字典、等效地球半径（m）和排序后对齐网格的压缩标志字典。

.. py:method:: AzimuthSortedPRD.get_gate_mask(sweep, field_name, code, range_mode=None, sort_by_azimuth=False)
               AzimuthSortedPRD.get_below_threshold(sweep, field_name, range_mode=None, sort_by_azimuth=False)
               AzimuthSortedPRD.get_range_folded(sweep, field_name, range_mode=None, sort_by_azimuth=False)

   参数和返回形状同 PRD 的掩码方法。视图仅有已排序的对齐网格，``range_mode`` 和 ``sort_by_azimuth`` 不会切换网格或重新排序。

:download:`下载 prd_flags.py </examples/api/prd_flags.py>`

.. literalinclude:: /examples/api/prd_flags.py
   :language: python

产品与数据交换
---------------

``XRange``、``YRange`` 为一维站心坐标数组，向东和向北为正（m）。``XLon``、``YLat`` 为一维经纬度数组（°）。``level_height`` 为单个海拔高度（m），``level_heights`` 为一维海拔高度数组，建议严格递增。水平维度先东后北，多层产品将高度置于首维。

下列反射率产品方法从 ``dBZ`` 字段计算，返回 ``None`` 并更新 ``product``。默认使用原生距离库，变量名附加 ``_native``。使用 ``range_mode="aligned"`` 时无此后缀。缺测为 NaN，标志变量除外。

重算 CR 或 CAPPI 时，可以改变该产品独用的坐标轴，包括网格点数。若其他变量也依赖该轴，改动坐标会抛出 ``ValueError``，即使点数不变也是如此。例如，同一体扫的 ``CR`` 和 ``CR_native`` 需使用相同的水平网格。

.. py:method:: PRD.add_product_CR_xy(XRange, YRange, range_mode=None)
               PRD.add_product_CR_lonlat(XLon, YLat, range_mode=None)

   将各仰角观测插值到同一水平网格，逐点取有效最大值，生成二维组合反射率 ``CR`` 或 ``CR_geo`` （dBZ）。最大值在不同位置可能来自不同高度。

.. py:method:: PRD.add_product_CAPPI_xy(XRange, YRange, level_height, range_mode=None)
               PRD.add_product_CAPPI_lonlat(XLon, YLat, level_height, range_mode=None)
               PRD.add_product_CAPPI_3d_xy(XRange, YRange, level_heights, range_mode=None)

   在指定高度插值，生成二维 ``CAPPI_2000``、``CAPPI_geo_2000`` （以 2000 m 为例）或三维 ``CAPPI_3D`` （dBZ）。产品名称使用整数高度，不能用同一整数米内的多个高度区分产品。

.. py:method:: PRD.add_product_VIL_xy(XRange, YRange, level_heights, range_mode=None, blind_method='mask', min_dbz=18.0, max_dbz_cap=56.0)
               PRD.add_product_VIL_lonlat(XLon, YLat, level_heights, range_mode=None, blind_method='mask', min_dbz=18.0, max_dbz_cap=56.0)

   二维垂直积分液态水含量 ``VIL`` 或 ``VIL_geo`` （kg/m²）。先在定高层插值，以 ``min_dbz`` 为下限、``max_dbz_cap`` 为上限（均为 dBZ），将雷达反射率因子转换为等效液态水含量，再沿高度用梯形法积分。低于阈值和缺测的层对积分贡献为零，整列无合格值或仅提供一层时返回缺测。冰相粒子和未观测高度会影响估算。

.. py:method:: PRD.add_product_ET_xy(XRange, YRange, level_heights, range_mode=None, blind_method='mask', threshold_dbz=18.0)
               PRD.add_product_ET_lonlat(XLon, YLat, level_heights, range_mode=None, blind_method='mask', threshold_dbz=18.0)

   二维回波顶高 ``ET`` 或 ``ET_geo`` （海拔，m）。在最高达到 ``threshold_dbz`` （dBZ）的层与上方首个相邻有效低值层之间插值。若紧邻上层缺测，不跨层插值。``ET_TOPPED`` 或 ``ET_TOPPED_geo`` 为 1 表示最高网格层仍达到阈值，所得高度仅为下界。

VIL 和 ET 的 ``blind_method`` 默认 ``"mask"``。``"nearest_gate"``、``"lowest_sweep"``、``"hybrid"`` 和 ``"nearest_valid"`` 会在不同条件下使用邻近距离库或仰角层。对过顶盲区和最低仰角以下的外推应单独评估。算法背景见 Greene 与 Clark（1972，*Monthly Weather Review*，100，548–552）及 `Lakshmanan 等（2013） <https://doi.org/10.1175/WAF-D-12-00084.1>`_。

.. py:function:: grid_3d_network_xy(radars, XRange, YRange, level_heights, field_name='dBZ', fillvalue=-999.0, lon_0=None, lat_0=None, range_mode=None)

   ``radars`` 为非空 PRD 列表。将各站插值到公共方位等距投影后逐点取最大值，返回 ``xarray.Dataset``，其中 ``network_3d`` 的维度为 ``(z, x, y)``。投影中心 ``lon_0``、``lat_0`` 默认分别取站点经纬度均值（°）。``fillvalue`` 标记内部缺测，输出用 NaN。算法不匹配观测时间，需预先筛选同步资料。结果单位属性固定为 dBZ，宜用于雷达反射率因子，不能按最大值合成不同雷达的径向速度。

:download:`下载 prd_products.py </examples/api/prd_products.py>`

.. literalinclude:: /examples/api/prd_products.py
   :language: python

南京 23 个定高层的 ``CAPPI_3D_native`` 形状为 ``(23, 61, 51)``。最后一步仅用一个站核对公共网格，不能证明多站拼图的时空一致性。多站处理见 :doc:`../interp`。

垂直剖面与 RHI
------------------

.. py:method:: PRD.extract_section(start, end, field_name='dBZ', point_units='km', interpolation='linear', range_mode=None, sample_spacing=None)

   对 PPI 体积扫描沿站心平面线段取样。``start``、``end`` 为不同的东、北坐标二元组，``point_units`` 可选 ``"km"`` 或 ``"m"``。``sample_spacing`` 始终为正的米数，默认取首层首两个距离库的间距。``interpolation`` 对连续场仅支持 ``"linear"``，对分类和掩码字段使用最近邻。

.. py:method:: PRD.extract_section_lonlat(start_lonlat, end_lonlat, field_name='dBZ', interpolation='linear', range_mode=None, sample_spacing=None)

   ``start_lonlat`` 和 ``end_lonlat`` 依次为起止点的（经度，纬度）二元组，单位为度。先投影到站心方位等距平面，再按直线取样。``sample_spacing`` 和插值规则与 ``extract_section`` 相同。

.. py:method:: PRD.extract_rhi(azimuth=None, field_name='dBZ', range_mode=None)

   PPI 体积扫描必须给出 ``azimuth`` （自正北顺时针，°），结果为插值剖面。原生 RHI 资料按最接近的实测方位角选取，省略方位角或等距时优先选首个扫描。

上述三个方法返回 ``xarray.Dataset``。场值及 ``x``、``y``、``z``、``range``、``distance_ground`` 等变量以 ``(sweep, distance)`` 为维度，长度和高度单位为 m。``distance`` 是剖面采样轴，``distance_ground`` 为距雷达的地面距离。``source_sweep`` 标识来源层。有特殊码时检查 ``gate_code``。

剖面按候选名选择字段。图题与单位应以 ``section.attrs["field_name"]`` 和相应变量的属性为准。例如，南京样本缺少订正后的雷达反射率因子 ``Zc``，请求该字段时得到的是 ``dBZ`` 剖面。

.. py:method:: PRD.get_RHI_data(az, field_name='dBZ', range_mode=None)
               PRD.get_vcs_data(start_point, end_point, field_name, range_mode=None)

   保留的绘图接口。``az`` 为方位角（°），``start_point``、``end_point`` 为站心坐标（m）。返回三个列表，依次为水平距离网格（m）、高度网格（m）、原字段值。PPI 剖面每层场值形状为 ``(1, N)``，边界网格为 ``(2, N)``。

   返回值不含字段名。这两个接口接受同一物理量的字段键和元数据名（如 ``dBZ`` 与 ``reflectivity``）。若请求的订正场只有原始场可用，或反之，抛出 ``KeyError``。

:download:`下载 prd_sections.py </examples/api/prd_sections.py>`

.. literalinclude:: /examples/api/prd_sections.py
   :language: python

南京站东西向 120 km 剖面包含 9 个扫描层和 121 个采样点。45° 剖面由 PPI 插值得到，不能视为原生 RHI 观测。

双偏振质控与水凝物分类
----------------------

以下方法的 ``sweeps`` 为层号序列，``None`` 处理全部层。``inplace=False`` 返回处理后的 PRD 副本；``True`` 修改并返回原对象。处理结果使用对齐网格。

.. py:method:: PRD.apply_dualpol_qc(sweeps=None, inplace=False, band='C', use_existing_kdp=True, clear_air_mode='label', clear_air_max_ref=15.0, clear_air_max_rhohv=0.97, clear_air_max_phidp_texture=10.0, clear_air_max_snr=20.0)

   每层须含 ``dBZ`` 和至少一种相位观测 ``KDP`` 或 ``PhiDP``，且至少有两个距离库。``band`` 选择与实际波段相符的衰减系数。``use_existing_kdp=True`` 优先用已有比差分相位，否则需要差分相位。``clear_air_mode`` 为 ``"label"``、``"mask"`` 或 ``"ignore"``。四个晴空判据上限依次为雷达反射率因子的对数值（dBZ）、相关系数（无量纲）、差分相位纹理（°）、信噪比（dB）。参见 :doc:`qc_interp`。

.. py:method:: PRD.classify_hydrometeors(sweeps=None, inplace=False, **kwargs)
               PRD.add_hydrometeor_classification(sweeps=None, **kwargs)

   按距离库计算水凝物类别，默认写入 ``HCL``。第二个方法始终原位更新并返回 PRD。``**kwargs`` 转交 :doc:`分类函数 <retrieve>`，包括 ``band``、``method``、``profile_height`` （m）、``profile_temperature`` （°C）。温度廓线须成对提供，缺少温度约束时应谨慎解释相态。

:download:`下载 prd_qc.py </examples/api/prd_qc.py>`

.. literalinclude:: /examples/api/prd_qc.py
   :language: python

ZG170 首层分类结果形状为 ``(363, 973)``。脚本只核对两种调用方式的输出一致性，未用独立观测评估分类准确率。

水平风反演
---------------

``field_name`` 默认优先选 ``Vc``，其次为 ``V``。显式指定时仅使用所选径向速度场。应先检查速度退模糊和方位覆盖。``range_mode`` 默认为 ``"aligned"``。``sweeps`` 指定层号或层号序列，省略时速度方位显示和风廓线处理全部层，三维网格反演自动选层。``**kwargs`` 传递给 :doc:`对应反演函数 <wind>`，如 ``max_range_km`` （km）、采样步长和拟合质量阈值。

.. py:method:: PRD.retrieve_vad(sweeps=None, field_name=None, range_mode='aligned', **kwargs)

   逐距离圈拟合径向速度的方位变化，返回维度为 ``(sweep, gate)`` 的 ``xarray.Dataset``。要求同一距离圈上的风场近似均匀。

.. py:method:: PRD.retrieve_vvp(sweep, field_name=None, range_mode='aligned', **kwargs)

   在单层 ``sweep`` （整数）的局部窗口内拟合水平风。返回维度为 ``(azimuth, range)`` 的 ``xarray.Dataset``。过窄的方位窗口会使拟合病态。

.. py:method:: PRD.retrieve_vwp(sweeps=None, field_name=None, range_mode='aligned', **kwargs)
               PRD.add_product_VWP(sweeps=None, field_name=None, range_mode='aligned', **kwargs)

   将 VAD 估计汇总为 ``height`` 维的风廓线数据集。``add_product_VWP`` 同时把风分量、风速、风向、样本数和拟合均方根误差写入 ``product`` 的 ``VWP_*`` 变量。样本数为零的插补层没有直接拟合样本。

.. py:method:: PRD.retrieve_wind_volume_xy(XRange, YRange, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)
               PRD.retrieve_wind_volume_lonlat(XLon, YLat, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)

   根据局地 VVP 反演结果重建多个高度上的水平风，返回 ``xarray.Dataset``。维度分别为 ``(z_wind, x_wind, y_wind)`` 和 ``(z_wind_geo, lon_wind, lat_wind)``。坐标与定高产品约定相同。

.. py:method:: PRD.add_product_WIND_VOLUME_xy(XRange, YRange, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)
               PRD.add_product_WIND_VOLUME_lonlat(XLon, YLat, level_heights, sweeps=None, field_name=None, range_mode='aligned', **kwargs)

   返回相同的风场数据集，另将估计值及质量指标存入 ``product``，前缀分别为 ``WIND_VOLUME_`` 和 ``WIND_VOLUME_geo_``。

各类输出的 ``u``、``v`` 分别为东、北向风速（m/s），``wind_direction`` 为气象风向（自正北顺时针的来向，°）。无有效拟合的点保留缺测。三维网格仅描述水平风随空间的分布，不能据此直接得到垂直速度。

:download:`下载 prd_wind.py </examples/api/prd_wind.py>`

.. literalinclude:: /examples/api/prd_wind.py
   :language: python

南京样本的两个风场网格均有 4 层、21×17 个水平格点。统计有效估计数时应逐分量检查有限值，不能用总格点数替代。参见 :doc:`../VR`。

文件与对象转换
---------------

下列方法的 ``field_names``、``range_mode``、``use_external`` 和 ``strict`` 的类型、默认行为与示例见 :doc:`exchange`。转换结果可能缓存，修改字段后重新导出时应设 ``force_rebuild=True``。

.. py:method:: PRD.to_pyart_radar(range_mode=None, field_names=None, use_external=None, strict=False, force_rebuild=False)
               PRD.ToPyartRadar(**kwargs)

   返回使用公共距离轴的 Radar 对象。``ToPyartRadar`` 为兼容名称，参数按关键字传入。 :download:`旧接口示例 </examples/api/readers_legacy.py>` 用南京和 ZG170 两份资料核对径向数。

.. py:method:: PRD.to_xradar_sweeps(range_mode=None, field_names=None, force_rebuild=False)
               PRD.to_xradar(range_mode=None, field_names=None, strict=True, force_rebuild=False)

   前者返回逐层 ``xarray.Dataset`` 的有序字典，后者返回分组 DataTree。后者在 ``strict=False`` 且缺少 DataTree 实现时可返回前者的结构。 用 :download:`exchange_objects.py </examples/api/exchange_objects.py>` 对照 ZG170 导出至 Py-ART 和 xradar 后的距离轴和字段。

.. py:method:: PRD.to_wsr98d(filename, **kwargs)
               PRD.to_sab(filename, **kwargs)
               PRD.to_nexrad_level2_msg31(filename, **kwargs)
               PRD.to_nexrad_level2_msg1(filename, **kwargs)

   ``filename`` 为目标路径，``**kwargs`` 与 :doc:`相应文件写出函数 <exchange>` 一致。返回绝对路径字符串。默认保护已有文件。 分别下载 :download:`WSR-98D 与 SAB 回读示例 </examples/api/exchange_files.py>` 和 :download:`NEXRAD 回读示例 </examples/api/exchange_methods.py>`。

从已有数组建立 PRD
----------------------

.. py:class:: PRD(fields, scan_type, time, range, azimuth, elevation, latitude, longitude, altitude, sweep_start_ray_index, sweep_end_ray_index, fixed_angle, bins_per_sweep, nyquist_velocity, frequency, unambiguous_range, nrays, nsweeps, sitename, pyart_radar=None, effective_earth_radius=None, extended_fields=None, metadata=None, gate_flags=None, spot_blank=None)

   用于已有物理量矩阵和逐径向扫描参数的情形。构造时直接使用给定数据，调用者应先检查单位、坐标次序和扫描层边界。

.. list-table::
   :header-rows: 1
   :widths: 36 64

   * - 参数
     - 类型及约束
   * - ``fields``、``range``
     - 字段名到二维数组（全卷径向数，最大库数）的字典，或逐层字段字典列表。距离为一维库中心斜距数组（m）或逐层数组元组。
   * - ``time``、``azimuth``、``elevation``
     - 每条径向的日期时间、方位角（自正北顺时针，°）、仰角（°），均为一维数组。
   * - ``scan_type``、``sitename``
     - 扫描方式字符串（如 ``"ppi"`` 或 ``"rhi"``）和站名字符串。
   * - ``latitude``、``longitude``、``altitude``
     - 站点纬度（°）、经度（°）、海拔（m），浮点数。``frequency`` 为工作频率（GHz）。
   * - ``nrays``、``nsweeps``
     - 总径向数、总层数，均为整数。每层参数数组长度为 ``nsweeps``。
   * - ``sweep_start_ray_index``、``sweep_end_ray_index``
     - 每层首、末径向索引，均为从零计数的整数数组，包含末项。
   * - ``fixed_angle``、``bins_per_sweep``
     - 每层固定角（°）和实际距离库数（整数）。
   * - ``nyquist_velocity``、``unambiguous_range``
     - 逐层奈奎斯特速度（m/s）与原始记录的距离参数（m），含义见上文 ``scan_info``。
   * - ``pyart_radar``、``effective_earth_radius``
     - 可选的 Radar 对象和等效地球半径（m），默认见 :doc:`io`。
   * - ``extended_fields``、``metadata``、``gate_flags``
     - 可选的原生网格数据、元数据与压缩标志字典。只有与新层号和距离轴一致时才能传入。
   * - ``spot_blank``
     - 可选的逐径向消隐标志数组。仅记录标志，不批量更改物理量。

下面用 ZG170 首层的对齐数据构造只含 ``dBZ`` 的单层对象。示例未复制原文件格式特有的元数据和特殊码。

:download:`下载 prd_construct.py </examples/api/prd_construct.py>`

.. literalinclude:: /examples/api/prd_construct.py
   :language: python
