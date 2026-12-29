配置与字段元数据
================

查阅 PRD 字段使用 ``default_config``，核对站号使用 ``location_config``。``pyart_config`` 为 :doc:`内置 Radar 类 <compat>` 提供另一套字段名、显示范围和元数据。读取物理量时优先检查文件和实际数组的单位。

站表与地理边界
---------------

.. py:currentmodule:: pycwr.configure.location_config

.. py:data:: Radar_info_Path
             CN_shp_path

   随包提供的站表 JSON 和省级行政区划 Shapefile 的路径字符串。文件路径取决于安装位置。

.. py:data:: radar_info

   以数字站号为索引的 ``pandas.DataFrame``。``Longitude``、``Latitude`` 分别为经纬度（°），``Elevation`` 为海拔（m），``Frequency`` 为频率（GHz）。使用前核对观测日期和台站变迁，历史站表可能缺站。按文件名查表见 :doc:`io`。

.. py:function:: get_cn_shp_info()

   返回并缓存 ``cartopy.io.shapereader.Reader`` 对象。无参数，要求安装 Cartopy，缺失时抛出 ``ImportError``。兼容属性 ``CN_shp_info`` 访问同一对象。边界数据仅作定位参考。

插值与组网参数
---------------

.. py:currentmodule:: pycwr.configure.config

.. py:data:: cfg

   ``EasyDict`` 实例。``cfg.interp.mroi`` 为最小影响半径（默认 500 m），``cfg.interp.coeff`` 为半径随距离增大的系数（默认 50）。``cfg.network`` 存放 :doc:`组网参数 <network>`，如最大距离 ``max_range_km`` （460 km）与时间容差 ``time_tolerance_minutes`` （10 min）。在运行组网前指定实际输入目录、区域和高度。

PRD 字段与显示设置
----------------------

.. py:currentmodule:: pycwr.configure.default_config

.. py:data:: CINRAD_field_mapping
             DEFAULT_METADATA

   两个字典分别将短字段名映射为元数据名，将元数据名映射为单位、标准名等属性。先用 ``CINRAD_field_mapping["dBZ"]`` 取得 ``"reflectivity"``，再查后者。

.. py:data:: FILL_VALUE

   默认填充值，浮点数 −9999.0。解码后的缺测通常为 NaN 或掩码。读取存储文件时按对应变量的 ``_FillValue`` 解释。

.. py:data:: CINRAD_COLORMAP
             CINRAD_field_bins
             CINRAD_field_normvar

   按元数据名索引的三个绘图字典，分别给出色图名、分级数、显示上下限。上限与下限使用物理量自身的单位。``−1`` 表示由有限值估计范围。默认科学色标和速度的特殊处理可覆盖这些设置，实际分级请查 :doc:`draw`。

.. py:data:: HYDROMETEOR_CLASS_NAMES_ZH
             HYDROMETEOR_CLASS_SHORT_LABELS_ZH
             HYDROMETEOR_CLASS_COLORS

   按水凝物分类编号 1–10 排列的三个元组，分别给出中文名称、含编号的短标签、十六进制颜色。类别 ``k`` 使用下标 ``k - 1``。部分类型共用颜色，应按数值区分类别，参见 :doc:`retrieve`。

核对南京站元数据
^^^^^^^^^^^^^^^^

在 :doc:`南京资料 <../gallery>` 目录运行。该示例需要 Cartopy，安装见 :doc:`../installation`。

:download:`下载 config.py </examples/api/config.py>`

.. literalinclude:: /examples/api/config.py
   :language: python

站表中 9250 对应 ``NanJing``，东经 118.7°、北纬 32.19°，海拔 138.8 m。SAB 读取也查询此表，两者一致只能说明查表结果相同。

Radar 字段映射
--------------------

.. py:currentmodule:: pycwr.configure.pyart_config

.. py:function:: load_config(filename=None)

   在当前进程中加载配置，返回 ``None``。``filename`` 为受信任的 Python 配置文件路径，省略时恢复包内默认值。模块初次导入时可由环境变量 ``PYART_CONFIG`` 指定文件，加载失败会警告并使用默认值。加载配置会执行该文件中的 Python 代码。

配置文件需定义 ``DEFAULT_METADATA``、``FILE_SPECIFIC_METADATA``、``FIELD_MAPPINGS``、``FILL_VALUE``、``DEFAULT_FIELD_NAMES``、``DEFAULT_FIELD_COLORMAP`` 和 ``DEFAULT_FIELD_LIMITS``。结构参照包内 ``pyart_default_config.py``。

.. py:function:: get_metadata(p)

   以字符串键 ``p`` 查询默认属性，返回字典的浅拷贝。未定义时返回空字典。

.. py:function:: get_fillvalue()

   返回当前配置的缺测填充值，默认 −9999.0。

.. py:function:: get_field_name(field)

   ``field`` 为配置字段标识，例如 ``"reflectivity"``。返回对应字段名字符串。未知键抛出 ``KeyError``。

.. py:function:: get_field_mapping(filetype)

   ``filetype`` 为格式标识字符串，例如 ``"nexrad_archive"``。返回文件字段名映射字典的浅拷贝。未知格式抛出 ``KeyError``。该映射不表示 ``read_auto`` 能读入相应格式。

.. py:function:: get_field_colormap(field)

   按 ``field`` 字符串返回色图名。未配置时取 Matplotlib 的 ``image.cmap``。返回名称不保证本地已注册该色图。

.. py:function:: get_field_limits(field, container=None, selection=0)

   按 ``field`` 字符串返回以该物理量单位表示的上下限二元组，未知字段返回 ``(None, None)``。动态范围由配置中的函数根据可选 ``container`` 对象和从 0 开始的整数层号 ``selection`` 计算。

.. py:class:: FileMetadata(filetype, field_names=None, additional_metadata=None, file_field_names=False, exclude_fields=None, include_fields=None)

   按格式和字段选择规则建立元数据查询对象。``filetype`` 为格式字符串，``field_names`` 为文件字段名到目标名的可选字典。``file_field_names=True`` 保留原名，优先于映射。``additional_metadata`` 为按参数名索引的属性字典。``exclude_fields`` 和 ``include_fields`` 为映射后字段名的可选序列，排除优先。

.. py:method:: FileMetadata.get_field_name(file_field_name)

   传入文件字段名 ``file_field_name``。返回映射后的名称。映射表中无此字段、被排除或不在指定的保留列表时返回 ``None``。没有映射表时按原名筛选。

.. py:method:: FileMetadata.get_metadata(p)

   按字符串 ``p`` 查找元数据，依次检查用户指定属性、格式专用属性、默认属性。返回首个匹配字典的浅拷贝，找不到时返回空字典。实例可直接以 ``meta(p)`` 调用。

.. py:currentmodule:: pycwr.configure.pyart_default_config

.. py:function:: velocity_limit(container=None, selection=0)
                 spectrum_width_limit(container=None, selection=0)

   ``container`` 可为提供 ``get_nyquist_vel`` 的 Radar。按整数层号 ``selection`` 取首条径向奈奎斯特速度 ``v`` （m/s），分别返回 ``(-v, v)`` 与 ``(0, v)``。层号越界时改用第 0 层。无法取得参数时以 30 m/s 计算显示范围，该值不能用于退模糊。

核对速度范围
^^^^^^^^^^^^^^^

在独立进程中运行示例，以免重置交互会话的配置。使用 :doc:`ZG170 基数据 <../quickstart>`。

:download:`下载 config_metadata.py </examples/api/config_metadata.py>`

.. literalinclude:: /examples/api/config_metadata.py
   :language: python

ZG170 首层的速度显示范围约为 −31.59 至 31.59 m/s，谱宽为 0 至 31.59 m/s。这是内置 Radar 配置返回的显示范围。

按需计算的变量
---------------

.. py:currentmodule:: pycwr.configure.pyart_lazydict

.. py:class:: LazyLoadDict(dic)

   接受字典 ``dic``，返回支持延迟计算的可变映射。保留对原字典的引用。内置 Radar 的逐库坐标使用此类。

.. py:method:: LazyLoadDict.set_lazy(key, value_callable)

   ``key`` 为可哈希键，``value_callable`` 为无参数可调用对象。设置时移除旧值，首次访问时计算并缓存，设置方法返回 ``None``。

.. py:method:: LazyLoadDict.copy()

   返回新的映射，浅拷贝已计算的值和待调用的函数。复制本身不会触发计算。

.. py:method:: LazyLoadDict.has_key(key)

   返回是否包含 ``key`` 的布尔值。与 ``key in field`` 一样，检查时可能触发计算。只需列出键时使用 ``list(field)``。

:download:`下载 config_lazy.py </examples/api/config_lazy.py>`

.. literalinclude:: /examples/api/config_lazy.py
   :language: python

使用同一份 ZG170 文件。访问 ``field["data"]`` 后才读取首层 ``dBZ``，结果形状为 ``(363, 973)``。

字段名、编码和算法参数
---------------------------------------------

.. py:currentmodule:: pycwr.core.NRadar

.. py:attribute:: PRD.FIELD_ALIASES

   字段名与候选字段元组的对应表。``"dBZ"`` 首选原始反射率因子，其次为 ``"Zc"``。逐层检查实际取用的字段名，见 :doc:`prd`。

.. py:currentmodule:: pycwr.core.interop

.. py:data:: XRADAR_FIELD_MAPPING

   导出时从 PyCWR 字段到 xradar 变量名的字典，如 ``dBZ`` 对应 ``DBZ``。参见 :doc:`exchange`。

.. py:currentmodule:: pycwr.io.util

.. py:data:: DEFAULT_MAX_READ_BYTES

   部分读取路径的默认字节数上限。默认 256 MiB，模块导入时可由环境变量 ``PYCWR_MAX_READ_BYTES`` 设置。各读取器另有格式限制，见 :doc:`../cases/xad`。

.. py:currentmodule:: pycwr.io.WSR98DFile

.. py:data:: WSR98D_WRITE_FIELD_SPECS

   WSR-98D 写出字段及其矩号、比例因子、偏移量和库字长（字节）的有序字典。读取时以实际矩头为准。

.. py:currentmodule:: pycwr.io.NEXRADLevel2File

.. py:data:: NEXRAD_MSG1_FIELD_SPECS

   NEXRAD Level II 消息 1 的有序编码表，按字段名查比例因子和偏移量。

.. py:currentmodule:: pycwr.io.NEXRADLevel2File

.. py:data:: NEXRAD_MSG31_FIELD_SPECS

   NEXRAD Level II 消息 31 的有序编码表，按字段名查比例因子和偏移量。另含矩标识和位数。

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SABProtocol

.. py:data:: GATE_LIMITS

   2,432 和 4,132 字节记录的反射率及多普勒距离库数上限，分别为 (460, 920) 和 (800, 1600)。3,132 字节记录须另查文件头。

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SABProtocol

.. py:data:: dtype_sab

   :doc:`SAB 记录结构 <readers/sab>` 的共享格式对象，供读取器查询字节位置和数据类型。

.. py:currentmodule:: pycwr.io.BaseDataProtocol.CCProtocol

.. py:data:: dtype_cc

   :doc:`CC 记录结构 <readers/cc>` 的共享格式对象，供读取器查询字节位置和数据类型。

.. py:currentmodule:: pycwr.io.BaseDataProtocol.SCProtocol

.. py:data:: dtype_sc

   :doc:`SC/CD 记录结构 <readers/sc>` 的共享格式对象，供读取器查询字节位置和数据类型。

.. py:currentmodule:: pycwr.io.BaseDataProtocol.WSR98DProtocol

.. py:data:: dtype_98D

   :doc:`WSR-98D 记录结构 <readers/wsr98d>` 的共享格式对象，供读取器查询字节位置和数据类型。

.. py:currentmodule:: pycwr.io.BaseDataProtocol.PAProtocol

.. py:data:: dtype_PA

   :doc:`PA 记录结构 <readers/pa>` 的共享格式对象，供读取器查询字节位置和数据类型。

.. py:currentmodule:: pycwr.qc.attenuation

.. py:data:: KDP_ATTENUATION_COEFFICIENTS

   以波段为键的字典。``gamma`` 和 ``beta`` 为比差分相位法的衰减和差分衰减系数（dB/°）。见 :doc:`qc_interp`。

.. py:currentmodule:: pycwr.retrieve.HID

.. py:data:: DEFAULT_WEIGHTS

   水凝物分类各输入参量的默认相对权重字典，权重无量纲。

.. py:currentmodule:: pycwr.retrieve.HID

.. py:data:: HYDROMETEOR_CLASS_MEANINGS

   类别的英文标识字符串。按空格分隔后依次对应 1–10 类，参见 :doc:`retrieve`。

.. py:currentmodule:: pycwr.core.RadarProduct

.. py:data:: PRODUCT_REFERENCE_NOTES

   按 ``VIL``、``ET`` 和 ``MOSAIC`` 分类的参考文献列表字典。适用条件见 :doc:`grid` 和 :doc:`network`。

.. py:currentmodule:: pycwr.draw.SingleRadarPlotMap

.. py:data:: DEFAULT_MAP_CRS

   旧版地图绘图使用的 Cartopy ``PlateCarree`` 坐标系。数据坐标系和显示投影的区别见 :doc:`display`。

.. py:currentmodule:: pycwr.configure.location_config

.. py:data:: CN_shp_info

   延迟加载的省界读取对象。访问效果与 ``get_cn_shp_info()`` 相同。

使用 :doc:`../quickstart` 的 ZG170 文件。:download:`tables.py </examples/api/tables.py>`

.. literalinclude:: /examples/api/tables.py
   :language: python
