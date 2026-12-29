CC 体积扫描
===============

CC 读取器要求文件头中的 ``ucScanMode`` 大于 100，减去 100 即扫描层数。每条径向分块存储 ``dBZ`` （dBZ）、``V`` 和 ``W`` （m/s）。原码 −32768 译为 NaN，其余值除以 10。

.. py:currentmodule:: pycwr.io.CCFile

阿克苏站实测资料
------------------

下载 `阿克苏站 Z9997 基数据 <https://raw.githubusercontent.com/Mly66/Mly66/ad6bf4d40b3ed1e5840ba41dac253789fa5c778b/2023072515C.06V>`_ 和 :download:`readers_cc.py </examples/api/readers_cc.py>`，在同一目录运行 ``python readers_cc.py``。原文件来自 Mly66/Mly66 仓库，未注明再分发许可，本站仅提供原始链接。

.. literalinclude:: /examples/api/readers_cc.py
   :language: python
   :lines: 1-11

文件头中的型号为 ``CINRAD-CC-D``。``radar_format`` 返回 ``"CC"``，可直接用 ``read_auto`` 读取。文件名没有站号，按文件名查得的站名为 ``"Unknown"``。下表的站号、经纬度和海拔取自文件头。

.. list-table::
   :header-rows: 1

   * - 站号
     - 经度
     - 纬度
     - 海拔
   * - Z9997
     - 80.37556° E
     - 41.13583° N
     - 1,178.317 m

本次体积扫描有 9 层、4,608 条径向。首层仰角 0.5°，共 512 条径向，每条径向 500 个距离库，库距 300 m。首层 ``dBZ`` 有 19,276 个非缺测值，最大值为 51.2 dBZ。完整脚本还逐层核对 ``dBZ``、``V``、``W`` 的观测值与缺测位置。

文件记录的起止时刻为 2023 年 7 月 25 日 15:06:32 至 15:11:50，时区未经确认。程序等间隔推算逐径向时刻，在每层按径向数均分 360° 估算方位角。分析回波移动或匹配其他站点观测前，需核实时间基准和扫描方式。

同一来源的柯坪站 ZY997 文件型号为 ``YLD3-D``。该样本与 CC 记录长度相同，``radar_format`` 对它返回 ``None``。不能仅凭文件大小选择读取器。

原始记录与转换
---------------

.. py:class:: CCBaseData(filename, station_lon=None, station_lat=None, station_alt=None)

   ``filename`` 为文件路径或可定位的二进制流。站址取自文件头的 ``ObsParam1``。浮点数 ``station_lon`` （东经，°）、``station_lat`` （北纬，°）、``station_alt`` （天线海拔，m）可分别覆盖对应分量。

.. py:class:: CC2NRadar(CC)

   ``CC`` 为上面的 ``CCBaseData`` 实例。将解码后的观测组织为扫描层，供转换为 PRD 或 Radar。

.. py:method:: CC2NRadar.to_prd(effective_earth_radius=None)
               CC2NRadar.ToPRD(effective_earth_radius=None)

   返回 :doc:`PRD <../prd>`。``effective_earth_radius`` 为等效地球半径（m），默认取地球半径的 4/3。

.. py:method:: CC2NRadar.to_pyart_radar(effective_earth_radius=None, **kwargs)
               CC2NRadar.ToPyartRadar(effective_earth_radius=None, **kwargs)

   返回 Radar 对象。等效地球半径同上，``**kwargs`` 传给 ``PRD.to_pyart_radar``，参见 :doc:`../exchange`。大写入口保留供旧脚本调用。

站址与扫描参数
---------------

.. py:method:: CCBaseData.get_latitude_longitude_altitude_frequency()

   返回四元组（纬度 °，经度 °，天线海拔 m，频率 GHz）。频率按 ``300000 / lWavelength`` 计算。阿克苏样本约为 5.43 GHz。

.. py:method:: CCBaseData.get_scan_type()
               CCBaseData.get_sitename()

   ``get_scan_type()`` 固定返回 ``"ppi"``。``get_sitename()`` 仅按文件名中的站号查站表。阿克苏文件的 ``ObsParam1`` 含站号 Z9997，但文件名没有站号，因此该方法和 ``PRD.sitename`` 均给出 ``"Unknown"``。站址坐标仍可从文件头取得。

.. py:method:: CCBaseData.get_sweep_start_ray_index()
               CCBaseData.get_sweep_end_ray_index()
               CC2NRadar.get_sweep_start_ray_index()
               CC2NRadar.get_sweep_end_ray_index()

   分别返回逐层首、末径向索引的一维整数数组。索引从 0 开始，末项包含在层内。

.. py:method:: CCBaseData.get_rays_per_sweep()
               CC2NRadar.get_rays_per_sweep()

   返回各扫描层的径向数（一维整数数组）。

.. py:method:: CCBaseData.get_scan_time()
               CC2NRadar.get_scan_time()

   返回逐径向的 ``datetime.datetime`` 一维数组，不带时区。由文件头的体扫起止时刻等间隔推算，包含两个端点。

.. py:method:: CCBaseData.get_azimuth()
               CCBaseData.get_elevation()
               CC2NRadar.get_azimuth()
               CC2NRadar.get_elevation()

   返回逐径向方位角和仰角的一维数组（°）。每层方位角从 0° 起按径向数均分一周，不含 360°。仰角取该层 ``usAngle`` 除以 100。两者均不能用于判断逐径向指向误差。

.. py:method:: CCBaseData.get_nyquist_velocity()
               CCBaseData.get_unambiguous_range()
               CC2NRadar.get_nyquist_velocity()
               CC2NRadar.get_unambiguous_range()

   分别返回逐径向速度上限（m/s）和最大可测距离（m）的一维数组。每层的 ``usMaxV / 100`` 和 ``usMaxL * 10`` 赋给层内每条径向。后者沿用接口名 ``get_unambiguous_range``，读取器未按脉冲重复频率计算理论最大不模糊距离。

.. py:method:: CC2NRadar.get_fixed_angle()

   返回各扫描层的固定仰角数组（°）。CC 读取器仅支持 PPI 体积扫描。

.. py:method:: CC2NRadar.get_nradar_nyquist_speed()
               CC2NRadar.get_NRadar_nyquist_speed()

   返回逐层速度上限数组（m/s），即 ``usMaxV / 100``。

.. py:method:: CC2NRadar.get_nradar_unambiguous_range()
               CC2NRadar.get_NRadar_unambiguous_range()

   返回文件头给出的逐层最大可测距离数组（m），即 ``usMaxL * 10``。

距离轴
---------------

.. py:method:: CC2NRadar.get_nbins_per_sweep()

   返回逐层对齐距离库数的一维整数数组。

.. py:method:: CC2NRadar.get_range_per_radial(length)

   给定正整数库数 ``length``，返回一维库中心斜距数组（m）。各层共用首层库距 ``2 * usBindWidth``，首库中心位于一个库距处。

公开属性
---------------

.. py:attribute:: CCBaseData.filename
                  CCBaseData.fid

   原始路径或输入对象，以及解码所用二进制流。读取器自行打开的文件在解析结束后关闭。调用者传入的可定位流保持打开并恢复原位置。

.. py:attribute:: CCBaseData.station_lon
                  CCBaseData.station_lat
                  CCBaseData.station_alt

   用户传入的经度、纬度和海拔覆盖值，未传入时为 ``None``。解析后的站址应读取转换对象属性。

.. py:attribute:: CC2NRadar.CC

   构造时传入的原始读取对象。

.. py:attribute:: CCBaseData.header

   文件头字典。``ObsParam1`` 含站址和体扫起止时刻，``CutConfig`` 为逐层扫描参数，``ObsParam2`` 含计算频率所用的 ``lWavelength``。

.. py:attribute:: CCBaseData.radial
                  CC2NRadar.radial

   逐径向字典序列。每条径向的 ``fields`` 中，各物理量为形状 ``(1, n)`` 的 ``float32`` 数组，``n`` 为该层的距离库数。

.. py:attribute:: CCBaseData.nsweeps
                  CCBaseData.nrays
                  CC2NRadar.nsweeps
                  CC2NRadar.nrays

   整数，分别为当前对象的扫描层数和径向数。

.. py:attribute:: CCBaseData.sweep_start_ray_index
                  CC2NRadar.sweep_start_ray_index

   逐层首条径向索引的整数数组。

.. py:attribute:: CCBaseData.sweep_end_ray_index_add1

   逐层末径向索引加一，适合作为切片右端点。

.. py:attribute:: CC2NRadar.sweep_end_ray_index

   逐层末条径向索引的整数数组，包含末项。

.. py:attribute:: CC2NRadar.azimuth
                  CC2NRadar.elevation

   逐径向方位角、仰角数组（°）。

.. py:attribute:: CC2NRadar.latitude
                  CC2NRadar.longitude
                  CC2NRadar.altitude
                  CC2NRadar.frequency

   解析后的纬度（°）、经度（°）、海拔（m）和频率（GHz），均为数值标量。

.. py:attribute:: CC2NRadar.scan_type
                  CC2NRadar.sitename

   扫描方式和站名字符串。

.. py:attribute:: CC2NRadar.fields

   按物理量组织的二维数组字典，形状为 ``(nrays, max_bins)``。不足 ``max_bins`` 的部分用 NaN 填充。

.. py:attribute:: CC2NRadar.range
                  CC2NRadar.bins_per_sweep

   公共距离向量（m）和逐层距离库数数组。距离轴按首层库距计算。若各层库距不同，请先核对文件头中逐层的距离库配置。

.. py:attribute:: CC2NRadar.max_bins

   各层对齐距离库数的最大值（整数）。

:doc:`../readers` · :doc:`../io` · :doc:`layouts`
