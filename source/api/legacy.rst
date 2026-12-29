早期绘图接口
========================

已有脚本可继续使用以下三个模块。新示例统一使用 :doc:`draw` 和 :doc:`display`。下列方法仍保留原拼写，均未声明弃用。

参数与返回值
------------------------

绘图对象
   构造时传入 ``radar`` 或旧关键字 ``NuistRadar``，类型为 ``PRD``。``sweep`` 是从 0 起算的扫描层号，``field_name`` 是字段名，``range_mode`` 选择原生或对齐的距离库。

坐标与返回值
   ``fig`` 是 Matplotlib 图形，``ax`` 为主坐标轴，``cx`` 或 ``cax`` 为色标轴。绘图方法返回网格对象，可用 ``mesh.axes.figure`` 取得图形。``radar_data`` 是（径向，距离库）数组，NaN 表示缺测。

色标与标注
   ``normvar`` 为物理量上下限，``cmap`` 为色图或名称，``cmap_bins`` 为分档数，``continuously`` 选择连续着色。``orient`` 或 ``colorbar_orientation`` 为 ``"horizontal"`` 或 ``"vertical"``。刻度位置 ``colorbar_ticks`` 与文字 ``colorbar_ticklabels`` 等长。
   ``title`` 和 ``clabel`` 分别为图题和色标标题，``axis_labels`` 或 ``label`` 为横纵轴标题对。额外关键字可指定 :doc:`缺测颜色 <draw>` 及 Matplotlib 网格样式。

.. py:currentmodule:: pycwr.draw.SingleRadarPlot

站心 PPI
------------------------

.. py:class:: RadarGraph(radar=None, **legacy_kwargs)

   建立单站 PPI 绘图对象。

.. py:attribute:: RadarGraph.NRadar

   输入的 ``PRD`` 引用。

.. py:method:: RadarGraph.plot(sweep, field_name, range_mode=None, normvar=None, title=None, clabel=None, dark=False, continuously=False, extent_km=None, axis_labels=None, colorbar_orientation='vertical', colorbar_ticks=None, colorbar_ticklabels=None, reference_options=None, cmap=None, cmap_bins=None, **kwargs)
               RadarGraph.GUI_plot(NRadar, fig, ax, cx, sweep, field_name, range_mode=None, normvar=None, title=None, clabel=None, continuously=False, extent_km=None, axis_labels=None, colorbar_orientation='vertical', colorbar_ticks=None, colorbar_ticklabels=None, reference_options=None, cmap=None, cmap_bins=None, **kwargs)

   前者新建图形，``dark=True`` 使用深色背景。后者接收 ``NRadar`` 和现有画布。``extent_km`` 是 (xmin, xmax, ymin, ymax)，单位 km。``reference_options`` 见 :doc:`arrays`。

.. py:method:: RadarGraph.simple_plot_ppi(radar_data, _range=None, azimuth=None, elevation=None, normvar=None, cmap=None, max_range=None, title=None, cmap_bins=16, orient='vertical', label=None, clabel=None, dark=False, continuously=False, altitude_m=0.0, effective_earth_radius=None, reference_options=None, **kwargs)

   从带坐标的 DataArray 或斜距（m）、方位角与仰角（°）生成平面图。``altitude_m`` 与 ``effective_earth_radius`` 均用 m。``max_range`` 要求四个边界值，顺序和单位同 ``extent_km``。

.. py:method:: RadarGraph.simple_plot_ppi_xy(x, y, radar_data, normvar=None, cmap=None, max_range=None, title=None, cmap_bins=16, orient='vertical', label=None, clabel=None, dark=False, continuously=False, reference_options=None, **kwargs)
               RadarGraph.plot_ppi(fig, ax, cx, x, y, radar_data, max_range=None, title=None, normvar=None, cmap=None, cmap_bins=16, orient='vertical', label=None, clabel=None, continuously=False, reference_options=None, **kwargs)

   ``x``、``y`` 为二维东向、北向位置（m）。前者新建画布，后者使用已有画布。

.. py:currentmodule:: pycwr.draw.SingleRadarPlotMap

经纬度 PPI
------------------------

.. py:class:: RadarGraphMap(radar=None, **legacy_kwargs)

   建立带地理投影的绘图对象。

.. py:attribute:: RadarGraphMap.NRadar

   输入的 ``PRD`` 引用。

.. py:function:: ax_projection(map_options)

   从 ``MapOptions`` 取 ``data_crs``，未指定时返回 ``DEFAULT_MAP_CRS``，安装 Cartopy 时为 Plate Carrée。

.. py:method:: RadarGraphMap.plot(sweep, field_name, range_mode=None, normvar=None, title=None, clabel=None, continuously=False, extent=None, data_crs=None, map_options=None, colorbar_orientation='vertical', colorbar_ticks=None, colorbar_ticklabels=None, cmap=None, cmap_bins=None, **kwargs)
               RadarGraphMap.GUI_plot(NRadar, fig, ax, cax, sweep, field_name, range_mode=None, normvar=None, title=None, clabel=None, continuously=False, extent=None, data_crs=None, map_options=None, colorbar_orientation='vertical', colorbar_ticks=None, colorbar_ticklabels=None, cmap=None, cmap_bins=None, **kwargs)

   按层号绘制地图或在现有地理坐标轴上绘图。``extent`` 按西、东、南、北边界给出度数。``data_crs`` 是数据坐标系，``map_options`` 见 :doc:`display`。

.. py:method:: RadarGraphMap.simple_plot_ppi_map(radar_data, _range=None, azimuth=None, elevation=None, main_piont=None, title=None, normvar=None, cmap=None, cmap_bins=16, extend=None, projection=DEFAULT_MAP_CRS, orient='vertical', clabel=None, continuously=False, main_point=None, altitude_m=0.0, effective_earth_radius=None, map_options=None, **kwargs)

   极坐标参数同 ``RadarGraph.simple_plot_ppi``。优先使用原数组的经纬度，否则用站址 ``main_point=(lon, lat)`` （°）计算。兼容旧拼写 ``main_piont``。``extend`` 给出地图范围，``projection`` 给出默认坐标系。

.. py:method:: RadarGraphMap.simple_plot_ppi_xy_map(x, y, radar_data, main_piont, title=None, normvar=None, cmap=None, cmap_bins=16, extend=None, projection=DEFAULT_MAP_CRS, orient='vertical', clabel=None, continuously=False, map_options=None, **kwargs)
               RadarGraphMap.plot_ppi_map(fig, ax, cx, lon, lat, radar_data, title=None, normvar=None, cmap=None, cmap_bins=16, extend=None, projection=DEFAULT_MAP_CRS, orient='vertical', clabel=None, continuously=False, map_options=None, **kwargs)

   前者传入东、北位置（m）和站址（必填参数名为 ``main_piont``）。后者把经纬度网格（°）直接绘制在已有地图上。

.. py:currentmodule:: pycwr.draw.VerticalSectionPlot

垂直剖面
------------------------

.. py:class:: VerticalSection(radar=None, **legacy_kwargs)

   建立剖面绘图对象。``height`` 指定海拔上下限（km）。

.. py:attribute:: VerticalSection.NRadar

   用于取剖面的 ``PRD``。

.. py:method:: VerticalSection.RHI(azimuth, field_name, range_mode=None, height=(0, 18), title=None, clabel=None, continuously=False, normvar=None, cmap=None, cmap_bins=None, colorbar_orientation='horizontal', colorbar_ticks=None, colorbar_ticklabels=None, axis_labels=None, **kwargs)

   沿给定方位角（°）提取剖面，详见 :doc:`prd` 的 ``extract_rhi``。

.. py:method:: VerticalSection.section(start_point, end_point, field_name, range_mode=None, height=(0, 18), title=None, clabel=None, continuously=False, normvar=None, cmap=None, cmap_bins=None, colorbar_orientation='horizontal', colorbar_ticks=None, colorbar_ticklabels=None, axis_labels=None, point_units='km', **kwargs)
               VerticalSection.GUI_section(fig, ax, cax, NRadar, start_point, end_point, field_name, range_mode=None, title=None, clabel=None, continuously=False, colorbar_orientation='horizontal', colorbar_ticks=None, colorbar_ticklabels=None, normvar=None, cmap=None, cmap_bins=None, height=(0, 18), label=None, **kwargs)

   传入（东，北）端点对。``section`` 的 ``point_units`` 默认 km，也可传 ``"m"``。``GUI_section`` 接收已有坐标轴，**端点固定用米**。

.. py:method:: VerticalSection.section_map(start_lonlat, end_lonlat, field_name, range_mode=None, height=(0, 18), title=None, orient='horizontal', label=None, clabel=None, continuously=False, normvar=None, cmap=None, cmap_bins=None, colorbar_ticks=None, colorbar_ticklabels=None, **kwargs)
               VerticalSection.GUI_section_map(fig, ax, cax, NRadar, start_lonlat, end_lonlat, field_name, range_mode=None, title=None, clabel=None, continuously=False, colorbar_ticks=None, colorbar_ticklabels=None, normvar=None, cmap=None, cmap_bins=None, height=(0, 18), label=None, orient='horizontal', **kwargs)
               VerticalSection.SectionPlot_VCS_map(fig, ax, cx, start_lonlat, end_lonlat, field_name, NRadar, range_mode=None, height=(0, 18), title=None, normvar=None, cmap=None, cmap_bins=None, orient='horizontal', label=None, clabel=None, continuously=False, **kwargs)

   端点按（经度，纬度）传入，单位度。后两种调用绘制在已有坐标轴上，``NRadar`` 参数位置不同。

.. py:method:: VerticalSection.SectionPlot_VCS(fig, ax, cx, mesh_xy, mesh_z, field_data, height=(0, 18), title=None, normvar=None, cmap=None, cmap_bins=16, orient='horizontal', label=None, clabel=None, continuously=False, **kwargs)

   可将 ``extract_section`` 返回的 Dataset 作为 ``mesh_xy``，字段名作为 ``mesh_z``，``field_data`` 传 ``None``。也可分别提供距离和高度网格（m）及观测数组。

.. py:method:: VerticalSection.get_points_from_ranges(start_points, end_points, distance_from_start)

   起终点和距起点距离须用同一长度单位。按线性比例返回沿线位置 (x, y)。

验证同一条剖面
------------------------

下例用 :doc:`快速入门 <../quickstart>` 的 ZG170 资料和完整依赖逐幅渲染。站心剖面从向西 20 km 到向东 20 km，中点为雷达位置 (0, 0)。

:download:`下载 legacy.py </examples/api/legacy.py>`

.. literalinclude:: /examples/api/legacy.py
   :language: python
