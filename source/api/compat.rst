内置 Radar 对象
======================

.. py:currentmodule:: pycwr.core.PyartRadar

用 ``PRD.to_pyart_radar(use_external=False)`` 将一次体积扫描转换为 ``pycwr.core.PyartRadar.Radar``。此类按 CF/Radial 的变量组织方式保存天线坐标和观测量，常用于按层提取二维数组。若下游函数要求安装的 Py-ART 提供的 ``Radar`` 类型，见 :doc:`exchange`。

以下示例均使用 :doc:`快速入门 <../quickstart>` 的 ZG170 文件。所有扫描层共用一条距离轴。保留不同物理量的原生距离库时，直接使用 :doc:`prd`。

按层提取观测
---------------

``sweep`` 为从 0 开始的整数层号，越界时抛出 ``IndexError``。``field_name`` 为 ``fields`` 中的字符串键。例如 ``dBZ`` 经转换后对应 ``reflectivity``，单位为 dBZ。下文用 ``n`` 表示当前层径向数，``m`` 表示每条径向的距离库数。

.. py:method:: Radar.check_field_exists(field_name)

   检查 ``field_name``。存在时返回 ``None``，否则抛出 ``KeyError``。

.. py:method:: Radar.get_start(sweep)
               Radar.get_end(sweep)
               Radar.get_start_end(sweep)

   返回首径向索引、末径向索引，或两者组成的元组。索引相对于整次体扫，从零开始，包含末项。

.. py:method:: Radar.get_slice(sweep)

   返回 ``slice(first, last + 1)``，用于切取逐径向数组。

.. py:method:: Radar.get_field(sweep, field_name, copy=False)

   返回形状为 ``(n, m)`` 的观测数组。PRD 导出时缺测以掩码表示。``copy=False`` 尽可能返回原数组的视图，若要改动数据，应指定 ``copy=True``。

.. py:method:: Radar.get_azimuth(sweep, copy=False)
               Radar.get_elevation(sweep, copy=False)

   返回长度为 ``n`` 的方位角或仰角数组（°）。``copy`` 与 ``get_field`` 含义相同。

.. py:method:: Radar.get_nyquist_vel(sweep, check_uniform=True)

   返回本层首条径向的奈奎斯特速度（浮点数，m/s）。默认核对全层，一层中出现不同值时抛出异常。``check_uniform=False`` 跳过核对。无此仪器参数时抛出 ``LookupError``。

.. py:method:: Radar.iter_start()
               Radar.iter_end()
               Radar.iter_start_end()
               Radar.iter_slice()

   返回逐层迭代器，依次产生首索引、末索引、索引对或切片对象，边界规则同上。

.. py:method:: Radar.iter_field(field_name)
               Radar.iter_azimuth()
               Radar.iter_elevation()

   返回逐层迭代器，产生给定字段的二维数组或角度的一维数组。迭代结果与全卷数组共享数据。

.. py:method:: Radar.info(level='standard', out=sys.stdout)

   以文本形式向 ``out`` 写入对象摘要，返回 ``None``。``out`` 默认为标准输出，也可用可写文本流。``level`` 可选 ``"compact"``、``"standard"``、``"full"`` 或其首字母。

:download:`下载 compat.py </examples/api/compat.py>`

.. literalinclude:: /examples/api/compat.py
   :language: python

ZG170 有 5 个扫描层、1815 条径向和 973 个距离库。首层索引为 0–362，奈奎斯特速度约为 31.59 m/s。脚本同时核对缺测位置和未缺测的雷达反射率因子。

距离库坐标
---------------

默认采用 4/3 地球半径近似。``filter_transitions=True`` 时，仅保留 ``antenna_transition`` 为 0 的径向。缺少此标志时保留全部径向。过滤坐标后应对观测数组应用相同的筛选条件。

.. py:method:: Radar.get_gate_x_y_z(sweep, edges=False, filter_transitions=False)

   仅计算所选扫描层，依次返回东、北、相对雷达高度三个二维数组（m）。默认取库中心。``edges=True`` 插值并外推边界，长度大于 1 的维度各增加 1。

.. py:method:: Radar.get_gate_lat_lon_alt(sweep, reset_gate_coords=False, filter_transitions=False)

   依次返回纬度（°）、经度（°）、海拔高度（m）的库中心二维数组。首次访问可触发整次体扫计算。``reset_gate_coords=True`` 重置经纬度和海拔缓存，保留站心直角坐标缓存。

.. py:attribute:: Radar.gate_x
                  Radar.gate_y
                  Radar.gate_z

   按需计算的变量字典。``data`` 为全卷二维数组，分别是相对于雷达的东向距离、北向距离和高度（m）。

.. py:attribute:: Radar.projection

   投影参数字典，默认 ``"pyart_aeqd"`` 为方位等距投影。``_include_lon_0_lat_0=True`` 时取首个站点经纬度作为投影中心。

.. py:attribute:: Radar.gate_latitude
                  Radar.gate_longitude
                  Radar.gate_altitude

   逐库纬度、经度（°）与海拔高度（m）字典。固定站的海拔高度为雷达海拔加 ``gate_z``。雷达高度数组不能广播到逐库坐标时，程序改用其均值，移动平台需单独核查。

.. py:method:: Radar.init_gate_x_y_z()
               Radar.init_gate_longitude_latitude()
               Radar.init_gate_altitude()

   分别重置站心直角坐标、经纬度和海拔高度的延迟计算字典，返回 ``None``。修改距离或角度后按上述顺序依次调用，避免复用旧坐标。

.. py:method:: Radar.init_rays_per_sweep()

   重置逐层径向数的计算，返回 ``None``。修改各层起止索引后调用。

:download:`下载 compat_coords.py </examples/api/compat_coords.py>`

.. literalinclude:: /examples/api/compat_coords.py
   :language: python

首层库中心坐标形状为 ``(363, 973)``，边界坐标为 ``(364, 974)``。几何假设与坐标约定见 :doc:`coordinates`。

选层与添加字段
---------------

.. py:method:: Radar.extract_sweeps(sweeps)

   ``sweeps`` 为非空一维整数层号序列。按给定顺序复制观测，返回新的 Radar，保留原 ``sweep_number``，重新计算首末径向索引。投影恢复默认值。无效层号引发 ``ValueError``。

.. py:method:: Radar.add_field(field_name, dic, replace_existing=False)

   按名称添加字段字典 ``dic``，其 ``data`` 必须为 ``(nrays, ngates)`` 数组。缺少 ``data`` 抛出 ``KeyError``。形状不符或默认禁止同名覆盖时抛出 ``ValueError``。``replace_existing=True`` 允许替换。原位更新，返回 ``None``。

.. py:method:: Radar.add_field_like(existing_field_name, field_name, data, replace_existing=False)

   沿用 ``existing_field_name`` 指定字段的元数据，使用给定 ``data`` 添加新字段。源字段不存在时抛出 ``ValueError``。形状、覆盖与返回规则同上。两种添加方法都不复制观测数组。

:download:`下载 compat_construct.py </examples/api/compat_construct.py>`

.. literalinclude:: /examples/api/compat_construct.py
   :language: python

取第 1、3 层后，``sweep_number`` 保留 ``[1, 3]``，但新对象内按 ``0`` 和 ``1`` 访问这两层。

构造参数与属性
---------------

.. py:class:: Radar(time, _range, fields, metadata, scan_type, latitude, longitude, altitude, sweep_number, sweep_mode, fixed_angle, sweep_start_ray_index, sweep_end_ray_index, azimuth, elevation, altitude_agl=None, target_scan_rate=None, rays_are_indexed=None, ray_angle_res=None, scan_rate=None, antenna_transition=None, instrument_parameters=None, radar_calibration=None, rotation=None, tilt=None, roll=None, drift=None, heading=None, pitch=None, georefs_applied=None)

   直接构造时，除 ``_range`` 写入 ``range`` 外，输入参数名与下列属性名相同。变量字典在 ``data`` 键下保存数组，``units`` 等键保存元数据。构造函数保留输入引用。可选参数省略时为 ``None``。

.. py:attribute:: Radar.nrays
                  Radar.ngates
                  Radar.nsweeps

   根据时间、距离和层编号数组长度得到的整数，分别为全卷径向数、每条径向的库数、扫描层数。

.. py:attribute:: Radar.time
                  Radar.range

   逐径向时间和逐库中心斜距（m）字典。时间单位含参考时刻，未给出 ``calendar`` 时填入 ``"gregorian"``。

.. py:attribute:: Radar.fields
                  Radar.metadata
                  Radar.scan_type

   字段名到变量字典的映射、全卷元数据字典、扫描方式字符串。每个字段的形状为 ``(nrays, ngates)``。扫描方式可为 ``"ppi"``、``"rhi"``、``"sector"`` 或 ``"other"``。

.. py:attribute:: Radar.latitude
                  Radar.longitude
                  Radar.altitude
                  Radar.altitude_agl

   雷达纬度、经度（°）、海拔和可选的距地高度（m）。固定站各用一个元素的数组。

.. py:attribute:: Radar.sweep_number
                  Radar.sweep_mode
                  Radar.fixed_angle

   长度为 ``nsweeps`` 的层编号、扫描方式、固定角数组所在的变量字典。固定角为 PPI 仰角或 RHI 方位角（°）。

.. py:attribute:: Radar.sweep_start_ray_index
                  Radar.sweep_end_ray_index
                  Radar.rays_per_sweep

   逐层首、末径向索引及按需计算的径向数。径向数等于末索引减首索引再加 1。

.. py:attribute:: Radar.azimuth
                  Radar.elevation

   逐径向方位角（从正北顺时针）与仰角（相对于水平面），单位为度。

.. py:attribute:: Radar.rays_are_indexed
                  Radar.ray_angle_res

   可选的逐层规则角度网格标志和角分辨率（°）。

.. py:attribute:: Radar.target_scan_rate
                  Radar.scan_rate
                  Radar.antenna_transition

   可选的逐层目标扫描角速度、逐径向实际扫描角速度（°/s）及天线过渡标志（1 为过渡径向，0 为正常观测）。

.. py:attribute:: Radar.instrument_parameters
                  Radar.radar_calibration

   可选的仪器参数和标定参数字典。PRD 导出的频率以 Hz 表示，逐径向奈奎斯特速度和最大不模糊距离的单位分别为 m/s 和 m。

.. py:attribute:: Radar.rotation
                  Radar.tilt
                  Radar.roll
                  Radar.drift
                  Radar.heading
                  Radar.pitch
                  Radar.georefs_applied

   移动平台的可选逐径向变量，依次为天线旋转角、倾角、平台横滚角、偏流角、航向角、俯仰角（°）及是否已作地理定位订正的标志。提供这些值不会自动订正天线角。

:doc:`exchange` · :doc:`config` · :doc:`prd`
