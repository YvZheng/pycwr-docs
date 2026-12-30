体扫数据结构
==============

读取一次体积扫描后，``read_auto`` 返回一个 ``PRD`` 对象。各扫描层的径向数、库距和探测范围可能不同。下面以南京站的观测为例，看看为什么同一层的反射率因子有 460 个距离库，对齐后却有 920 个。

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

南京站在低仰角分别扫描反射率因子和多普勒参量。PyCWR 将对应的两次扫描配成一层。配对后，这次体扫共有 9 层、3,313 条径向。首层标称仰角 0.5°，有 370 条径向，包含反射率因子（``dBZ``）、径向速度（``V``）和谱宽（``W``）。

- ``radar.fields[i]`` 是第 ``i`` 层的 ``xarray.Dataset``，层号从 0 开始。各字段按径向采样时间（``time``）和斜距（``range``）排列，共享对齐后的距离轴。
- ``radar.scan_info`` 保存站址、体扫时间和各层扫描参数。
- 对于部分观测量，``radar.extended_fields`` 保留了原始距离坐标及对应的观测值。可用 ``get_sweep_field`` 读取。
- ``radar.product`` 保存计算得到的产品，例如 :doc:`CR`。

比较不同观测量的距离库
----------------------

.. raw:: html

   <span id="aligned-native"></span>

.. code-block:: python

   native = radar.get_sweep_field(0, "dBZ", range_mode="native")
   aligned = radar.get_sweep_field(0, "dBZ", range_mode="aligned")
   for field in (native, aligned):
       spacing = field.range[1].item() - field.range[0].item()
       print(field.shape, spacing, field.range[-1].item() / 1000)

每行依次给出数组形状（径向数、每条径向的距离库数）、库距（m）和最远距离库中心的斜距（km）。

.. code-block:: text

   (370, 460) 1000.0 460.0
   (370, 920) 250.0 230.0

第一行保留了反射率因子的原始距离坐标（``native``）。反射率因子的库距为 1 km，460 个库覆盖到 460 km。第二行将反射率因子换算到多普勒参量的距离坐标上（``aligned``）。多普勒参量的库距为 250 m，920 个库只覆盖到 230 km。对齐后，距离库数增加了，原始观测的距离分辨率仍然不变。

要看 230 km 以外的回波，可用上面的 ``native``，也可调用 ``radar.get_native_sweep_field(0, "dBZ")``。要在共同探测范围内逐库比较反射率因子和径向速度，两个字段都选 ``range_mode="aligned"``。

为什么选了 ``native`` 仍有 370 条径向？这里的 ``native`` 只指距离坐标。文件中第一次扫描记录了 366 条反射率径向，第二次扫描记录了 370 条多普勒径向。配对时，程序为每条多普勒径向选取方位角最接近的反射率径向。查看原始采集顺序和两次扫描的时间差，见 :doc:`cases/volume`。

原始与订正字段分别存储，见 :doc:`select_data` 和 :doc:`api/prd`。
