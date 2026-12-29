读取基数据
=========================

要检查体扫和站址，先用 ``read_auto``。它识别 WSR-98D、SAB、CC、SC 和 PA 基数据，返回 ``PRD`` 体扫对象。若只需要某一层的观测值，可直接用 ``read_array``。已生成的业务产品超出这两类读取接口的范围。

自动读取
------------------

在 :doc:`quickstart` 的 ZG170 样本目录中依次运行以下代码。保留原文件名和压缩格式。

.. code-block:: python

   from pycwr.io import read_auto

   path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
   radar = read_auto(path)
   print(radar.summary()["site"])
   print(radar.available_fields(sweep=0))

ZG170 站的经纬度约为 113.011°E、23.145°N，海拔约 100 m。扫描层从 0 开始编号。首层含雷达反射率因子 ``dBZ``、径向速度 ``V``、谱宽 ``W`` 等 8 个字段。

- ``filename`` 接受文件路径或可定位的二进制流。支持未压缩文件、gzip、bzip2 和仅含一个文件的 ZIP。
- ``station_lon`` 和 ``station_lat`` 分别指定经度和纬度（°），东经和北纬为正。``station_alt`` 指定天线海拔（m）。
- ``effective_earth_radius`` 指定计算波束几何时的等效地球半径（m）。

SAB 记录不含站址坐标。若无法从文件名和站表确定站址且用户未提供完整坐标，程序会发出警告，未知分量保留为 ``NaN``。绘制地图或组网前请 :doc:`核实站址 <questions>`。

指定格式读取
---------------------

已确认记录结构时可调用 ``read_WSR98D``、``read_SAB``、``read_CC``、``read_SC`` 或 ``read_PA``。返回值均为 ``PRD``。下例按 WSR-98D 格式读取 ZG170 的 5 个扫描层、1,815 条径向。

.. code-block:: python

   from pycwr.io import read_WSR98D

   volume = read_WSR98D(path)
   print(volume.nsweeps, volume.nrays)

同一型号的雷达可以写出不同格式。:doc:`Z9240 站的 SC 型资料 <cases/sc>` 每条径向占 3,132 字节，属于 SAB 定长记录，应使用 ``read_auto`` 或 ``read_SAB``。``read_SC`` 适用于带 1,024 字节文件头和 4,000 字节径向记录的 SC/CD 1.0 体积扫描。

:doc:`ZSE01 的 XAD 文件 <cases/xad>` 采用 WSR-98D 的一种变体，径向长度的计算方式与标准不同。解压后的体积超过整卷读取上限，可用 ``read_array`` 或 ``iter_sweeps`` 按层读取。

:doc:`FSM00 的 ETW 文件 <cases/etw>` 采用 NetCDF4 结构，不能直接交给 ``read_PA``。仅凭文件属性无法确定天线体制。

配合 Py-ART
----------------------

安装 Py-ART 后，转换时优先使用其 ``Radar`` 类。外部库不可用时默认可返回内置兼容对象。需要明确使用外部 Py-ART 时，按 :doc:`save_data` 中的示例启用严格检查。

.. code-block:: python

   pyart_radar = radar.to_pyart_radar()
   print(pyart_radar.nrays)

按需读取数组
---------------------------

对于 WSR-98D 的 PPI 扫描和定长 SAB 记录，数组接口按文件采集顺序解码，无需查站表或计算地理坐标。以下先提取首层斜距不超过 40 km 的雷达反射率因子，再逐层读取全距离的反射率因子和径向速度。

.. code-block:: python

   from pycwr import iter_sweeps, read_array

   dbz = read_array(path, "dBZ", sweep=0, max_range_km=40)
   print(dbz.shape, dbz.dtype)

   for index, fields in enumerate(iter_sweeps(path, fields=["dBZ", "V"])):
       print(index, {key: data.shape for key, data in fields.items()})

首个数组输出 ``(363, 533) float32``。两维依次为径向和距离库，已解码为物理量，缺测为 ``NaN``。仅读取首层不能验证整份文件的完整性。

``iter_sweeps`` 在这个样本中返回 5 个字典，每个字典的两个数组均为 ``(363, 973)``。换用其他文件时，缺少的字段会被省略，同一层的不同字段也可能有不同的距离库数。若反射率因子与速度分开采集，``PRD`` 会按扫描策略配对，层号可能与文件不同。

参阅 :doc:`data_structure`、:doc:`api/io` 和 :doc:`api/prd`。
