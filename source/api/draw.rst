绘图
========================

.. raw:: html

   <span id="api"></span>

.. py:currentmodule:: pycwr.draw

传入 :doc:`PRD 体积扫描 <prd>`，按字段和扫描层作图。下列函数均返回 ``EasyPlotResult``。已有多幅子图时可直接使用 :doc:`display`。

.. py:function:: plot(radar, kind='ppi', field='dBZ', sweep=None, show=False, save=None, **kwargs)

   ``kind`` 取 ``"ppi"``、``"ppi_map"``、``"rhi"``、``"section"``、``"section_lonlat"``、``"vvp"`` 或 ``"wind_profile"``。无效名称触发 ``ValueError``。``kwargs`` 转给同名的 ``plot_*`` 函数。省略 ``sweep`` 时，PPI 和新反演的 VVP 取第 0 层。沿给定方位或两点间的剖面跨越多个扫描层。

``field`` 与 ``sweep``
   字段名（字符串）与从 0 起算的扫描层下标（整数）。剖面不使用 ``sweep``，风场接口用 ``field`` 或 ``field_name`` 选径向速度。

``ax``、``figsize`` 与 ``title``
   复用 Matplotlib 坐标轴，或按宽、高（英寸）新建图形。标题为字符串。省略时由资料生成。传 ``title=""`` 可留空。

``save``、``transparent`` 与 ``show``
   提供文件路径时按 150 dpi 保存，自动创建父目录。``transparent=True`` 使保存的图形背景透明。距离库的颜色另设。``show=True`` 在保存后显示图形。

平面位置显示
------------------------

.. py:function:: plot_ppi(radar, field='dBZ', sweep=0, ax=None, figsize=(8, 8), show=False, save=None, title=None, *, transparent=None, **kwargs)

   以雷达为原点，横轴向东、纵轴向北，单位 km。站点海拔须已知。用 ``extent_km=(xmin, xmax, ymin, ymax)`` 裁剪视野，``range_mode="native"`` 保留原生距离库。

.. py:function:: plot_ppi_map(radar, field='dBZ', sweep=0, ax=None, figsize=(8, 8), projection=None, data_crs=None, show=False, save=None, title=None, *, transparent=None, extent=None, **kwargs)

   须有站址经纬度。``projection`` 是新建 Cartopy 坐标轴的投影，``data_crs`` 是输入坐标系，两者默认均为 Plate Carrée。传入 ``map_options`` 时在选项中指定数据坐标系。见 :doc:`../cases/geometry`。``extent=(west, east, south, north)`` 以度为单位。旧参数 ``extend`` 仍可用，两者同时指定会触发 ``ValueError``。若 ``MapOptions.data_crs`` 非空，优先采用它，否则使用 ``data_crs``，不会改写传入的选项。

垂直剖面
------------------------

.. py:function:: plot_rhi(radar, azimuth=None, field='dBZ', ax=None, figsize=(10, 5), show=False, save=None, title=None, range_mode=None, *, transparent=None, **kwargs)

   从 PPI 体积扫描提取沿给定方位角（°）的剖面。对 :doc:`实测 RHI <../cases/rhi>` 可省略方位角。``range_mode`` 选择原生或对齐的距离库，``height_km`` 限制海拔高度范围。在 PPI 体扫中省略方位角会触发 ``ValueError``。若实际绘制的是替代字段，程序会警告并按该字段设置色标。

.. py:function:: plot_section(radar, start=(-50.0, 0.0), end=(50.0, 0.0), field='dBZ', ax=None, figsize=(10, 5), show=False, save=None, title=None, point_units='km', *, transparent=None, interpolation='linear', sample_spacing=None, **kwargs)

   ``start`` 和 ``end`` 是相对雷达的东、北坐标对。``point_units`` 取 ``"km"`` 或 ``"m"``。横轴表示距起点的距离。

.. py:function:: plot_section_lonlat(radar, start_lonlat, end_lonlat, field='dBZ', ax=None, figsize=(10, 5), show=False, save=None, title=None, *, transparent=None, interpolation='linear', sample_spacing=None, **kwargs)

   起终点各为（经度，纬度），单位度。先投影到站心平面再取剖面。两种端点接口均用普通 Matplotlib 坐标轴。两种剖面均将 ``sample_spacing`` 和 ``interpolation`` 传给取数方法。

沿线采样间距 ``sample_spacing`` 以 m 计，须为正数。省略时取首层所选字段前两个库中心的距离。采样线包含两端，实际间隔可能略小。连续量只支持 ``interpolation="linear"``。类别、标志和逻辑掩码取最近邻，避免出现不存在的类别。

风场与色标
------------------------

.. py:function:: plot_vvp(radar_or_retrieval, sweep=None, ax=None, figsize=(8, 8), show=False, save=None, title=None, *, transparent=None, field=None, **kwargs)

   传入 ``PRD`` 或 :doc:`局地 VVP 反演 <wind>` 的 Dataset。箭头表示水平风分量（m/s），位置为站心坐标（km）。已有结果时不重新反演。若需叠加雷达背景，传 ``plot_vvp(radar, retrieval=result, background_field="dBZ")``。默认从 ``result.attrs["sweep"]`` 取背景层。显式指定不同层、或省略层号且无法确定原层时会提示。后者使用第 0 层。用 ``max_range_km`` 限制背景范围。

.. py:function:: plot_wind_profile(radar_or_profile, ax=None, figsize=(6, 8), show=False, save=None, title=None, *, transparent=None, field=None, **kwargs)

   传入 ``PRD`` 或 ``retrieve_vwp`` 的 Dataset。绘制风速（m/s）随海拔高度（km）的变化，可设 ``show_barbs=False`` 关闭风羽。新反演可用 ``field="V"`` 或 ``field="Vc"`` 明确选择径向速度。两种风场函数都接受 ``velocity`` 和 ``corrected_velocity``，自定义径向速度用 ``field_name``。已有反演结果时不重新选取速度场。

.. py:function:: get_color_scale(field, *, reflectivity_mode='precipitation', missing_color='white', under_color='white', folded_color='#7c007c', velocity_mode='signed', hcl_mode='pycwr', units=None)

   按字段名或产品代码返回一套独立的 ``ColorScale``，未知字段触发 ``KeyError``。RGB 参照 QX/T 836—2026。径向速度、缺测和水凝物类别需注意以下约定。

``velocity_mode``
   默认 ``"signed"`` 沿用表 3 的颜色，按业务图对速度绝对值在 1、5、10、15、20、27 m/s 处分档。负值用绿至青，正值用红至黄。−1 至 +1 m/s 含两端均为灰色（224, 224, 224）。``"table"`` 按原表分档，遇到有效负值会报错。

``missing_color``、``under_color`` 与 ``folded_color``
   缺测和低于门限默认白色，可分别设为 ``"black"``、``"transparent"`` 或 Matplotlib 颜色。距离折叠默认为紫色。只有数值数组中的 NaN 时无法区分原因，需另给掩码。

``reflectivity_mode``、``hcl_mode`` 与 ``units``
   降水模式用 ``"precipitation"``，晴空模式用 ``"clear_air"``。HCL 的 ``"pycwr"`` 对应库内 1–10 类，``"table"`` 对应表 15 编号。回波顶高默认 km，切变默认 10⁻⁴ s⁻¹。数据为米或 s⁻¹ 时分别指定 ``units="m"`` 或 ``units="s^-1"``，改变的是分档数值。

.. py:class:: ColorScale(name, table_number, units, levels, colors, ticks, ticklabels, cmap, norm)

   不可重新赋值的记录，由 ``get_color_scale`` 构造。直接构造时须保证各分档与颜色一一对应。

.. py:attribute:: ColorScale.name
                  ColorScale.table_number
                  ColorScale.units

   色标名称（字符串）、标准表号（整数）与输入物理量单位（字符串）。

.. py:attribute:: ColorScale.levels
                  ColorScale.colors

   各档的值与颜色元组。带符号速度的 ``levels`` 是代表值，实际刻度见 ``ticks``。

.. py:attribute:: ColorScale.ticks
                  ColorScale.ticklabels
                  ColorScale.cmap
                  ColorScale.norm

   刻度值与文字元组，及须配套使用的 Matplotlib ``ListedColormap`` 与 ``BoundaryNorm``。

.. py:method:: ColorScale.rgba(values, *, below_threshold=None, range_folded=None, bytes=False)

   输入标量或数组。两个同形布尔掩码只作用于 NaN，同时标记时距离折叠优先。返回四元组或末维长度为 4 的数组，默认浮点 0–1，``bytes=True`` 时为 ``uint8``。

下例先检查色标边界，再映射 :doc:`快速入门 <../quickstart>` 中的 ZG170 径向速度，得到形状为 (363, 973, 4) 的数组。

:download:`下载 scales.py </examples/api/scales.py>`

.. literalinclude:: /examples/api/scales.py
   :language: python

返回对象和批量绘图
------------------------

.. py:class:: EasyPlotResult(fig, ax, artist)

   每次调用返回的绘图记录。可通过 ``fig.savefig`` 另存图片，批量绘图后用 ``plt.close(result.fig)`` 释放资源。

.. py:attribute:: EasyPlotResult.fig
                  EasyPlotResult.ax
                  EasyPlotResult.artist

   Matplotlib 图形、坐标轴和主绘图对象。平面图通常为 ``QuadMesh``，风场为箭头、风羽或折线。

.. py:class:: EasyRadarPlotter(radar)

   将一份 ``PRD`` 保存为 ``radar`` 属性，供多次绘图使用。

.. py:attribute:: EasyRadarPlotter.radar

   绘图所用的原始体积扫描对象。

.. py:method:: EasyRadarPlotter.ppi(**kwargs)
               EasyRadarPlotter.ppi_map(**kwargs)
               EasyRadarPlotter.rhi(**kwargs)

   分别调用 ``plot_ppi``、``plot_ppi_map`` 和 ``plot_rhi``，除 ``radar`` 外参数和返回值同上。

.. py:method:: EasyRadarPlotter.section(**kwargs)
               EasyRadarPlotter.section_lonlat(**kwargs)

   分别按站心坐标和经纬度指定端点，参数与返回值同对应剖面函数。

.. py:method:: EasyRadarPlotter.vvp(**kwargs)
               EasyRadarPlotter.wind_profile(**kwargs)
               EasyRadarPlotter.quicklook(**kwargs)

   依次对应 ``plot_vvp``、``plot_wind_profile``、``plot``，均接受上述关键字，返回 ``EasyPlotResult``。

在 ZG170 资料目录运行下例，保存 ``ppi.png`` 并逐图检查渲染。地图关闭在线底图。

:download:`下载 plots.py </examples/api/plots.py>`

.. literalinclude:: /examples/api/plots.py
   :language: python

:doc:`../draw` · :doc:`display` · :doc:`legacy` · :doc:`../gallery`
