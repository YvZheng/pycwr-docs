体扫数据结构
==============

``read_auto`` 返回的 ``PRD`` 按扫描层保存观测。各层的径向数、库距和最远距离都可能不同。要比较反射率因子与径向速度，先检查两者的采样位置。

下载 `南京 Z9250 基数据 <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_，保留原文件名。资料来自 PyRadar，观测时段为 2016 年 7 月 1 日 00:10–00:16 UTC。使用条件见 :doc:`cases/volume`。在下载目录依次运行以下代码。

体扫与扫描层
------------

.. raw:: html

   <span id="prd"></span>

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
   print(radar.summary()["site"])
   print(radar.nsweeps, radar.nrays)
   print(radar.sweep_summary()[0])
   print(radar.available_fields(sweep=0))

分离扫描配对后，本例共有 9 层、3,313 条径向。首层标称仰角 0.5°，有 370 条径向，字段为 ``dBZ``、``V`` 和 ``W``。

- ``radar.fields[i]`` 是第 i 层的 ``xarray.Dataset``。各字段沿 ``time`` 和 ``range`` 两维排列，共享对齐后的距离轴。
- ``radar.scan_info`` 保存站址、体扫时间和各层扫描参数。
- ``radar.extended_fields`` 保留部分使用独立距离轴的原生场。可通过 ``get_sweep_field`` 提取。
- ``radar.product`` 保存计算得到的产品，例如 :doc:`CR`。

原生距离库和对齐距离库
----------------------

.. raw:: html

   <span id="aligned-native"></span>

.. code-block:: python

   native = radar.get_sweep_field(0, "dBZ", range_mode="native")
   aligned = radar.get_sweep_field(0, "dBZ", range_mode="aligned")
   for field in (native, aligned):
       spacing = field.range[1].item() - field.range[0].item()
       print(field.shape, spacing, field.range[-1].item() / 1000)

输出依次为数组形状、库距（m）和最远库中心斜距（km）。

.. code-block:: text

   (370, 460) 1000.0 460.0
   (370, 920) 250.0 230.0

``native`` 保留原生反射率因子的 1 km 库距，最远达 460 km。``aligned`` 把它对齐到多普勒距离轴，库距缩短至 250 m，最远仅 230 km。重采样增加了库数，原始观测的距离分辨率不变。

``radar.get_native_sweep_field(0, "dBZ")`` 也能取得原生距离库。逐库比较时，反射率因子和径向速度都选 ``range_mode="aligned"``。

这里的 ``native`` 仅指距离坐标。文件首层采集反射率因子，共 366 条径向。配对时，程序按最接近的方位角，为下一层的 370 条多普勒径向匹配反射率因子。需要原始采集顺序和分扫时刻时，见 :doc:`cases/volume`。

原始与订正字段分别存储，见 :doc:`select_data` 和 :doc:`api/prd`。
