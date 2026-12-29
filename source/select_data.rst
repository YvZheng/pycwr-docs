选取字段与距离库
================

``range`` 记录沿波束的斜距，单位为 m。以下用 :doc:`quickstart` 的 ZG170 样本，按距离坐标截取首层，再检查双偏振参量的取值。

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

输出 ``(363, 533) 39975.0``。每条径向保留 533 个库，首库和末库中心的斜距分别为 75 m 和 39,975 m。

``sweep["dBZ"]`` 与这里选用的 ``aligned`` 场共用距离坐标。需要原生覆盖范围时指定 ``range_mode="native"``。按方位角排序时传入 ``sort_by_azimuth=True``。

``scan_info`` 中的 ``fixed_angle`` 为标称固定角（°），``nyquist_velocity`` 为奈奎斯特速度（m/s）。本例首层分别约为 1.8° 和 31.59 m/s。实际径向仰角约为 1.73°，见 ``sweep.elevation``。

- 站址和仪器参数包括经度 ``longitude``、纬度 ``latitude`` （°）、海拔 ``altitude`` （m）、发射频率 ``frequency`` （GHz）。
- 扫描参数包括 ``scan_type``、体扫起止时刻 ``start_time`` 和 ``end_time`` （UTC）、各层径向数 ``rays_per_sweep`` 和最大不模糊距离 ``unambiguous_range`` （m）。

字段关键词
------------

.. raw:: html

   <span id="id6"></span><span id="id4"></span><span id="id5"></span>

下表按 WSR-98D 格式列出常用字段，字段名区分大小写。``dBT`` 在 Py-ART 中映射为 ``total_power``，数值仍表示滤波前的雷达反射率因子（dBZ）。详见 :doc:`glossary`。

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

本例首层有 3,556 个距离库的 ``CC`` 大于 1，最大约 1.05。相关系数幅值理论上应在 0 至 1 之间。定量分析前应核对估算方法、标定和资料编码。由 ``PhiDP`` 估算 ``KDP`` 前还应检查相位折返。

``HCL`` 为水凝物类别，``CF`` 为杂波标识。``Zc``、``Vc``、``Wc``、``ZDRc`` 和 ``KDPc`` 分别为 ``dBZ``、``V``、``W``、``ZDR`` 和 ``KDP`` 的订正场。先用 ``radar.available_fields(sweep=0)`` 核对字段是否存在，再查明订正方法。
