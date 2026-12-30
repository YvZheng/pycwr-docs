选取字段与距离库
================

本例用 :doc:`第一张 PPI <quickstart>` 中的 ZG170 基数据，选取最低仰角、距雷达 40 km 以内的反射率因子。这里的 ``range`` 指沿波束的斜距，单位为 m，因此筛选时要把 40 km 换成 40,000 m。

提取首层 40 km 以内的回波
--------------------------------

.. raw:: html

   <span id="id3"></span><span id="scan-info"></span>

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   sweep = radar.fields[0]
   dbz = radar.get_sweep_field(0, "dBZ", range_mode="aligned")
   near = dbz.sel(range=slice(0, 40_000))
   print(near.shape, near.range[-1].item())
   print(int((sweep["CC"] > 1).sum()))
   print(radar.scan_info[["fixed_angle", "nyquist_velocity"]])

第一行输出 ``(363, 533) 39975.0``。首层共有 363 条径向。截取后，每条径向保留 533 个距离库，首库和末库中心的斜距分别为 75 m 和 39,975 m。下一行统计的是整个首层中 ``CC`` 大于 1 的距离库数，统计范围包括 40 km 以外的观测。

本例的 ``dbz`` 和 ``sweep["dBZ"]`` 共用对齐后的距离坐标。如果需要保留原有的探测范围，调用 ``get_sweep_field`` 时指定 ``range_mode="native"``。需要按方位角排序时，再加上 ``sort_by_azimuth=True``。

最后一行显示各层的标称固定角（``fixed_angle``）和奈奎斯特速度（``nyquist_velocity``）。本例为 PPI 扫描，首层标称仰角为 1.8°，奈奎斯特速度约为 31.59 m/s。查看 ``sweep.elevation`` 可见，各条径向的实际仰角约为 1.73°。

在 ``radar.scan_info`` 中还可以查到以下信息。

- 站址和仪器参数包括经度 ``longitude``、纬度 ``latitude`` （°）、海拔 ``altitude`` （m）和发射频率 ``frequency`` （GHz）。
- 扫描参数包括扫描方式 ``scan_type``、体扫起止时刻 ``start_time`` 和 ``end_time`` （UTC）、各层径向数 ``rays_per_sweep`` 和最大不模糊距离 ``unambiguous_range`` （m）。

常用观测字段
------------

.. raw:: html

   <span id="id6"></span><span id="id4"></span><span id="id5"></span>

下表列出读取天气雷达基数据标准格式（WSR-98D）文件后常见的字段。字段名区分大小写。转为 Py-ART 对象时，``dBT`` 对应 ``total_power``，数值仍表示滤波前的雷达反射率因子（dBZ）。详见 :doc:`glossary`。

.. list-table::
   :header-rows: 1
   :widths: 20 62 18

   * - 字段
     - 观测量
     - 单位
   * - ``dBT``
     - 滤波前雷达反射率因子
     - dBZ
   * - ``dBZ``
     - 滤波后雷达反射率因子
     - dBZ
   * - ``V``
     - 径向速度
     - m/s
   * - ``W``
     - 谱宽
     - m/s
   * - ``ZDR``
     - 差分反射率
     - dB
   * - ``CC``
     - 水平与垂直同偏振回波的相关系数幅值
     - 1
   * - ``PhiDP``
     - 差分相位
     - °
   * - ``KDP``
     - 比差分相位
     - °/km
   * - ``SNRH``
     - 水平通道信噪比
     - dB
   * - ``SNRV``
     - 垂直通道信噪比
     - dB

相关系数的幅值理论上应在 0 至 1 之间。本例首层却有 3,556 个距离库的 ``CC`` 大于 1，最大值约为 1.05。做定量分析前，先核对估算方法、标定和资料编码。若要用 ``PhiDP`` 估算 ``KDP``，还需检查差分相位是否发生折返。

部分资料还提供水凝物类别（``HCL``）和杂波标识（``CF``）。``Zc``、``Vc``、``Wc``、``ZDRc`` 和 ``KDPc`` 分别对应 ``dBZ``、``V``、``W``、``ZDR`` 和 ``KDP`` 的订正场。用 ``radar.available_fields(sweep=0)`` 查看首层实际包含哪些字段，使用订正场前还应了解所用的订正方法。
