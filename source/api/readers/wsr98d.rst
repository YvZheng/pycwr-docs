天气雷达基数据标准格式（WSR-98D）
================================================

PyCWR 将天气雷达基数据标准格式称为 WSR-98D。文件以 ``RSTM`` 开头，还要查看通用头中的类型代码。1 表示基数据，2 表示产品，16 对应 :doc:`pa`。第一次读这类资料，建议先看 :doc:`../../cases/wsr98d`。

``dBT`` 和 ``dBZ`` 分别表示滤波前、滤波后的雷达反射率因子，均以 dBZ 表示。

.. py:currentmodule:: pycwr.io.WSR98DFile

使用 :doc:`逐径向检查脚本 <../readers>` 核对两组对象的时间、径向数、距离轴与配对结果。

:download:`下载 readers.py </examples/api/readers.py>`

原始记录与转换
---------------

.. py:class:: WSR98DBaseData(filename, station_lon=None, station_lat=None, station_alt=None)

   ``filename`` 为文件路径或可定位的二进制流。站址取自文件头中的 ``SiteConfig``。用浮点数 ``station_lon`` （东经，°）、``station_lat`` （北纬，°）和 ``station_alt`` （天线海拔，m）分别覆盖对应分量。

.. py:class:: WSR98D2NRadar(WSR98D)

   ``WSR98D`` 为上面的 ``WSR98DBaseData`` 实例。将解码后的观测组织为扫描层，供转换为 PRD 或 Radar。

.. py:method:: WSR98D2NRadar.to_prd(effective_earth_radius=None)
               WSR98D2NRadar.ToPRD(effective_earth_radius=None)

   返回 :doc:`PRD <../prd>`。``effective_earth_radius`` 为等效地球半径（m），默认取地球半径的 4/3。

.. py:method:: WSR98D2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               WSR98D2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)

   返回 Radar 对象。等效地球半径同上，``**kwargs`` 传给 ``PRD.to_pyart_radar``，参见 :doc:`../exchange`。大写入口保留供旧脚本调用。 用 :download:`readers_legacy.py </examples/api/readers_legacy.py>` 在南京和 ZG170 的资料上核对新旧方法返回的径向数、奈奎斯特速度与不模糊距离。

站址与扫描参数
---------------

.. py:method:: WSR98DBaseData.get_latitude_longitude_altitude_frequency()

   返回四元组（纬度 °，经度 °，天线海拔 m，频率 GHz）。海拔默认取 ``Height``，频率为 ``Frequency`` （MHz）除以 1,000。

.. py:method:: WSR98DBaseData.get_scan_type()
               WSR98DBaseData.get_sitename()

   ``get_scan_type()`` 根据任务配置中的 ``ScanType`` 返回字符串。0、1 对应 ``"ppi"``，2、5 对应 ``"rhi"``，3、4 对应 ``"sector"``，其余为 ``"other"``。``get_sitename()`` 将文件头的 ``SiteName`` 按 UTF-8 解码，忽略无法解码的字节。

.. py:method:: WSR98DBaseData.get_sweep_start_ray_index()
               WSR98DBaseData.get_sweep_end_ray_index()
               WSR98D2NRadar.get_sweep_start_ray_index()
               WSR98D2NRadar.get_sweep_end_ray_index()

   分别返回逐层首、末径向索引的一维整数数组。索引从 0 开始，末项包含在层内。

.. py:method:: WSR98DBaseData.get_rays_per_sweep()
               WSR98D2NRadar.get_rays_per_sweep()

   返回各扫描层的径向数（一维整数数组）。

.. py:method:: WSR98DBaseData.get_scan_time()
               WSR98D2NRadar.get_scan_time()

   返回逐径向的 ``datetime.datetime`` 一维数组，不带时区。以 1970 年 1 月 1 日零时为起点，依次加上径向头中的秒数和微秒数。配对后使用保留径向的时刻。

.. py:method:: WSR98DBaseData.get_azimuth()
               WSR98DBaseData.get_elevation()
               WSR98D2NRadar.get_azimuth()
               WSR98D2NRadar.get_elevation()

   分别返回逐径向方位角和仰角的一维数组（°）。原始读取器保留径向头角度。转换对象将大于 180° 的仰角减去 360°。

.. py:method:: WSR98DBaseData.get_nyquist_velocity()
               WSR98DBaseData.get_unambiguous_range()
               WSR98D2NRadar.get_nyquist_velocity()
               WSR98D2NRadar.get_unambiguous_range()

   返回逐径向奈奎斯特速度（m/s）和距离上限（m）的一维数组。读取器将扫描层配置中的 ``NyquistSpeed`` 和 ``MaximumRange`` 赋给该层各径向。``get_unambiguous_range()`` 取的是脉冲重复频率 1 对应的最大可探测距离，程序未另行计算理论最大不模糊距离。

.. py:method:: WSR98D2NRadar.get_fixed_angle()

   返回扫描层配置中各保留层的固定角（°）。RHI 取 ``Azimuth``，其他扫描取 ``Elevation`` 并还原负仰角。逐径向角度见 ``get_azimuth()`` 和 ``get_elevation()``。

.. py:method:: WSR98D2NRadar.get_nradar_nyquist_speed()
               WSR98D2NRadar.get_NRadar_nyquist_speed()

   返回逐层奈奎斯特速度数组（m/s）。

.. py:method:: WSR98D2NRadar.get_nradar_unambiguous_range()
               WSR98D2NRadar.get_NRadar_unambiguous_range()

   返回逐层 ``MaximumRange`` 数组（m），对应第一个脉冲重复频率。

距离轴
---------------

.. py:method:: WSR98D2NRadar.get_nbins_per_sweep()

   返回逐层对齐距离库数的一维整数数组。按 ``V``、``Vc``、``W``、``Wc``、``dBZ``、``Zc``、``dBT`` 的顺序查找首个有数据的字段，取其层内最大库数。若均不存在，则取其他字段的最大库数。

.. py:method:: WSR98D2NRadar.get_range_per_radial(length, sweep=0)

   给定正整数库数 ``length`` 和转换后从零开始的层号 ``sweep``，返回该层对齐网格的一维库中心斜距数组（m）。有多普勒参量时按 ``DopplerResolution`` 计算库距，否则用 ``LogResolution``。若 ``StartRange`` 非正，首库中心取一个库距。

.. py:method:: WSR98D2NRadar.get_dbz_range_per_radial(length, sweep=0)

   参数与 ``get_range_per_radial`` 相同。返回按 ``LogResolution`` 计算的反射率因子库中心斜距数组（m）。若该层的物理量掩码含多普勒参量，且 ``StartRange`` 等于多普勒库距，首库中心按反射率因子库距计算。

分离扫描配对
^^^^^^^^^^^^^^^

.. py:method:: WSR98D2NRadar.get_dbz_idx()
               WSR98D2NRadar.get_v_idx()

   反射率类字段包括 ``dBZ``、``Zc``、``dBT``，多普勒字段包括 ``V``、``Vc``、``W``、``Wc``。前一方法返回有反射率类字段而无多普勒字段的原始层号数组，后一方法返回情况相反的层号数组。其他字段不参与判断。

   自动配对按原始层序从当前多普勒层向前查找最近的未配对反射率层。要求两层距离轴起点兼容、配置仰角差不超过 0.5°。RHI 跳过配对。实际配对结果见 ``dBZ_index_alone`` 和 ``v_index_alone``。

.. py:method:: WSR98D2NRadar.get_remove_radial_indices()
               WSR98D2NRadar.get_reomve_radial_num()

   返回配对时去除的原始径向索引列表。第二个拼写为兼容名称。

.. py:method:: WSR98D2NRadar.interp_dBZ(field_with_dBZ_num, field_without_dBZ_num)

   兼容方法。两个参数依次为原始反射率层和目标多普勒层的整数层号，从零开始。按方位角就近匹配，将源径向的所有字段及其原码写入目标径向，覆盖同名项。原位修改原始记录并返回 ``None``。正常构造转换对象时已自动配对，无需执行此操作。

.. py:method:: WSR98D2NRadar.interp_VCP26(dBZ_sweep_index, V_sweep_index)

   兼容方法。``dBZ_sweep_index``、``V_sweep_index`` 为两组原始层号序列。按较短序列的长度逐对调用 ``interp_dBZ`` 并返回 ``None``。

下载 `西安站 Z9290 基数据 <https://raw.githubusercontent.com/XiaoYang943/gislogic-map-services/78f7ba76e4fce89454322a54f7768a64815f2b66/isosurface/src/main/resources/data/contour/source/Z_RADR_I_Z9290_20230816035137_O_DOR_CB_CAP_FMT.bin.bz2>`_ 并保留文件名。这份 2023 年 8 月 16 日的文件使用 WSR-98D 格式，扫描模式为 VCP21。这里借用其中的两组分离扫描，分别检查两种兼容方法。该样本不代表 VCP26 的完整扫描策略。

:download:`下载 readers_wsr.py </examples/api/readers_wsr.py>`

.. literalinclude:: /examples/api/readers_wsr.py
   :language: python

原文件共 11 层、3890 条径向，自动配对后为 9 层、3176 条径向。脚本在内存中分别将第 0、2 层的观测配给第 1、3 层。每个目标层有 352 条径向，按方位角最小圆周距离逐条核对 ``dBZ``，含缺测位置。两组配对中，目标径向的采样时刻比对应的源径向晚约 21.0–51.9 s。配对后的雷达反射率因子与径向速度仍有这一时间差。

配对后的首层沿用多普勒层的 ``MaximumRange``，为 200,000 m。原反射率层的 ``MaximumRange`` 为 400,000 m，原生反射率因子末库中心斜距为 399,900 m。按距离截取数据时，应检查所选物理量的距离轴。

公开属性
---------------

.. py:attribute:: WSR98DBaseData.filename
                  WSR98DBaseData.fid

   原始路径或输入对象，以及解码所用二进制流。读取器自行打开的文件在解析结束后关闭。调用者传入的可定位流保持打开并恢复原位置。

.. py:attribute:: WSR98DBaseData.station_lon
                  WSR98DBaseData.station_lat
                  WSR98DBaseData.station_alt

   用户传入的经度、纬度和海拔覆盖值，未传入时为 ``None``。解析后的站址应读取转换对象属性。

.. py:attribute:: WSR98D2NRadar.WSR98D

   构造时传入的原始读取对象。

.. py:attribute:: WSR98DBaseData.header
                  WSR98D2NRadar.header

   按块名组织的文件头字典。原始读取器保留全部 ``CutConfig``。转换对象的 ``CutConfig`` 只含保留层，配对时沿用源反射率层的 ``LogResolution``，并按首库位置调整 ``StartRange``。

.. py:attribute:: WSR98DBaseData.radial
                  WSR98D2NRadar.radial

   逐径向字典序列。``fields`` 中的物理量是一维数组，长度可因径向而异。按 ``(原码 − Offset) / Scale`` 解码，原码 0–4 均置为 NaN。``gate_codes`` 保留原始编码，便于区分缺测原因。

.. py:attribute:: WSR98DBaseData.nsweeps
                  WSR98DBaseData.nrays
                  WSR98D2NRadar.nsweeps
                  WSR98D2NRadar.nrays

   整数，分别为当前对象的扫描层数和径向数。

.. py:attribute:: WSR98DBaseData.sweep_start_ray_index
                  WSR98D2NRadar.sweep_start_ray_index

   逐层首条径向索引的整数数组。

.. py:attribute:: WSR98DBaseData.sweep_end_ray_index
                  WSR98D2NRadar.sweep_end_ray_index

   逐层末条径向索引的整数数组，包含末项。

.. py:attribute:: WSR98D2NRadar.azimuth
                  WSR98D2NRadar.elevation

   逐径向方位角、仰角数组（°）。

.. py:attribute:: WSR98D2NRadar.latitude
                  WSR98D2NRadar.longitude
                  WSR98D2NRadar.altitude
                  WSR98D2NRadar.frequency

   解析后的纬度（°）、经度（°）、海拔（m）和频率（GHz），均为数值标量。

.. py:attribute:: WSR98D2NRadar.scan_type
                  WSR98D2NRadar.sitename

   扫描方式和站名字符串。

.. py:attribute:: WSR98D2NRadar.fields

   按物理量组织的二维数组字典，形状为 ``(nrays, max_bins)``。不足 ``max_bins`` 的部分用 NaN 填充。

.. py:attribute:: WSR98D2NRadar.range
                  WSR98D2NRadar.bins_per_sweep

   首个保留层的对齐距离轴（m），长度为 ``max_bins``，以及各层的对齐库数。逐层定位时使用 ``get_range_per_radial(length, sweep)`` 或 PRD 中对应层的距离坐标。

.. py:attribute:: WSR98D2NRadar.max_bins

   各层对齐距离库数的最大值（整数）。

.. py:attribute:: WSR98D2NRadar.extended_fields

   按字段名与层号索引的原生距离数据字典。

.. py:attribute:: WSR98D2NRadar.gate_flags

   打包存放的距离库特殊码字典。通过 ``PRD.get_gate_mask`` 读取布尔掩码。

.. py:attribute:: WSR98D2NRadar.dBZ_index_alone
                  WSR98D2NRadar.v_index_alone

   实际配对的原始反射率层和多普勒层索引数组，一一对应。

.. py:attribute:: WSR98D2NRadar.flag_match

   布尔值。若所有含多普勒参量的保留层中 ``LogResolution`` 与 ``DopplerResolution`` 均相同，或没有此类层，值为 ``True``。不能据此判断所有物理量的库数相同。

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
