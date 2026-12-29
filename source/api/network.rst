雷达组网与空间插值
========================

.. py:currentmodule:: pycwr.interp

对同一时段的多部雷达资料，可在共同的投影平面与海拔高度上拼图。先核对站址、观测时刻和参量定义。径向速度反映散射体沿各自雷达波束方向的运动，不能像雷达反射率因子一样直接合成。

选取临近时次
------------------------

.. py:function:: parse_radar_time_from_filename(path)

   从文件名（字符串或 Path）提取 14 位时间，返回无时区的 ``datetime``。缺少时间会触发 ``ValueError``。文件名时刻不保证与记录头相同，见 :doc:`../cases/sc`。

.. py:function:: discover_radar_files(radar_dirs, pattern='*.bin*')

   传入每站一个目录的路径序列 ``radar_dirs`` 和文件名匹配模式 ``pattern``。返回以目录名为键、排序后的 Path 列表为值的字典。同名目录用完整路径区分。

.. py:function:: select_radar_files(radar_dirs, target_time, tolerance_minutes=10, pattern='*.bin*')

   ``target_time`` 可用 ISO 时间字符串或 datetime。无时区时按 UTC 处理。每站取 ``tolerance_minutes`` 分钟以内时间差绝对值最小的文件。返回字典列表，每项包含站点标识、路径、扫描时间及时间差（秒）。全部未命中时抛出 ``ValueError``。

.. py:function:: build_latlon_grid(lon_min, lon_max, lat_min, lat_max, lon_res_deg, lat_res_deg)

   以度为单位给出经纬度上下界和正网格间距（浮点数）。返回一维经度、纬度和两张 (纬度数, 经度数) 的经纬度网格。

.. py:function:: load_network_config(config_path, inplace=False)

   读取 JSON、TOML（需 tomllib）或 YAML（需 PyYAML）文件路径，返回配置字典。可用 ``network`` 键包裹参数。``inplace=True`` 会修改当前进程的全局配置。

在 :doc:`../quickstart` 的 ZG170 目录运行。目标时间与文件名相差 0 秒，三维场形状为 (4, 51, 51)，组合反射率（CR）有 1 635 个有效格点。脚本写入 ``grid.json`` 和 ``mosaic.nc`` 并回读比对。请在独立目录中执行。

:download:`下载 network.py </examples/api/network.py>`

.. literalinclude:: /examples/api/network.py
   :language: python

生成三维拼图
------------------------

.. py:function:: run_radar_network_3d(target_time, config_path=None, radar_dirs=None, lon_min=None, lon_max=None, lat_min=None, lat_max=None, lon_res_deg=None, lat_res_deg=None, level_heights=None, product_level_heights=None, field_names=None, output_products=None, output_path=None, time_tolerance_minutes=None, composite_method=None, influence_radius_m=None, fillvalue=None, effective_earth_radius=None, field_range_mode=None, max_range_km=None, parallel=None, max_workers=None, blind_method=None, use_qc=None, qc_method=None, qc_band=None, qc_use_existing_kdp=None, qc_fallback=None, qc_clear_air_mode=None, qc_clear_air_max_ref=None, qc_clear_air_max_rhohv=None, qc_clear_air_max_phidp_texture=None, qc_clear_air_max_snr=None, plot_overview=None, plot_style=None, plot_canvas_px=None, plot_height_levels=None, plot_output_dir=None, plot_format=None, plot_product_for_levels=None, coverage_policy=None, quality_weight_terms=None, range_decay_m=None, beam_radius_ref_m=None, vertical_gap_ref_deg=None, qc_weight_field=None, blockage_config=None, vil_min_dbz=None, vil_max_dbz_cap=None, et_threshold_dbz=None, pattern=None, lon_0=None, lat_0=None, *, plot=None, missing_color='white', under_color='white', reflectivity_mode='precipitation', transparent=None)

   返回 ``xarray.Dataset``，三维场按 (z, lat, lon) 排列，二维产品按 (lat, lon) 排列，缺测值为 NaN。未显式指定的参数从 ``config_path`` 对应文件或程序配置中读取。签名里的 ``None`` 表示未显式指定。使用自定义配置文件时请列全网格和目录。

组网前，程序从 WSR-98D、PA、CC（含 ``CINRAD-CC-D``）和 SC/CD 文件头预读站点经纬度与海拔。SAB 记录不含站址，需按文件名中的站号查表。查不到站号、经纬度或海拔含 NaN 或无穷值、经纬度越界时，程序抛出 ``ValueError``。选时仍依据文件名中的时间。

网格与产品
^^^^^^^^^^^^^^^^^^^^^^^^

``target_time``、``radar_dirs``、``pattern``、``time_tolerance_minutes``
   选时规则同 ``select_radar_files``，默认匹配 ``*.bin*``，容差 10 min。配置文件中的匹配模式键为 ``file_pattern``。

``lon_min``、``lon_max``、``lat_min``、``lat_max``、``lon_res_deg``、``lat_res_deg``
   同 ``build_latlon_grid``，默认间距 0.01°。``lon_0`` 和 ``lat_0`` 为投影中心（°），默认取站点经纬度均值。``effective_earth_radius`` 为等效地球半径（m）。

``level_heights``、``product_level_heights``
   输出海拔高度与产品计算高度，均为一维数值序列（m）。当输出多层且未设置产品层时，产品网格在输出高度范围内按 500 m 取样。例中 4 个输出层对应 13 个产品计算层。

``field_names``、``field_range_mode``、``max_range_km``、``fillvalue``
   字段名或名称列表，默认 ``dBZ``。距离模式为字符串或逐字段字典，``dBZ`` 默认 ``native``，其余默认 ``aligned``。默认最大距离 460 km，受实际覆盖限制。计算时使用有限缺测码，默认 −999。

``output_products``、``vil_min_dbz``、``vil_max_dbz_cap``、``et_threshold_dbz``
   默认生成 CR、VIL、ET，传空列表可关闭。CR 取各站组合反射率的最大值，独立于三维合成权重。VIL 下限与上限为 18、56 dBZ，ET 阈值为 18 dBZ。各算法见 :doc:`grid`。

合成与质量控制
^^^^^^^^^^^^^^^^^^^^^^^^

``composite_method``、``influence_radius_m``、``blind_method``、``coverage_policy``
   默认 ``quality_weighted``，影响半径 300 000 m，盲区处理默认 ``hybrid``，仅支持 ``observable_only`` 覆盖策略。核实各格点的 ``coverage_count`` 与 ``blind_mask``。

``quality_weight_terms``、``range_decay_m``、``beam_radius_ref_m``、``vertical_gap_ref_deg``
   默认权重项为 ``range``、``beam``、``vertical``、``qc``、``blockage``。前三项参照尺度为 230 000 m、3 000 m、0.5°。``qc_weight_field`` 默认 ``QC_MASK``。``blockage_config`` 用站点标识映射标量或二维遮挡权重。

``use_qc``、``qc_method``、``qc_band``、``qc_use_existing_kdp``、``qc_fallback``
   默认不启用质控。启用后仅支持 ``dualpol``，默认 C 波段并优先使用已有 KDP。应按实际波段设置。默认 ``original`` 允许质控失败时保留原始场，需核对逐站来源。

``qc_clear_air_mode``、``qc_clear_air_max_ref``、``qc_clear_air_max_rhohv``、``qc_clear_air_max_phidp_texture``、``qc_clear_air_max_snr``
   默认标记模式 ``label``。四个上限为 15 dBZ、0.97、10° 和 20 dB，筛选条件见 :doc:`qc_interp`。

执行与输出
^^^^^^^^^^^^^^^^^^^^^^^^

``parallel``、``max_workers``、``output_path``
   默认允许并行，可指定工作进程或线程数量上限（正整数）。传入输出路径写 NetCDF。

``plot``、``plot_overview``、``plot_style``、``plot_canvas_px``
   设置 ``plot=False`` 可关闭所有绘图。默认提供输出路径且绘图依赖可用时出图。``plot_overview`` 只控制覆盖图。组合反射率样式可选 ``reference`` （建议 0.01° 或更细，默认 920 × 790 像素）和 ``simple``。

``plot_height_levels``、``plot_output_dir``、``plot_format``、``plot_product_for_levels``
   指定绘图高度序列（m）、目录、格式（默认 PNG）和产品（默认 CAPPI）。``missing_color``、``under_color``、``reflectivity_mode``、``transparent`` 见 :doc:`draw`。

.. py:function:: radar_network_3d_to_netcdf(dataset, output_path)

   将组网结果 ``dataset`` 写入路径 ``output_path``，返回路径字符串。

多站权重
------------------------

.. py:function:: compose_network_volume(radar_volumes, radar_sites_xy, grid_x, grid_y, fillvalue=-999.0, method='exp_weighted', influence_radius_m=300000.0, weight_cache=None, quality_weights=None)

   将同形的三维数组序列 ``radar_volumes`` 合成为 ``(合成值, 有效站数)``，形状均为 (高度, 行, 列)。``radar_sites_xy`` 为 (站数, 2) 坐标，``grid_x`` 和 ``grid_y`` 是二维网格，均以米为单位。无有效贡献时返回 ``fillvalue``。

``method`` 可取 ``max``、``nearest``、``exp_weighted`` （本函数默认）或 ``quality_weighted``。后两者的基础权重为 exp(−4d²/R²)，d 为水平距离，R 为影响半径。可传入各站二维 ``weight_cache`` （最近站法为距离平方）与逐站三维 ``quality_weights``。有效站数在加权前统计。见 :doc:`实测双站拼图 <../cases/network>`。

.. py:currentmodule:: pycwr.interp.RadarInterp

单站网格与诊断
------------------------

.. py:function:: grid_single_radar_to_latlon_3d(prd, field_name, grid_x, grid_y, level_heights, radar_x, radar_y, fillvalue=-999.0, effective_earth_radius=None, range_mode=None, max_range_km=None, blind_method='mask', return_metadata=False)
                 grid_single_radar_cr_to_latlon(prd, field_name, grid_x, grid_y, radar_x, radar_y, fillvalue=-999.0, effective_earth_radius=None, range_mode=None, max_range_km=None)

   输入 ``PRD``、字段名、二维投影坐标和站点偏移量（m）。三维接口还需一维海拔高度数组（m），返回 (z, lat, lon) 数组。``return_metadata=True`` 同时返回距离模式和逐层覆盖范围字典。组合反射率接口返回 (lat, lon) 数组。距离模式与盲区处理见上文。

.. py:function:: build_network_dataset(data_vars, lon, lat, level_heights, selected_radars, target_time, composite_method, influence_radius_m, fillvalue, effective_earth_radius, projection_origin, field_range_mode, blind_method, requested_max_range_km, actual_max_range_km_by_field, actual_max_range_km_by_sweep_by_field, use_qc, qc_method, qc_clear_air_mode, qc_clear_air_max_ref, qc_clear_air_max_rhohv, qc_clear_air_max_phidp_texture, qc_clear_air_max_snr, qc_applied_by_radar, source_field_by_radar, quality_weight_terms, config_path=None)

   将字段名到三维数组的映射 ``data_vars``、一维经纬度与高度轴、选时记录和处理参数封装为 Dataset。``target_time`` 使用 datetime。``projection_origin`` 是经纬度二元组（°）。以字段和站点为键记录请求与实际范围（km），并在 ``source_field_by_radar``、``qc_applied_by_radar`` 中记录原字段及质控状态。完整字典结构见下例。

.. py:function:: plot_network_overview(selected_radars, worker_results, lon_min, lon_max, lat_min, lat_max, output_path, field_name='dBZ')

   按站点记录列表、含站址及范围的 ``worker_results`` 列表和经纬度边界绘制覆盖图。返回文件路径字符串。圆环表示最大距离，不保证每处均有有效回波。

.. py:function:: plot_network_level_diagnostic(lon, lat, level_height, cappi, coverage_count, blind_mask, output_path, field_title='CAPPI', *, missing_color='white', under_color='white', reflectivity_mode='precipitation', transparent=None)

   传入经纬度向量、海拔（m）和同形二维场、有效站数、盲区布尔掩码。返回图片路径。``field_title`` 指定图题，颜色参数同组网入口。

下例在 ZG170 站心 AEQD 网格上生成 ``extent.png`` 和 ``diagnostic.png``。示例只标记近站首库以内区域。

:download:`下载 network_parts.py </examples/api/network_parts.py>`

.. literalinclude:: /examples/api/network_parts.py
   :language: python

散点插值
------------------------

.. py:function:: get_weight(dist, r, method='barnes')

   ``dist`` 为距离数组，``r`` 为同单位的正影响半径。返回同形权重数组。Barnes 使用指数权重，Cressman 的权重为 (r²−d²)/(r²+d²)，截断至非负值。

.. py:function:: radar_interp2d(points, values, xi, around_r, influence_radius=None, method='barnes', fill_value=nan)
                 radar_interp2d_var(points, values, xi, bandwidth=1, method='barnes', fill_value=nan)

   输入点坐标 ``points`` 为 (n, D)，``values`` 为长度 n 的数值向量。``xi`` 为末维 D 的目标点数组或坐标元组。输出保持目标网格形状。无有效正权样本时用 ``fill_value`` （默认 NaN）。固定搜索半径 ``around_r`` 和权重半径 ``influence_radius`` 与输入坐标同单位，后者默认等于前者。

变半径插值使用站心坐标（m）与 ``bandwidth`` （非负波束宽度，°）。默认半径（m）为 500 + 50 × 水平距离（km）× 波束宽度（°）。两种方法均可选择 ``"barnes"`` 或 ``"cressman"``。参见 Barnes (1964), *Journal of Applied Meteorology*, 3, 396–409 和 Cressman (1959), *Monthly Weather Review*, 87, 367–374。这里计算单次加权平均。

:download:`下载 gridding.py </examples/api/gridding.py>`

.. literalinclude:: /examples/api/gridding.py
   :language: python
