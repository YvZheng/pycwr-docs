基数据读写
===============

.. raw:: html

   <span id="io-api"></span>

读取一次体积扫描并计算产品，使用 ``read_auto``。仅提取原始扫描层的观测值，使用 ``read_array`` 或 ``iter_sweeps``。三者也可从 ``pycwr`` 直接导入。

从 :doc:`入门教程 <../quickstart>` 获取 ZG170 站的标准格式（WSR-98D）基数据，从 :doc:`南京观测案例 <../gallery>` 获取 Z9250 的 SAB 文件。保留原文件名，在资料目录运行脚本。

读取一次体积扫描
----------------

.. py:currentmodule:: pycwr.io

.. py:function:: read_auto(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)

   根据文件内容和文件名判断格式，返回 :doc:`PRD <prd>` 对象。输入应为基数据。产品文件、NEXRAD Level II 归档及无法识别的格式均不能作为体积扫描读入。

以下六个读取函数使用相同的参数。

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - 参数
     - 类型及含义
   * - ``filename``
     - 文件路径或可定位的二进制流。支持未压缩、gzip、bzip2 和仅含一个文件的 ZIP。
   * - ``station_lon``、``station_lat``
     - 浮点数，东经、北纬为正（°）。按需覆盖站址，经度范围 −180 至 180，纬度范围 −90 至 90。
   * - ``station_alt``
     - 雷达海拔高度（浮点数，m）。不要将天线距地高度直接用作海拔高度。
   * - ``effective_earth_radius``
     - 等效地球半径（正浮点数，m）。默认采用 6 371 km 的 4/3 倍，假设大气折射符合标准条件。

站址参数为 ``None`` 时沿用文件或站表信息。SAB 记录无经纬度，读入时从文件名提取站号。站表未命中且未提供完整站址时，程序发出警告，未指定的站址分量为 NaN。应先核实站号、迁站历史及天线海拔，再进行地理定位。

.. py:function:: read_WSR98D(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)

   读取 WSR-98D 标准格式基数据，返回 PRD。通用头中的文件类型须为基数据。相关字段与距离库见 :doc:`readers/wsr98d`。

.. py:function:: read_SAB(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)

   读取旧式 SA、SB、CB 等定长径向记录，返回 PRD。分离扫描配对会改变扫描层编号，见 :doc:`readers/sab`。

.. py:function:: read_CC(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)

   读取 CC 系列体积扫描文件，返回 PRD。要求文件头给出的径向总数与 3000 字节定长记录一致。参见 :doc:`readers/cc`。 :download:`阿克苏 CC-D 读取示例 </examples/api/readers_cc.py>` 可核对站址与字段。

.. py:function:: read_SC(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)

   读取 SC/CD 1.0 基数据，返回 PRD。对应 1024 字节文件头和 4000 字节径向记录，详见 :doc:`readers/sc`。 用 :download:`readers_sc_cd.py </examples/api/readers_sc_cd.py>` 核对各层距离轴。

.. py:function:: read_PA(filename, station_lon=None, station_lat=None, station_alt=None, effective_earth_radius=None)

   读取通用头类型为 16 的相控阵天气雷达基数据，返回 PRD。核对波束配置与扫描层数，见 :doc:`readers/pa`。 用 :download:`readers_pa.py </examples/api/readers_pa.py>` 核对各层距离轴。

文件名含 ``SC`` 也可能采用 SAB 的 3132 字节定长记录。先用 ``read_auto`` 或 ``radar_format`` 识别布局。:doc:`Z9240 实例 <../cases/sc>` 由 ``read_SAB`` 读取。

:download:`下载 io_volume.py </examples/api/io_volume.py>`

.. literalinclude:: /examples/api/io_volume.py
   :language: python

ZG170 的 5 层共 1815 条径向，首层有 363 条径向、973 个距离库。南京站配对后有 9 层、3313 条径向。阿克苏站的 :doc:`CC 实测样本 <readers/cc>` 在文件头标为 ``CINRAD-CC-D``，可用 ``read_auto`` 或 ``read_CC`` 读取。SC/CD 1.0 和 PA 仍缺少相应格式的实测样本。

按原始扫描层读取
----------------

下列函数仅支持 WSR-98D 的 PPI 扫描和 SAB 定长记录。``filename`` 与 ``read_auto`` 的输入要求相同。文件内按采集顺序从 0 编号，反射率和多普勒分离扫描分别计数。输出已解码为物理量，缺测为 NaN，不查站表、不计算地理坐标。

:doc:`ZSE01 的 XAD 文件 <../cases/xad>` 站码为 ``NADPA``，通用头类型为 1。该文件采用 WSR-98D 的一种变体，径向头记录的长度与实际字节数不同。解压后超过 ``read_auto`` 的 1 GiB 上限。用 ``read_array`` 提取单层，或用 ``iter_sweeps`` 遍历全部 12 层。11 个矩中有 10 个可按字段名读取，类型 23 未映射。

.. py:function:: read_array(filename, field='dBZ', sweep=0, max_range_km=None, *, dtype='float32')

   读取非负整数 ``sweep`` 指定的原始扫描层。``field`` 为单个字段名（字符串），如 ``dBZ`` 表示雷达反射率因子的对数值（dBZ），``V`` 表示径向速度（m/s）。返回二维 ``numpy.ndarray``，次序为径向、距离库。字段不存在时抛出 ``KeyError``，层号超出文件范围时抛出 ``IndexError``。部分读取不能代替全文件完整性检查。

.. py:function:: iter_sweeps(filename, fields=None, max_range_km=None, *, dtype='float32')

   ``fields`` 接受单个字段名或非空的字段名序列，``None`` 读取全部已知字段。每层产生一个字典，键为字段名，值为二维数组。某层没有的字段将被省略，可能得到空字典。格式不支持的字段名会触发 ``KeyError``。中途退出迭代时调用 ``close()`` 释放资源。

``max_range_km`` 是正浮点数，按原生距离库中心的斜距筛选，保留小于或等于该值的距离库。``None`` 表示不限距离。``dtype`` 可选 ``float32`` 或 ``float64``。各层和各物理量的距离库数允许不同。

:download:`下载 io_arrays.py </examples/api/io_arrays.py>`

.. literalinclude:: /examples/api/io_arrays.py
   :language: python

ZG170 首层库距 75 m，首库中心距雷达 75 m。40 km 范围内保留 533 库，所得数组形状为 ``(363, 533)``。

文件写出
---------------

WSR-98D、SAB、NEXRAD Level II 的输出参数、编码限制和回读检查见 :doc:`exchange`。使用示例见 :doc:`../save_data`。

格式与站址
---------------

.. py:currentmodule:: pycwr.io.util

.. py:function:: radar_format(filename)

   ``filename`` 为路径或可定位的二进制流。返回格式标识字符串 ``WSR98D``、``SAB``、``CC``、``SC``、``PA`` 或 ``NEXRAD_LEVEL2``，无法判断时返回 ``None``。程序优先检查文件头，必要时参考文件名。以 ``AR2V`` 或 ``ARCHIVE2`` 开头的文件均识别为 ``NEXRAD_LEVEL2``。PyCWR 支持 :doc:`导出归档 <exchange>`。用 ``read_auto`` 读取上述归档会抛出 ``TypeError``。

.. py:function:: get_radar_info(filename)

   按文件名中的唯一四位数字站号查表，如 ``Z9250``。``filename`` 为路径或带名称的流。返回四元组，顺序依次为纬度（°）、经度（°）、海拔（m）、频率（GHz）。

.. py:function:: get_radar_sitename(filename)

   从相同的 ``filename`` 查站名（字符串）。站号未识别时返回 ``"Unknown"``。

.. py:exception:: UnknownStationError

   ``ValueError`` 的子类。``get_radar_info`` 无法确定唯一站号或站表缺少该站时抛出。

时间编码
---------------

.. py:function:: julian2date(JulianDate, Msec)

   ``JulianDate`` 为整数日序，1 对应 1970-01-01。``Msec`` 为当日零时起的毫秒数（整数）。返回无时区的 ``datetime.datetime``。

.. py:function:: julian2date_SEC(Sec, Msec)

   ``Sec`` 为自 1970-01-01 00:00:00 起的整秒数。此函数的 ``Msec`` 单位为 **微秒** ，返回无时区的 ``datetime.datetime``。

.. py:function:: make_time_unit_str(dtobj)

   ``dtobj`` 为表示 UTC 的日期时间对象。按秒构造 ``seconds since YYYY-MM-DDThh:mm:ssZ`` 字符串，舍去小数秒，不自动转换时区。

.. py:function:: date2num(dates, units)

   按上述 ``units`` 字符串把 ``dates`` 转为相对秒数。支持无时区的 ``datetime`` 或 ``numpy.datetime64`` 标量和数组。标量返回浮点数，数组返回同形状的 ``float64`` 数组。

:download:`下载 io_metadata.py </examples/api/io_metadata.py>`

.. literalinclude:: /examples/api/io_metadata.py
   :language: python

两种时间编码示例的差值为 1.5 s。各格式的时间来源与方位角计算见 :doc:`readers`。
