SC 体积扫描
===============

``pycwr.io.read_SC`` 读取带 1,024 字节文件头、每条径向 4,000 字节的 SC/CD 体积扫描。头中 ``stype`` 为 101–130，减去 100 即扫描层数。按 SC/CD 格式说明第 1.4 节，体积扫描每层至少有 360 条径向，每条径向最多有 998 个距离库。读取器也接受径向数不足 360 的非空层，使用前应检查方位覆盖。

:doc:`Z9240 的实测文件 <../../cases/sc>` 也带有 ``SC`` 字样，但使用 3,132 字节的 :doc:`SAB 记录 <sab>`。遇到来源不明的资料，先用 :doc:`read_auto <../io>` 判断记录结构。

.. py:currentmodule:: pycwr.io.SCFile

**检查逐层库距**

下载并解压 :download:`格式测试记录 </examples/protocol-fixtures.zip>`，在 ``sc_cd.bin`` 所在目录运行下例。压缩包里的文件均为人工构造的二进制记录，站址、时刻和数值只用于核对格式。

.. code-block:: python

   from pycwr.io import read_SC

   volume = read_SC("sc_cd.bin")
   for i, sweep in enumerate(volume.fields):
       print(i, sweep.dBZ.shape, sweep.range.values[[0, -1]])

每行给出层号、雷达反射率因子的数组形状（径向数、距离库数）以及首末库中心的斜距（m）。各层库距可以不同。即使两个数组形状一致，也应按斜距核对同一位置。

下载 :download:`readers_sc_cd.py </examples/api/readers_sc_cd.py>`，在资料目录运行 ``python readers_sc_cd.py sc_cd.bin``。脚本还会逐层核对四个观测字段的数值和缺测位置。加上 ``--pyart`` 可检查反射率因子在内置 Radar 对象公共距离轴上的位置。

**验证范围**　脚本已在按规范构造的两层记录上运行。第一层为 360 × 998，库距 250 m。第二层为 361 × 460，库距 500 m。第二层的首末库中心分别位于 500 m 和 230,000 m。尚缺符合该记录结构的实测体扫。

**物理量与编码**

下表中 ``c`` 为原始无符号字节，``vmax`` 为该层 ``MaxV`` 除以 100 后的最大可测速度（m/s）。解码结果为 ``float32``。

.. list-table::
   :header-rows: 1
   :widths: 18 39 43

   * - 字段
     - 物理量
     - 有效码换算
   * - ``dBZ``
     - 雷达反射率因子（dBZ）
     - ``(c - 64) / 2``
   * - ``dBT``
     - 未订正雷达反射率因子（dBZ）
     - ``(c - 64) / 2``
   * - ``V``
     - 径向速度（m/s）
     - ``vmax * (c - 128) / 127.5``
   * - ``W``
     - 速度谱宽（m/s）
     - ``vmax * c / 256``

读取器将四个字段的码 0 转为 NaN。速度码 128 表示有回波但无速度，也转为 NaN。正速度表示远离雷达，负速度表示朝向雷达。若某层 ``MaxV`` 为 0，无法换算该层速度和谱宽，程序发出警告，将该层 ``V``、``W`` 置为 NaN。

站址、仪器及观测参数参见成都锦江电子集团《新一代天气雷达（CINRAD）数据格式（SC、CD）》（2018 年 3 月 13 日）第 1.3.1–1.3.3 节，角度和距离库编码见第 1.4 节。

原始记录与转换
---------------

.. py:class:: SCBaseData(filename, station_lon=None, station_lat=None, station_alt=None)

   ``filename`` 为路径或可定位的二进制流。默认使用文件头中的站址。可用浮点数分别指定经度 ``station_lon``、纬度 ``station_lat`` 和天线海拔 ``station_alt``。经纬度以度为单位，东经、北纬为正。海拔以米为单位。

.. py:class:: SC2NRadar(SC)

   ``SC`` 为上面的 ``SCBaseData`` 实例。将解码后的观测组织为扫描层，供转换为 PRD 或 Radar。

.. py:method:: SC2NRadar.to_prd(effective_earth_radius=None)
               SC2NRadar.ToPRD(effective_earth_radius=None)

   返回 :doc:`PRD <../prd>`。``effective_earth_radius`` 为等效地球半径（m），默认取地球半径的 4/3。

.. py:method:: SC2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               SC2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)

   返回 Radar 对象。等效地球半径同上，``**kwargs`` 传给 ``PRD.to_pyart_radar``，参见 :doc:`../exchange`。大写入口保留供旧脚本调用。

站址与扫描参数
---------------

.. py:method:: SCBaseData.get_latitude_longitude_altitude_frequency()

   依次返回纬度（°）、经度（°）、天线海拔（m）和频率（GHz）组成的四元组。经纬度由毫角秒除以 3,600,000，海拔由毫米换算为米。频率由波长（μm）换算。波长非正时沿用 2.765 GHz 的旧估值并告警。

   若原始经纬度均非零，且经度绝对值不超过 18,000、纬度绝对值不超过 9,000，程序按旧式百分之一度解释并告警。靠近赤道和本初子午线交点时，该判据有歧义。缺失或越界的坐标会触发警告，未确定的值为 NaN。地理定位前应核对站址。

.. py:method:: SCBaseData.get_scan_type()
               SCBaseData.get_sitename()

   前者返回 ``"ppi"``，对应体扫中的方位扫描。后者从文件名提取站号并查站表，查不到时返回 ``"Unknown"``。站名查询与文件头中的经纬度解码相互独立。

.. py:method:: SCBaseData.get_sweep_start_ray_index()
               SCBaseData.get_sweep_end_ray_index()
               SC2NRadar.get_sweep_start_ray_index()
               SC2NRadar.get_sweep_end_ray_index()

   分别返回逐层首、末径向索引的一维整数数组。索引从 0 开始，末项包含在层内。

.. py:method:: SCBaseData.get_rays_per_sweep()
               SC2NRadar.get_rays_per_sweep()

   返回各扫描层的径向数（一维整数数组）。

.. py:method:: SCBaseData.get_scan_time()
               SC2NRadar.get_scan_time()

   返回一维 ``datetime`` 对象数组。用体扫起止时刻等间隔估算逐径向时间，起始时刻计入微秒，结束时刻计入百分之一秒。程序沿用减 8 小时的约定。原格式未注明时区，应向资料提供方核实。两位数年份按原值保留并告警，程序不补世纪。

.. py:method:: SCBaseData.get_azimuth()
               SCBaseData.get_elevation()
               SC2NRadar.get_azimuth()
               SC2NRadar.get_elevation()

   分别返回逐径向方位角和仰角的一维数组（°）。方位角取起止角沿最短圆弧的中点，分度为 360°/65,536。仰角取起止角算术平均，分度为 120°/65,536。仅在整层的起止方位都为零时，程序告警并从正北起均分 360° 估计方位角。

.. py:method:: SCBaseData.get_nyquist_velocity()
               SCBaseData.get_unambiguous_range()
               SC2NRadar.get_nyquist_velocity()
               SC2NRadar.get_unambiguous_range()

   分别返回逐径向的奈奎斯特速度（m/s）和最大可测距离（m）一维数组。程序对每条径向重复该层的 ``MaxV / 100`` 和 ``MaxL * 10``。最大可测距离与末库中心斜距含义不同。

.. py:method:: SC2NRadar.get_fixed_angle()

   返回各层标称仰角的一维数组（°），取自 ``Swangles / 100``。逐径向仰角由径向记录另行解码。

.. py:method:: SC2NRadar.get_nradar_nyquist_speed()
               SC2NRadar.get_NRadar_nyquist_speed()

   返回逐层奈奎斯特速度数组（m/s）。

.. py:method:: SC2NRadar.get_nradar_unambiguous_range()
               SC2NRadar.get_NRadar_unambiguous_range()

   返回逐层最大可测距离数组（m），取自 ``MaxL``。

距离轴
---------------

.. py:method:: SC2NRadar.get_nbins_per_sweep()

   返回各层距离库数的一维整数数组，取自 ``binnumber``。若层头库数或库距为零，读取器会告警，分别按 500 库或 500 m 处理。旧资料若填写了错误的非零库距，仍需查阅扫描配置。

.. py:method:: SC2NRadar.get_range_per_radial(length)

   传入正整数 ``length``，按第一层的库距返回等长的库中心斜距数组（m）。首库中心距雷达一个库距。第 ``i`` 层的库距（m）为 ``header["binWidth"][i] / 10``，该层的距离轴见 ``volume.fields[i].range``。

公开属性
---------------

.. py:attribute:: SCBaseData.filename
                  SCBaseData.fid

   原始文件路径或输入对象，以及读取所用二进制流。由读取器打开的文件在解析结束后已关闭。

.. py:attribute:: SCBaseData.station_lon
                  SCBaseData.station_lat
                  SCBaseData.station_alt

   用户传入的经度、纬度和海拔覆盖值，未传入时为 ``None``。解析后的站址应读取转换对象属性。

.. py:attribute:: SC2NRadar.SC

   构造时传入的原始读取对象。

.. py:attribute:: SCBaseData.header

   文件头字典。``LayerParam`` 为原始逐层参数表，``binWidth`` 为实际采用的逐层库距（分米），含缺失时的回退值。

.. py:attribute:: SCBaseData.radial
                  SC2NRadar.radial

   逐径向字典列表。每条径向的 ``fields`` 字典按物理量存储一维数组，长度为该层的距离库数。

.. py:attribute:: SCBaseData.nsweeps
                  SCBaseData.nrays
                  SC2NRadar.nsweeps
                  SC2NRadar.nrays

   整数，分别为当前对象的扫描层数和径向数。

.. py:attribute:: SCBaseData.sweep_start_ray_index
                  SC2NRadar.sweep_start_ray_index

   逐层首条径向索引的整数数组。

.. py:attribute:: SCBaseData.sweep_end_ray_index_add1

   逐层末径向索引加一，适合作为切片右端点。

.. py:attribute:: SC2NRadar.sweep_end_ray_index

   逐层末条径向索引的整数数组，包含末项。

.. py:attribute:: SC2NRadar.azimuth
                  SC2NRadar.elevation

   逐径向方位角、仰角数组（°）。

.. py:attribute:: SC2NRadar.latitude
                  SC2NRadar.longitude
                  SC2NRadar.altitude
                  SC2NRadar.frequency

   解析后的纬度（°）、经度（°）、海拔（m）和频率（GHz），均为数值标量。

.. py:attribute:: SC2NRadar.scan_type
                  SC2NRadar.sitename

   扫描方式和站名字符串。

.. py:attribute:: SC2NRadar.fields

   字段名到二维 ``float32`` 数组的字典，形状为 ``(nrays, max_bins)``。短径向的尾部补 NaN。

.. py:attribute:: SC2NRadar.range
                  SC2NRadar.bins_per_sweep

   前者按第一层库距生成 ``max_bins`` 项斜距（m），后者记录各层实际采用的库数。逐层取值应使用 ``volume.fields[i].range``。

.. py:attribute:: SC2NRadar.max_bins

   各层对齐距离库数的最大值（整数）。

.. py:attribute:: SCBaseData.MaxV

   首层速度上限（m/s）。各层实际值由逐层配置决定。

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
