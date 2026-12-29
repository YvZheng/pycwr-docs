基数据导出与格式交换
====================

保存基数据前先核对站址、扫描方式和距离库。文件写出与内存中的格式转换有不同的距离轴约束。对同一产品做定量比较时，同时检查坐标和观测值。

从 :doc:`入门教程 <../quickstart>` 获取 ZG170 标准格式基数据，从 :doc:`南京观测案例 <../gallery>` 获取 Z9250 的 SAB 文件。保留原文件名，在资料目录运行脚本。

写出参数
---------------

文件写出函数返回绝对路径字符串。简写入口 ``pycwr.io.write_*`` 和 :doc:`PRD 方法 <prd>` 通过 ``**kwargs`` 转交下文同名函数的关键字参数。

如果要把旧脚本改用简写入口，可先运行 :download:`writer_parity.py </examples/api/writer_parity.py>`。它在临时目录中分别调用底层函数与简写入口，逐字节比较 WSR-98D、SAB、MSG31 和 MSG1 的输出。两种调用产生相同字节，只能说明写出结果一致。导出是否保留原始观测值，仍要回读核对。

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 参数
     - 类型及约束
   * - ``prd``
     - PPI 体积扫描的 PRD 对象。调用对象方法时省略。
   * - ``filename``
     - 目标路径（字符串或路径对象）。缺少的父目录会自动创建。
   * - ``field_names``
     - 字段名或字段名序列。``None`` 按各格式规则选择字段。显式指定可避免导出不需要的物理量。
   * - ``overwrite``
     - 布尔值。默认目标已存在时抛出 ``FileExistsError``。设为 ``True`` 将替换原文件。
   * - ``strict``
     - WSR-98D 和 NEXRAD 支持此布尔参数。``True`` 拒绝明确请求但不支持或不存在的字段，``False`` 尝试跳过这些字段。仍须满足必需字段及格式约束。
   * - ``compression``、``compresslevel``
     - 仅 WSR-98D 与 SAB。``.bz2`` 后缀或 ``compression="bz2"`` 启用 bzip2，其他路径默认不压缩。``compresslevel`` 为 1–9 的整数，决定压缩块大小。

下列输出示例请分别在可写目录中运行。重复执行前应更换输出文件名。

WSR-98D 标准格式
------------------------

.. py:currentmodule:: pycwr.io

.. py:function:: write_wsr98d(prd, filename, **kwargs)

   写出标准格式基数据。要求经纬度、海拔和频率有效，每层至少两条径向。

.. py:currentmodule:: pycwr.io.WSR98DFile

.. py:function:: write_wsr98d(prd, filename, field_names=None, strict=True, overwrite=False, site_code=None, site_name=None, task_name=None, frequency=None, rda_version=None, radar_type=None, *, compression=None, compresslevel=9, range_mode='native')

   默认按原生网格写出，尽量保留原始库距、逐径向库数及编码精度。``range_mode="aligned"`` 使用每层共享距离轴。若各物理量的原生网格在文件头中无法同时表示，应分文件写出或显式选择对齐网格。

- ``site_code``、``site_name``、``task_name`` 为字符串。写入 ASCII 字段时分别限 8、32、32 字节。若需保留可识别的站名，请指定 ASCII 转写。
- ``frequency`` 为正浮点数（GHz）。``None`` 使用 ``scan_info`` 的频率。如站表缺失，不应仅根据波段猜测工作频率。
- ``rda_version`` 和 ``radar_type`` 是文件头中的整数版本号和雷达型号代码。默认优先沿用元数据，缺失时分别使用 722951 和 1。
- 默认选取可写字段，例如 ``dBT``、``dBZ``、``V``、``W``、``ZDR``、``CC``、``PhiDP``、``KDP``。``Zc``、``Vc``、``Wc``、``ZDRc`` 分别写入订正字段，``KDPc`` 不在写出表内。时间以 UTC 表示，秒计数必须在 0 至 2³¹−1 之间。

SA、SB 与 CB 定长记录
------------------------------

.. py:currentmodule:: pycwr.io

.. py:function:: write_sab(prd, filename, **kwargs)

   写出按仰角非降序排列的体积扫描。记录中没有站址坐标，输出文件名应保留原站号。

.. py:currentmodule:: pycwr.io.SABWrite

.. py:function:: write_sab(prd, filename, *, radar_type=None, field_names=None, velocity_resolution=None, vcp_number=None, overwrite=False, compression=None, compresslevel=9)

   ``radar_type`` 为字符串，可用 ``"SA"``、``"SB"``、``"SAB"`` 或 ``"CB"``。``None`` 读取原 SAB 元数据。``velocity_resolution`` 为径向速度量化间隔（0.5 或 1 m/s），默认沿用记录值，未知时为 0.5 m/s。谱宽固定为 0.5 m/s。``vcp_number`` 为整数，默认沿用体积扫描模式编号，未知时为 0。

可选 ``dBZ``、成对的 ``V`` 和 ``W``，或全部三项。``None`` 会检查所有现有字段，含其他物理量时需显式选择。SA/SB 的反射率和多普勒库距分别为 1000 m 和 250 m，CB 分别为 500 m 和 125 m。库距、有效库数和观测值须能按目标格式编码。普通 NaN 编为 0，明确的距离折叠标志编为 1。WSR-98D 的特殊码 2、4 无法在 SAB 中保存。

压缩写出与回读
^^^^^^^^^^^^^^^

:download:`下载 exchange_files.py </examples/api/exchange_files.py>`

.. literalinclude:: /examples/api/exchange_files.py
   :language: python

实测 ZG170 与南京站分别回读 5 层与 9 层。脚本逐层核对 ``dBZ``、``V``、``W`` 的原生距离坐标和观测值。此检查未涵盖全部文件头和特殊码。

NEXRAD Level II
------------------------------

.. py:currentmodule:: pycwr.io

.. py:function:: write_nexrad_level2_msg31(prd, filename, **kwargs)
                 write_nexrad_level2_msg1(prd, filename, **kwargs)

   MSG31 归档以 ``AR2V`` 开头，MSG1 以 ``ARCHIVE2`` 开头。:doc:`radar_format <io>` 可识别两种归档。回读请用 Py-ART 的 ``read_nexrad_archive``，PyCWR 只支持识别和导出。``icao`` 为四字符 ASCII 标识，缺省为 ``PYCW``。这个标识不代表真实台站注册信息。两个入口均不做 bzip2 压缩。

.. py:currentmodule:: pycwr.io.NEXRADLevel2File

.. py:function:: write_nexrad_level2_msg31(prd, filename, field_names=None, strict=True, overwrite=False, icao=None)

   MSG31 需要有效站址。可写 ``dBZ``、``V``、``W``、``ZDR``、``PhiDP``、``CC`` 的可用子集。各物理量使用各自的距离参数。

.. py:function:: write_nexrad_level2_msg1(prd, filename, field_names=None, strict=True, overwrite=False, icao=None)

   MSG1 必须有 ``dBZ``、``V``、``W``，后两者共用距离轴。三项共用 2312 字节，库数过多会截短，超出 8 位编码范围的值会被截限。此格式不写站址坐标。请检查导出警告。

:download:`下载 exchange_nexrad.py </examples/api/exchange_nexrad.py>`

.. literalinclude:: /examples/api/exchange_nexrad.py
   :language: python

使用 Py-ART 回读两个南京站归档，均得到 9 个扫描层和 3313 条径向。接收软件可能把不同库距的物理量映射到公共网格，不能仅以数组形状判断观测是否一致。通过 PRD 方法导出的等价调用见下方脚本。

:download:`下载 exchange_methods.py </examples/api/exchange_methods.py>`

Py-ART 与 xradar
------------------------------

.. py:currentmodule:: pycwr.core.interop

下列函数接收 ``prd`` 体积扫描对象。``field_names`` 指定字段名或字段名序列。``range_mode`` 可为 ``"aligned"`` 或 ``"native"``。默认按请求字段选择，显式仅选 ``dBZ`` 或 ``Zc`` 时优先使用原生距离库。多物理量交换时建议显式指定距离模式。

Py-ART 的 Radar 对象使用全卷公共距离轴。xradar 各扫描层可有不同的距离轴，同层各字段共用一条轴。频率转换为 Hz。

构造公共距离轴时，程序用双精度计算库中心位置。仅当每个位置都能用 ``float32`` 精确表示时，才以单精度保存该轴。遇到 250.1 m 等小数库距，距离轴可保留为 ``float64``。原生距离库按中心位置匹配（绝对容差 10⁻⁶ m），未观测的空位保留缺测。库中心不能落在同一网格上时抛出 ``ValueError``。此时可选 ``"aligned"`` 或按相容的距离轴分别导出。

.. py:function:: resolve_pyart_radar_class(use_external=None, strict=False)

   返回二元组（Radar 类，是否外部实现）。``use_external=False`` 指定随包实现，``None`` 优先选已安装的 Py-ART。``use_external=True`` 且 ``strict=True`` 时，无法导入外部类会抛出 ``ImportError``。

.. py:function:: clone_radar_to_class(radar, radar_class)

   将 ``radar`` 转换为目标 ``radar_class`` 的实例。若输入已属于目标类，直接返回原对象。否则深复制构造参数并创建新对象。

.. py:function:: build_radar_from_prd(prd, range_mode=None, field_names=None, radar_class=None, template_radar=None)

   构造指定 ``radar_class`` 的 Radar 对象，默认使用随包实现。可传 ``template_radar`` 提供仪器参数等附加元数据。各字段为（全卷径向数，公共距离库数）的掩码数组。

.. py:function:: export_pyart_radar(prd, existing_radar=None, range_mode=None, field_names=None, use_external=None, strict=False)

   按上述类选择规则返回 Radar。``existing_radar`` 是与输入对应的可选 Radar 对象。使用对齐网格且未指定字段时可直接复用或转换此对象，其他情况下仅作为模板。

.. py:function:: build_xradar_sweep_datasets(prd, range_mode=None, field_names=None)

   返回按 ``sweep_0`` 等分组名排列的 ``OrderedDict``，值为 ``xarray.Dataset``。物理量的维度为 ``time``、``range``，缺测用 NaN。``dBZ``、``V``、``W``、``CC`` 分别输出为 ``DBZ``、``VR``、``WRADH``、``RHOHV``。

.. py:function:: export_xradar_tree(prd, range_mode=None, field_names=None, strict=True)

   返回含根组与逐层子组的 DataTree。若环境无可用的 DataTree 实现，``strict=True`` 时抛出 ``ImportError``，``False`` 时退回逐层有序字典。

核对物理量
^^^^^^^^^^^^^^^

:download:`下载 exchange_objects.py </examples/api/exchange_objects.py>`

.. literalinclude:: /examples/api/exchange_objects.py
   :language: python

ZG170 的 Py-ART 对象有 1815 条径向和 973 个距离库。逐层导出与树形分组中首层 ``DBZ`` 的形状均为 ``(363, 973)``。本例 5 层共用同一距离轴。逐层比对导出的雷达反射率因子和径向速度，所有库中心斜距、观测值及缺测位置均与输入一致。另见 :doc:`../save_data` 和 :doc:`io`。
