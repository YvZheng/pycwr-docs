相控阵基数据
===============

``pycwr.io.read_PA`` 读取通用头标识为 ``RSTM``、类型为 16 的二进制基数据。波束配置块位于扫描层配置块之前，径向头长 128 字节，每个矩数据头长 32 字节。

:doc:`FSM00 的 ETW 文件 <../../cases/etw>` 为 NetCDF4，:doc:`ZSE01 的 XAD 文件 <../../cases/xad>` 为 ``RSTM`` 类型 1。两者均不适用本读取器。文件名或站码不足以判定天线体制。

.. py:currentmodule:: pycwr.io.PAFile

**检查原生距离轴**

解压 :download:`格式测试记录 </examples/protocol-fixtures.zip>`，在 ``pa.bin`` 所在目录运行下例。压缩包内均为人工构造的记录。这个样本的两种库距不同，读取时会出现距离轴对齐警告。

.. code-block:: python

   from pycwr.io import read_PA

   volume = read_PA("pa.bin")
   for i, sweep in enumerate(volume.fields):
       print(i, sweep.range.values[:2])
       if "dBZ" in sweep:
           z = volume.get_sweep_field(i, "dBZ", range_mode="native")
           print(z.shape, z.range.values[:2])

同一仰角上，强度和多普勒参量的库距可以不同。程序对含有 ``V``、``Vc``、``W``、``Wc`` 或 ``VELSZ`` 的扫描层采用多普勒库距，其他层采用强度库距。两套网格步长不同时，程序告警，对齐后的强度字段只保留库中心斜距完全重合的值，其他位置填 NaN。使用 ``range_mode="native"`` 可取回完整的原生距离库。

下载 :download:`readers_pa.py </examples/api/readers_pa.py>`，在资料目录运行 ``python readers_pa.py pa.bin``。脚本核对扫描顺序、时间、距离轴和反射率因子。加上 ``--pyart`` 可检查内置 Radar 对象的公共距离轴。不满足公共网格条件时请逐层检查原生距离坐标。

**验证范围**　脚本已在按试用规范构造的记录上运行。一组记录的首库中心为 500 m，多普勒和强度库距分别为 75.25 m 和 150.5 m。对齐后的第二个库中心为 575.25 m，原生 ``dBZ`` 的第二个库中心为 650.5 m。另一组记录的两个仰角交错存储，按层排列后，体扫时间序列不再单调。尚缺类型 16 的实测体扫。

用 ``python readers_pa.py pa_interleaved.bin`` 检查交错采集。两层的首库中心分别在 500 m 和 250 m，无法对齐到同一个原生距离网格。此例保留各层坐标，不加 ``--pyart``。强行合并会触发 ``ValueError``。

**矩数据与缺测**

每库占 1 或 2 字节，按无符号整数读取。码值不小于 5 时，按 ``(码值 - Offset) / Scale`` 换算为 ``float32``。码 0–4 依次表示信号低于门限、距离折叠、未扫描、未知和保留，均译为 NaN。PA 读取器尚未在 ``PRD.gate_flags`` 中保留这五类标志，不能从缺测值判断折叠位置。若任一径向的消隐标志非零，各层均提供逐径向坐标 ``spot_blank``。

类型 19、21、26 和 27 分别对应时序相位 ``POTS``、时序相位变化 ``COP``、SZ 编码恢复速度 ``VELSZ`` 和退极化率 ``DR``。这四个字段的单位属性为 ``unknown``，分析前应向资料提供方核实。保留编号 23 无确定的物理含义。

依据中国气象局气象探测中心《相控阵天气雷达基数据标准格式（试用）》（2020 年 10 月），文件与站点配置见表 2-1 至表 2-3，扫描、波束与矩类型见表 2-4 至表 2-8，径向次序和编码见第 3.1 节及表 3-1 至表 3-3。

原始记录与转换
---------------

.. py:class:: PABaseData(filename, station_lon=None, station_lat=None, station_alt=None)

   ``filename`` 为路径或可定位的二进制流。可用浮点数分别指定经度 ``station_lon``、纬度 ``station_lat`` 和天线海拔 ``station_alt``。经纬度以度为单位，东经、北纬为正。海拔以米为单位。

   程序检查文件标识、类型、扫描层数及径向序号。正的 ``LengthOfData`` 必须等于各矩头及数据的总字节数。已声明的正 ``CutIndex`` 与径向层号不一致、同一径向重复记录同一物理量，均会触发 ``ValueError``。

.. py:class:: PA2NRadar(pa_reader)

   ``pa_reader`` 为上面的 ``PABaseData`` 实例。将解码后的观测组织为扫描层，供转换为 PRD 或 Radar。

.. py:method:: PA2NRadar.ToPRD(effective_earth_radius=None)

   返回 :doc:`PRD <../prd>`。``effective_earth_radius`` 为等效地球半径（m），默认取地球半径的 4/3。该类的转换方法名为 ``ToPRD``，区分大小写。

.. py:method:: PA2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               PA2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)

   返回 Radar 对象。等效地球半径同上，``**kwargs`` 传给 ``PRD.to_pyart_radar``，参见 :doc:`../exchange`。大写入口保留供旧脚本调用。

站址与扫描参数
---------------

.. py:method:: PABaseData.get_latitude_longitude_altitude_frequency()

   依次返回纬度（°）、经度（°）、天线海拔（m）和频率（GHz）的四元组。显式站址参数优先。文件头的纬度超出 ±90°、经度超出 ±180° 或海拔超出 0–9,000 m 时，未覆盖的无效值转为 NaN 并告警。应核实站址后再定位。频率由 MHz 换算，非正值转为 NaN。

.. py:method:: PABaseData.get_scan_type()
               PABaseData.get_sitename()

   前者返回扫描方式字符串。``ScanType`` 为 0 或 1 时返回 ``"ppi"``，2 或 5 时为 ``"rhi"``，3 或 4 时为 ``"sector"``，其他值为 ``"other"``。后者返回文件头中的站名字符串。

.. py:method:: PABaseData.get_sweep_start_ray_index()
               PABaseData.get_sweep_end_ray_index()

   分别返回逐层首、末径向索引的一维整数数组。索引从 0 开始，末项包含在层内。

.. py:method:: PABaseData.get_rays_per_sweep()
               PA2NRadar.get_rays_per_sweep()

   返回各扫描层的径向数（一维整数数组）。

.. py:method:: PABaseData.get_scan_time()
               PA2NRadar.get_scan_time()

   返回一维 ``datetime`` 对象数组。各径向时刻由自 1970 年 1 月 1 日 00:00 UTC 起的秒数加微秒数得到，返回值无时区标记。

   ``RayOrder=0`` 时，同一时刻的多个接收仰角可交错存储。层号齐全时，程序按层分组，保留层内采集顺序。体扫按层排列后，若逐径向时刻出现回退，``volume.metadata["ray_times_increase"]`` 为字符串 ``"false"``，起止时刻取所有径向的最早和最晚时刻。

.. py:method:: PABaseData.get_azimuth()
               PABaseData.get_elevation()
               PA2NRadar.get_azimuth()
               PA2NRadar.get_elevation()

   分别返回逐径向方位角和仰角的一维数组（°）。``PABaseData`` 保留文件仰角，``PA2NRadar`` 对大于 180° 的仰角减去 360°。

.. py:method:: PABaseData.get_nyquist_velocity()
               PABaseData.get_unambiguous_range()
               PA2NRadar.get_nyquist_velocity()
               PA2NRadar.get_unambiguous_range()

   分别返回逐径向奈奎斯特速度（m/s）和最大可探测距离（m）的一维数组。距离取自该层第一脉冲重复频率对应的 ``MaximumRange``。

.. py:method:: PA2NRadar.get_fixed_angle()

   返回逐层固定角的一维数组（°）。``"rhi"`` 取方位角，其他扫描方式取仰角。

.. py:method:: PA2NRadar.get_NRadar_nyquist_speed()

   返回逐层奈奎斯特速度数组（m/s）。

.. py:method:: PA2NRadar.get_NRadar_unambiguous_range()

   返回逐层最大可探测距离数组（m），取自 ``MaximumRange``。

距离轴
---------------

.. py:method:: PA2NRadar.get_nbins_per_sweep()

   返回一维整数数组，取各层对齐网格上最长径向的距离库数。各层单独使用 ``DopplerResolution`` 或 ``LogResolution`` 的米制浮点库距。若所需库距为 0，程序告警并按 30 m 处理。负值或非有限值触发 ``ValueError``。

.. py:method:: PA2NRadar.get_range_per_radial(length)

   传入正整数 ``length``，按第一层对齐网格返回等长的库中心斜距数组（m）。头中的 ``StartRange`` 为正时用作首库中心斜距，否则从一个库距起算。这是 PyCWR 的起距约定。

.. py:method:: PA2NRadar.get_dbz_range_per_radial(length)

   传入正整数 ``length``，按第一层的强度库距和上述起距约定，返回一维库中心斜距数组（m）。其他层请查相应原生字段的 ``range`` 坐标。

公开属性
---------------

.. py:attribute:: PABaseData.filename
                  PABaseData.fid

   原始文件路径或输入对象，以及读取所用二进制流。由读取器打开的文件在解析结束后已关闭。

.. py:attribute:: PABaseData.station_lon
                  PABaseData.station_lat
                  PABaseData.station_alt

   用户传入的经度、纬度和海拔覆盖值，未传入时为 ``None``。解析后的站址应读取转换对象属性。

.. py:attribute:: PA2NRadar.pa_reader

   构造时传入的原始读取对象。

.. py:attribute:: PABaseData.header
                  PA2NRadar.header

   按块名组织的文件头字典。``SiteConfig`` 中的 ``AntennaType``、``TRNumber`` 分别为天线类型和收发单元数。旧键 ``BeamWidthHori``、``BeamWidthVert`` 取首个发射波束的水平和垂直宽度（°），缺失为 NaN。逐层接收波束宽度见 ``CutConfig`` 的 ``RxBeamWidthH``、``RxBeamWidthV``。角分辨率另见 ``AngleResolution``。

.. py:attribute:: PABaseData.radial
                  PA2NRadar.radial

   按扫描层排列的径向字典列表。``fields`` 保存各矩的原生一维数组，距离库数可随物理量和径向变化。原始记录序号见 ``SequenceNumber``。

.. py:attribute:: PABaseData.nsweeps
                  PABaseData.nrays
                  PA2NRadar.nsweeps
                  PA2NRadar.nrays

   整数，分别为当前对象的扫描层数和径向数。

.. py:attribute:: PABaseData.sweep_start_ray_index
                  PA2NRadar.sweep_start_ray_index

   逐层首条径向索引的整数数组。

.. py:attribute:: PABaseData.sweep_end_ray_index
                  PA2NRadar.sweep_end_ray_index

   逐层末条径向索引的整数数组，包含末项。

.. py:attribute:: PA2NRadar.azimuth
                  PA2NRadar.elevation

   逐径向方位角、仰角数组（°）。

.. py:attribute:: PA2NRadar.latitude
                  PA2NRadar.longitude
                  PA2NRadar.altitude
                  PA2NRadar.frequency

   解析后的纬度（°）、经度（°）、海拔（m）和频率（GHz），均为数值标量。

.. py:attribute:: PA2NRadar.scan_type
                  PA2NRadar.sitename

   扫描方式和站名字符串。

.. py:attribute:: PA2NRadar.fields

   字段名到二维 ``float32`` 数组的字典，维度为径向、距离库。各层按本层距离轴对齐，短行末端补 NaN。

.. py:attribute:: PA2NRadar.range
                  PA2NRadar.bins_per_sweep

   前者按第一层对齐库距生成与全体扫最大库数等长的斜距数组（m），后者给出每层的对齐库数。第 ``i`` 层的实际对齐坐标见 ``volume.fields[i].range``。

.. py:attribute:: PA2NRadar.extended_fields

   以字段名和层号为键的字典。仅保存与对齐网格不同的原生数据及其坐标，统一访问入口为 ``volume.get_sweep_field(i, name, range_mode="native")``。

.. py:attribute:: PABaseData.LengthOfData
                  PABaseData.MomentNum

   最后一条输入径向声明的数据块长度（字节）和矩个数，均为整数。分层重排后，这条记录可能不是 ``radial[-1]``。

.. py:attribute:: PA2NRadar.rays_per_sweep

   每层径向数的一维整数数组。

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
