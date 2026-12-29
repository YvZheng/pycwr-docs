SAB 定长基数据
==================

SA/SB 和 CB 的定长记录分别为 2,432 和 4,132 字节。部分 SC 资料采用 3,132 字节的 SAB 布局，另一些采用带独立文件头的 :doc:`SC/CD 布局 <sc>`。先用 :doc:`radar_format <../io>` 检查记录。SAB 读取器和转换对象的最大不模糊距离以 km 表示，转为 PRD 时换算为 m。

核对 SC 型定长记录的距离
----------------------------

在 :doc:`Z9240 实例 <../../cases/sc>` 中，每条径向占 3132 字节。以下示例使用同一份用户提供的基数据，原始文件未随文档分发。

:download:`下载 readers_sc.py </examples/api/readers_sc.py>`

.. literalinclude:: /examples/api/readers_sc.py
   :language: python

首条径向的 ``URange`` 为 250。SAB 解码器将其除以 10，得到最大不模糊距离 25 km，在 ``PRD.scan_info`` 中记为 25,000 m。每条径向含 1,000 个距离库，首库中心斜距与库距均为 250 m，末库中心斜距为 250 km。仅凭末库位置不能判定最大不模糊距离，使用前应核对仪器记录及该型号的编码约定。

.. py:currentmodule:: pycwr.io.SABFile

使用 :doc:`逐径向检查脚本 <../readers>` 核对两组对象的时间、径向数、距离轴与配对结果。

:download:`下载 readers.py </examples/api/readers.py>`

原始记录与转换
---------------

.. py:class:: SABBaseData(filename, station_lon=None, station_lat=None, station_alt=None)

   ``filename`` 为文件路径或可定位的二进制流。SAB 记录没有站址坐标。读取器根据文件名中的站号查询站表。可分别用浮点数 ``station_lon`` （东经，°）、``station_lat`` （北纬，°）和 ``station_alt`` （海拔，m）覆盖查询结果。

.. py:class:: SAB2NRadar(SAB)

   ``SAB`` 为 ``SABBaseData`` 实例。若仅含反射率的扫描层之后紧接仅含多普勒参量的扫描层，且两层首条径向的仰角差小于 0.5°，转换时按方位角就近配对，保留多普勒层的径向与时刻。详见 :doc:`南京站实例 <../../cases/volume>`。

.. py:method:: SAB2NRadar.to_prd(effective_earth_radius=None)
               SAB2NRadar.ToPRD(effective_earth_radius=None)

   返回 :doc:`PRD <../prd>`。``effective_earth_radius`` 为等效地球半径（m），默认取地球半径的 4/3。

.. py:method:: SAB2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               SAB2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)

   返回 Radar 对象。等效地球半径同上，``**kwargs`` 传给 ``PRD.to_pyart_radar``，参见 :doc:`../exchange`。大写入口保留供旧脚本调用。 用 :download:`readers_legacy.py </examples/api/readers_legacy.py>` 在南京和 ZG170 的资料上核对新旧方法返回的径向数、奈奎斯特速度与不模糊距离。

站址与扫描参数
---------------

.. py:method:: SABBaseData.get_latitude_longitude_altitude_frequency()

   返回四元组（纬度 °，经度 °，海拔 m，频率 GHz）。若站表未命中，频率和未指定的站址分量为 NaN。此时若经度、纬度、海拔中有任一项未提供，调用本方法或构造转换对象时会发出 ``UserWarning``。

.. py:method:: SABBaseData.get_scan_type()
               SABBaseData.get_sitename()

   ``get_scan_type()`` 固定返回 ``"ppi"``。``get_sitename()`` 按文件名中的站号查站表，未命中时返回 ``"Unknown"``。手动指定坐标不会改变站名。

.. py:method:: SABBaseData.get_sweep_start_ray_index()
               SABBaseData.get_sweep_end_ray_index()
               SAB2NRadar.get_sweep_start_ray_index()
               SAB2NRadar.get_sweep_end_ray_index()

   分别返回逐层首、末径向索引的一维整数数组。索引从 0 开始，末项包含在层内。

.. py:method:: SABBaseData.get_rays_per_sweep()
               SAB2NRadar.get_rays_per_sweep()

   返回各扫描层的径向数（一维整数数组）。

.. py:method:: SABBaseData.get_scan_time()
               SAB2NRadar.get_scan_time()

   返回逐径向的 ``datetime.datetime`` 一维数组，不带时区。``JulianDate`` 从 1970 年 1 月 1 日记为第 1 天，``mSends`` 为当日零时起的毫秒数。配对后返回保留径向的时刻。

.. py:method:: SABBaseData.get_azimuth()
               SABBaseData.get_elevation()
               SAB2NRadar.get_azimuth()
               SAB2NRadar.get_elevation()

   分别返回逐径向方位角和仰角的一维数组（°）。原始读取器按角度编码直接换算。转换对象把超过 180° 的仰角减去 360°，还原负仰角。

.. py:method:: SABBaseData.get_nyquist_velocity()
               SABBaseData.get_unambiguous_range()
               SAB2NRadar.get_nyquist_velocity()
               SAB2NRadar.get_unambiguous_range()

   分别返回逐径向奈奎斯特速度（m/s）和最大不模糊距离（km）的一维数组。

.. py:method:: SAB2NRadar.get_fixed_angle()

   返回转换后逐层固定仰角的一维数组（°）。4、6、9 或 14 层体扫采用标称仰角表。9 层 VCP21 的第 7 层为 9.9°。其他层数采用各层首条径向的仰角。若某层首条径向仰角为负，该层始终使用这一实测值。

   Z9240 第 2 层标称仰角为 1.45°，各径向仰角的平均值约为 1.50°。逐库定位应使用 ``get_elevation()``。

.. py:method:: SAB2NRadar.get_nradar_nyquist_speed()
               SAB2NRadar.get_NRadar_nyquist_speed()

   返回各保留层首条径向的奈奎斯特速度数组（m/s），取 ``Nyquist`` 除以 100。

.. py:method:: SAB2NRadar.get_nradar_unambiguous_range()
               SAB2NRadar.get_NRadar_unambiguous_range()

   返回各保留层首条径向的最大不模糊距离数组（km），取 ``URange`` 除以 10。

距离轴
---------------

.. py:method:: SAB2NRadar.get_nbins_per_sweep()

   返回逐层对齐距离库数的一维整数数组。独立反射率层取该层各径向 ``dBZ`` 库数的最大值，其他层取 ``V`` 库数的最大值。

.. py:method:: SAB2NRadar.get_range_per_radial(length, sweep=0)

   给定距离库数 ``length`` （正整数），返回对齐网格上一维库中心斜距数组（m）。``sweep`` 为转换后的层号，从零开始。

.. py:method:: SAB2NRadar.get_dbz_range_per_radial(length, sweep=0)

   ``length`` 为正整数库数，``sweep`` 为转换后从零开始的层号。返回用于对齐反射率因子的一维库中心斜距数组（m）。首库距离缺失或按有符号数解释为非正时，对齐起点与原生起点可能不同。南京站首层对齐时从 250 m 起算，``PRD.get_native_sweep_field`` 返回的首库中心为 1,000 m。

分离扫描配对
^^^^^^^^^^^^^^^

.. py:method:: SAB2NRadar.get_dbz_idx()
               SAB2NRadar.get_v_idx()

   分别返回有 ``dBZ`` 而无 ``V``、有 ``V`` 而无 ``dBZ`` 的原始层号数组。实际配对结果见 ``dBZ_index_alone`` 和 ``v_index_alone``。

.. py:method:: SAB2NRadar.get_remove_radial_indices()
               SAB2NRadar.get_reomve_radial_num()

   返回配对时去除的原始径向索引列表。第二个拼写为兼容名称。

.. py:method:: SAB2NRadar.interp_dBZ(field_with_dBZ_num, field_without_dBZ_num)

   兼容方法，按方位角匹配后将原始反射率层 ``field_with_dBZ_num`` 的数据写入原始目标层 ``field_without_dBZ_num``。两者为整数层号。原位修改径向记录，返回 ``None``。正常构造转换对象时已自动配对，无需重复执行。

SAB 的目标层须紧随源层。需要核对此兼容接口时，单独读入副本，配对后不要把底层记录与先前生成的数组混用。

:download:`下载 readers_pair.py </examples/api/readers_pair.py>`

.. literalinclude:: /examples/api/readers_pair.py
   :language: python

公开属性
---------------

.. py:attribute:: SABBaseData.filename
                  SABBaseData.fid

   原始路径或输入对象，以及解码所用二进制流。读取器自行打开的文件在解析结束后关闭。调用者传入的可定位流保持打开并恢复原位置。

.. py:attribute:: SABBaseData.station_lon
                  SABBaseData.station_lat
                  SABBaseData.station_alt

   用户传入的经度、纬度和海拔覆盖值，未传入时为 ``None``。解析后的站址应读取转换对象属性。

.. py:attribute:: SAB2NRadar.SAB

   构造时传入的原始读取对象。

.. py:attribute:: SABBaseData.radial
                  SAB2NRadar.radial

   逐径向字典序列。``fields`` 中的 ``dBZ`` （dBZ）、``V``、``W`` （m/s）均为一维数组，缺少整项时数组长度为零。原码 0 和 1 均解码为 NaN，分别由 ``below_threshold`` 和 ``range_folded`` 标记。

.. py:attribute:: SABBaseData.nsweeps
                  SABBaseData.nrays
                  SAB2NRadar.nsweeps
                  SAB2NRadar.nrays

   整数，分别为当前对象的扫描层数和径向数。

.. py:attribute:: SABBaseData.sweep_start_ray_index
                  SAB2NRadar.sweep_start_ray_index

   逐层首条径向索引的整数数组。

.. py:attribute:: SABBaseData.sweep_end_ray_index
                  SAB2NRadar.sweep_end_ray_index

   逐层末条径向索引的整数数组，包含末项。

.. py:attribute:: SAB2NRadar.azimuth
                  SAB2NRadar.elevation

   逐径向方位角、仰角数组（°）。

.. py:attribute:: SAB2NRadar.latitude
                  SAB2NRadar.longitude
                  SAB2NRadar.altitude
                  SAB2NRadar.frequency

   解析后的纬度（°）、经度（°）、海拔（m）和频率（GHz），均为数值标量。

.. py:attribute:: SAB2NRadar.scan_type
                  SAB2NRadar.sitename

   扫描方式和站名字符串。

.. py:attribute:: SAB2NRadar.fields

   按物理量组织的二维数组字典，形状为 ``(nrays, max_bins)``。不足 ``max_bins`` 的部分用 NaN 填充。

.. py:attribute:: SAB2NRadar.range
                  SAB2NRadar.bins_per_sweep

   首个保留层的对齐距离轴（m），长度为 ``max_bins``，以及各层的对齐库数。逐层定位时使用 ``get_range_per_radial(length, sweep)`` 或 PRD 中对应层的距离坐标。

.. py:attribute:: SAB2NRadar.max_bins

   各层对齐距离库数的最大值（整数）。

.. py:attribute:: SAB2NRadar.extended_fields

   按字段名与层号索引的原生距离数据字典。

.. py:attribute:: SAB2NRadar.gate_flags

   打包存放的距离库特殊码字典。通过 ``PRD.get_gate_mask`` 读取布尔掩码。

.. py:attribute:: SAB2NRadar.dBZ_index_alone
                  SAB2NRadar.v_index_alone

   实际配对的原始反射率层和多普勒层索引数组，一一对应。

.. py:attribute:: SABBaseData.RadialNum
                  SABBaseData.Type

   单条径向记录字节数（整数）与格式族标识（字符串）。

.. py:attribute:: SAB2NRadar.dBZ_Res

   原始首层的雷达反射率因子库距（m）。

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
