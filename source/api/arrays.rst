从观测数组绘图
========================

.. py:currentmodule:: pycwr.draw.RadarPlot

只有二维观测数组时可直接指定距离库坐标。以下方法不用 ``PRD``，也无法自动恢复缺测原因。数组按（径向，距离库）排列，缺测用 NaN 或掩码表示。

两种坐标输入
------------------------

.. py:function:: plot_xy(ax, x, y, data, cmap=None, bounds=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, extent_km=None, labels=None, reference_options=None, **kwargs)

   在 Matplotlib 坐标轴 ``ax`` 绘制站心网格。``x``、``y`` 为东向和北向位置（m），可给出与 ``data`` 同形的中心坐标。返回 ``QuadMesh``，图上坐标单位为 km。

.. py:function:: plot_az_ranges(ax, _range, azimuth, elevation, data, cmap=None, bounds=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, extent_km=None, labels=None, reference_options=None, **kwargs)

   传入一维斜距（m）、方位角和仰角（°）。先计算库边界再调用 ``plot_xy``。返回网格对象。需要显式指定站高或等效地球半径时，用 :doc:`coordinates` 先算出平面位置。

.. py:function:: add_rings(ax, rings, color='#5B5B5B', linestyle='-', linewidth=0.6, **kwargs)

   在现有坐标轴上添加距离圈和方位线，返回原坐标轴。半径序列 ``rings`` 单位为 km，线宽以磅计，``kwargs`` 传给 ``ax.plot``。

色标参数
   对有名称的 DataArray 按字段着色。普通数组请显式传 ``field_name="V"`` 等字段名，否则默认按雷达反射率因子着色。``cmap`` 和 ``bounds`` 可指定色图和递增边界。``cbar``、``orientation``、``cbar_ticks``、``cbar_ticklabels``、``clabel`` 和 ``extent_km`` 见 :doc:`display`。

距离圈与色标配置
------------------------

.. py:class:: CartesianReferenceOptions(visible=True, ring_spacing_km=None, ring_color='#6A6A6A', ring_linewidth=0.6, ring_linestyle='-', spoke_count=12, spoke_color='#6A6A6A', spoke_linewidth=0.6, spoke_linestyle='-')

   传给平面图的 ``reference_options``。 :download:`displays.py </examples/api/displays.py>` 以 ZG170 为例，演示如何隐藏 PPI 的距离圈和方位线。

.. py:attribute:: CartesianReferenceOptions.visible
                  CartesianReferenceOptions.ring_spacing_km
                  CartesianReferenceOptions.spoke_count

   绘制开关、距离圈间隔（正数，km，默认自动选取）和方位线条数（整数）。

.. py:attribute:: CartesianReferenceOptions.ring_color
                  CartesianReferenceOptions.ring_linewidth
                  CartesianReferenceOptions.ring_linestyle

   距离圈的颜色、线宽（磅）和线型，取 Matplotlib 线条属性。

.. py:attribute:: CartesianReferenceOptions.spoke_color
                  CartesianReferenceOptions.spoke_linewidth
                  CartesianReferenceOptions.spoke_linestyle

   方位线的颜色、线宽（磅）和线型。

.. py:class:: ColorbarOptions(visible=True, orientation='vertical', label=None, ticks=None, ticklabels=None, cax=None)

   保存色标设置。绘图函数通过各自的色标参数创建该记录。

.. py:attribute:: ColorbarOptions.visible
                  ColorbarOptions.orientation
                  ColorbarOptions.label
                  ColorbarOptions.cax

   显示开关、方向（``"vertical"`` 或 ``"horizontal"``）、标题和专用 Matplotlib 坐标轴。

.. py:attribute:: ColorbarOptions.ticks
                  ColorbarOptions.ticklabels

   刻度位置（物理量单位）与等长的文字序列。

.. py:class:: PlotStyle(cmap, value_range=None, bins=None, levels=None, norm=None, continuous=False, colorbar=ColorbarOptions(), gate_flags=None)

   绘图过程使用的样式记录。以上绘图函数用 ``cmap`` 等关键字配置，不接收名为 ``style`` 的记录参数。

.. py:attribute:: PlotStyle.cmap
                  PlotStyle.value_range
                  PlotStyle.bins
                  PlotStyle.levels
                  PlotStyle.norm

   色图、取值范围（上下限）、分档数、边界序列及 Matplotlib 归一化对象。

.. py:attribute:: PlotStyle.continuous
                  PlotStyle.colorbar
                  PlotStyle.gate_flags

   连续着色开关、独立的 ``ColorbarOptions`` 实例和可选的距离库标志字典。

.. py:currentmodule:: pycwr.draw.colormap.cm

.. py:function:: revcmap(data)

   将分段色图的通道字典反向，返回新字典。值为函数或由（位置，左值，右值）组成的序列。科学产品应保留规定的分档顺序。

示例
------------------------

用 :doc:`../quickstart` 的 ZG170 原始观测绘制同一仰角，保存 ``coordinates.png``。末尾的单通道示例仅说明色图结构。

:download:`下载 plot_arrays.py </examples/api/plot_arrays.py>`

.. literalinclude:: /examples/api/plot_arrays.py
   :language: python
