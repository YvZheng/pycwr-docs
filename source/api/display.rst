在已有坐标轴上绘图
========================

.. py:currentmodule:: pycwr.draw

用 ``Graph`` 在站心坐标系中作图，用 ``GraphMap`` 绘制地理分布图。这两组方法复用传入的坐标轴。要自动创建图形并保存文件，见 :doc:`draw`。

共用参数
------------------------

``ax``、``sweep_num``、``field_name``、``range_mode``
   Matplotlib 坐标轴、从 0 起算的扫描层号、字段名和距离库模式。``None`` 沿用相应取数方法的选择，``"native"`` 和 ``"aligned"`` 的区别见 :doc:`prd`。

``cmap``、``min_max``、``cmap_bins``、``continuously``
   色图或名称、物理量上下限、分档数（整数）和连续着色开关。保留默认值时按字段选色标。``kwargs`` 可指定 :doc:`缺测颜色 <draw>` 和 Matplotlib 网格绘图参数。

``cbar``、``orientation``、``cbar_ticks``、``cbar_ticklabels``、``clabel``
   控制是否显示色标、方向（``"vertical"`` 或 ``"horizontal"``）、刻度数值序列、等长的文字序列和色标标题。

``extent_km``、``height_km``、``labels``、``title``
   平面图范围 (xmin, xmax, ymin, ymax) 和剖面海拔范围 (zmin, zmax) 均以 km 计。坐标轴标题取两个字符串，图题取字符串。``reference_options`` 为 :doc:`距离圈设置 <arrays>`。

站心坐标
------------------------

.. py:class:: Graph(NRadar)
              RadarDisplay(NRadar)

   传入一份 ``PRD``，返回绘图对象。``RadarDisplay`` 继承 ``Graph`` 的全部方法。

.. py:attribute:: Graph.Radar

   绘图使用的 ``PRD`` 引用。计算生成的产品会写入其 ``product``。

.. py:method:: Graph.plot_ppi(ax, sweep_num, field_name, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, extent_km=None, labels=None, reference_options=None, continuously=False, **kwargs)

   绘制指定仰角的 PPI，返回 Matplotlib ``QuadMesh``。缺测距离库沿用字段色标。

.. py:method:: Graph.plot_rhi(ax, sweep_num, field_name, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, height_km=None, labels=None, continuously=False, **kwargs)

   横坐标取水平距离，纵坐标取海拔高度，返回网格对象。这里的 ``sweep_num`` 是 :doc:`实测 RHI <../cases/rhi>` 的层号。从 PPI 体积扫描按方位角取剖面请用 :doc:`plot_rhi <draw>`。传入 PPI 时绘制单层并给出提示。 :download:`rhi.py </examples/cases/rhi.py>` 以 ARM SGP C-SAPR 实测资料比较两种绘图入口。

.. py:method:: Graph.plot_vcs(ax, start_xy, end_xy, field_name, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, height_km=(0, 18), labels=None, continuously=False, point_units='km', *, interpolation='linear', sample_spacing=None, **kwargs)

   在两个（东，北）端点之间提取垂直剖面并返回网格对象。``point_units`` 为 ``"km"`` 或 ``"m"``。``sample_spacing`` 为正数，单位 m。连续量线性插值，类别取最近邻。

.. py:method:: Graph.plot_crf(ax, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title='Composite Reflectivity', extent_km=None, labels=None, reference_options=None, continuously=False, **kwargs)
               Graph.plot_cappi(ax, level_height=3000, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, extent_km=None, labels=None, reference_options=None, continuously=False, **kwargs)

   由各仰角雷达反射率因子计算组合反射率或等高平面显示，返回网格对象。平面网格间距为 1 km，``level_height`` 是目标海拔高度（m）。``extent_km`` 只改变显示范围。

.. py:method:: Graph.add_rings(ax, rings, color='#5B5B5B', linestyle='-', linewidth=0.6, **kwargs)

   按递增半径序列（km）画距离圈和方位线。可设颜色、线型、线宽（磅）和其他线条参数，返回原坐标轴。

.. py:method:: Graph.add_lines(ax, start_xy, end_xy, color='red', marker='x', markersize=12, **kwargs)

   用两组（东，北）坐标（km）画剖面线。``marker`` 和 ``markersize`` 指定端点符号及其大小（磅）。返回 ``Line2D`` 列表。

风廓线与局地风场
------------------------

.. py:method:: Graph.plot_wind_profile(ax, profile=None, sweeps=None, field_name=None, range_mode='aligned', title=None, color='C0', marker='o', linewidth=1.5, show_barbs=True, barb_color='0.2', annotate_samples=True, *, cbar=True, **kwargs)

   ``profile`` 为 ``retrieve_vwp`` 返回的 Dataset。省略时将扫描层号序列 ``sweeps``、速度字段和额外反演参数传给该方法。``color``、``marker`` 和 ``linewidth`` 控制风速曲线。``annotate_samples`` 标注样本数，``show_barbs`` 和 ``barb_color`` 控制风羽。返回 ``Barbs`` 或关闭风羽时的 ``Line2D``。

.. py:method:: Graph.plot_vvp(ax, sweep, retrieval=None, field_name=None, range_mode='aligned', title=None, background='speed', background_field=None, background_alpha=0.8, background_cmap=None, background_min_max=None, background_cmap_bins=None, cbar=True, quiver_color='black', quiver_scale=None, extent_km=None, **kwargs)

   ``retrieval`` 取 ``retrieve_vvp`` 的 Dataset，省略时按 ``sweep`` 层号反演。背景可用风速（``"speed"``）或关闭（``None``）。传入现有雷达的 ``background_field`` 优先，可设透明度（0–1）、色图、上下限及分档数。``quiver_color``、``quiver_scale`` 设置箭头颜色和比例，返回 ``Quiver``。风分量为 m/s，见 :doc:`wind`。若要在已有反演结果上叠加雷达场，传入 ``sweep=None`` 可按结果属性选层。

地图与投影
------------------------

.. py:class:: GraphMap(NRadar, transform)
              RadarMapDisplay(NRadar, transform)

   传入 ``PRD`` 和数据坐标系（通常为 Cartopy ``PlateCarree()``）。``RadarMapDisplay`` 继承 ``GraphMap`` 的全部方法。地图范围用 ``extent=(west, east, south, north)``，单位度。保留旧拼写 ``extend``，两者不能同时传入。

.. py:attribute:: GraphMap.Radar
                  GraphMap.transform

   输入体积扫描和数据坐标系对象。

.. py:method:: GraphMap.plot_ppi_map(ax, sweep_num, field_name, range_mode=None, extend=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, continuously=False, map_options=None, *, extent=None, **kwargs)

   在 Cartopy ``GeoAxes`` 上绘制指定仰角的 PPI，返回该坐标轴。``extent`` 按西、东、南、北边界传入经纬度（°）。

.. py:method:: GraphMap.plot_crf_map(ax, range_mode=None, extend=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title='Composite Reflectivity', continuously=False, map_options=None, *, extent=None, **kwargs)
               GraphMap.plot_cappi_map(ax, level_height, range_mode=None, extend=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, continuously=False, map_options=None, *, extent=None, **kwargs)

   在 ``extent`` 指定的经纬度范围内按 0.01° 间距生成组合反射率或 CAPPI，返回地理坐标轴。目标海拔高度 ``level_height`` 用 m。

.. py:method:: GraphMap.plot_vcs_map(ax, start_lonlat, end_lonlat, field_name, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, height_km=(0, 18), labels=None, continuously=False, *, interpolation='linear', sample_spacing=None, **kwargs)

   输入（经度，纬度）端点对（°），在普通坐标轴上画剖面，返回网格对象。``sample_spacing`` 在投影后的站心平面上量取，单位 m。

.. py:method:: GraphMap.add_lines_map(ax, start_lonlat, end_lonlat, color='red', marker='x', **kwargs)

   在地图上连接两组经纬度端点（°），返回线条列表。颜色、端点和其他线条参数同 ``ax.plot``。

.. py:class:: MapOptions(data_crs=None, feature_scale='50m', tick_step_degrees=None, add_ocean=True, add_land=True, add_lakes=True, add_rivers=True, add_province_outline=True, province_linewidth=0.5, province_alpha=0.8, province_color=None)

   传给地图方法的 ``map_options``。首次加载自然地理要素可能需要联网。

.. py:attribute:: MapOptions.data_crs
                  MapOptions.feature_scale
                  MapOptions.tick_step_degrees

   数据坐标系、Natural Earth 比例尺（如 ``"50m"``）及经纬度刻度间隔（°，浮点数）。

.. py:attribute:: MapOptions.add_ocean
                  MapOptions.add_land
                  MapOptions.add_lakes
                  MapOptions.add_rivers
                  MapOptions.add_province_outline

   分别控制海洋、陆地、湖泊、河流和省界的显示，取布尔值。

.. py:attribute:: MapOptions.province_linewidth
                  MapOptions.province_alpha
                  MapOptions.province_color

   省界线宽（磅）、不透明度（0–1）和 Matplotlib 颜色。

同一体积扫描的三组图
------------------------

使用 :doc:`快速入门 <../quickstart>` 的 ZG170 资料及完整依赖。生成单站产品、风场和经纬度图。实测 RHI 的坐标轴用法见 :doc:`../cases/rhi`。

:download:`下载 displays.py </examples/api/displays.py>`

.. literalinclude:: /examples/api/displays.py
   :language: python
