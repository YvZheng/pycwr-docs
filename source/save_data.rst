导出与数据交换
==============

.. raw:: html

   <span id="id2"></span>

将 :doc:`quickstart` 的 ZG170 文件放入单独的可写目录，依次运行以下示例。先核实站址、频率和各字段的距离坐标。

导出 WSR-98D、SAB 或 NEXRAD 文件时，PyCWR 默认保留已有文件。若目标文件已存在，请换一个文件名。写入 NetCDF 前也请检查文件名。导出后重新读取文件，逐项核对观测量、单位、观测时间、距离库中心位置和缺测值。

导出标准格式（WSR-98D）基数据并压缩
------------------------------------------------

.. raw:: html

   <span id="wsr98d-nexrad"></span><span id="id3"></span>

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   path = radar.to_wsr98d("volume.bin.bz2", compresslevel=5)
   restored = read_auto(path)
   print(restored.nsweeps, restored.nrays)
   print(restored.available_fields(sweep=0))

回读得到 5 层、1,815 条径向，首层仍有 8 个字段。要逐库比较回读结果与原始资料，见 :doc:`cases/export`。

``.bz2`` 后缀或 ``compression="bz2"`` 可启用 bzip2，``compresslevel`` 为 1 至 9 的整数。每层强度场和多普勒场各支持一种等间距距离网格。若同组字段的网格冲突，可分文件导出。指定 ``range_mode="aligned"`` 会舍去共享距离轴之外的观测。

要写出 SA、SB 或 CB 定长记录，可用 ``radar.to_sab``。该格式限制可用字段、库距及数值范围，本例 75 m 的库距不符合要求。文件名要保留站号，参见 :doc:`南京站 SAB 写出示例 <api/exchange>`。原始与订正变量在 ``PRD`` 中分别存储。

Py-ART 与 xradar
------------------------------

.. raw:: html

   <span id="py-art-cfradial"></span>

下例使用 Python 3.10 及以上的完整安装。Py-ART 可写出 Cf/Radial 文件。xradar 数据树按扫描层分组保存，需要支持分组的 NetCDF 后端。

.. code-block:: python

   import pyart
   import xarray as xr

   external = radar.to_pyart_radar(use_external=True, strict=True)
   pyart.io.write_cfradial("cfradial.nc", external)
   cf = pyart.io.read_cfradial("cfradial.nc")
   print(cf.nsweeps, cf.nrays)

   tree = radar.to_xradar()
   tree.to_netcdf("sweeps.nc")
   with xr.open_dataset("sweeps.nc", group="sweep_0") as first:
       print(first["DBZ"].shape)

Cf/Radial 文件读得 5 层、1,815 条径向。分组文件中 ``sweep_0`` 的 ``DBZ`` 形状为 ``(363, 973)``，两维依次为 ``time`` 和 ``range``。同一反射率字段在 PyCWR、Py-ART 和这份 xradar 数据树中分别名为 ``dBZ``、``reflectivity`` 和 ``DBZ``。

需要逐层写出时，可用 ``radar.to_xradar_sweeps()`` 取得各层数据集并调用 ``to_netcdf``。时间单位与日历由 NetCDF 编码保存。

NEXRAD Level II
------------------------------

.. code-block:: python

   radar.to_nexrad_level2_msg31("volume.ar2v", field_names=["dBZ", "V", "W"])
   check = pyart.io.read_nexrad_archive("volume.ar2v")
   print(check.nsweeps, check.nrays)

PyCWR 只支持写出 NEXRAD Level II，本例用 Py-ART 回读 MSG31 文件，得到 5 层、1,815 条径向。起始距离和库距必须能以整数米表示。MSG31 和 WSR-98D 按字段选择偏移量和存储宽度，不能表示的数值会触发错误。

``to_nexrad_level2_msg1`` 不保存完整站址，超出记录容量的距离库会被截断并发出警告。

函数入口 ``write_wsr98d``、``write_sab``、``write_nexrad_level2_msg31`` 和 ``write_nexrad_level2_msg1`` 见 :doc:`api/exchange`。对象方法见 :doc:`api/prd`。
