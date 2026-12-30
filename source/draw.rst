绘制雷达图
==============

看某个仰角的回波分布，可绘制平面位置显示图（PPI）。看回波随高度的变化，可用固定方位的俯仰扫描绘制距离–高度显示图（RHI）。如果只有体扫资料，也可从多个仰角的 PPI 重建垂直剖面，但各层的观测时刻不同。

在保存 :doc:`ZG170 基数据 <quickstart>` 的目录中启动 Python，依次运行下列代码。绘制地图还需要安装 Cartopy。

绘制首层反射率
--------------

.. code-block:: python

   from pycwr.draw import plot_ppi
   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   plot_ppi(radar, field="dBZ", sweep=0, save="ppi.png")

``sweep=0`` 选取首层。打开 ``ppi.png``，横轴向东、纵轴向北，单位均为 km。要在屏幕上直接查看图像，可传入 ``show=True``。

默认降水色标从 5 dBZ 开始。低于 5 dBZ 的有效回波也可能显示为白色，因此白色区域未必没有回波。要查看弱回波，可指定 ``reflectivity_mode="clear_air"``。

要指定 Matplotlib 坐标轴，可用 ``Graph`` 和 ``GraphMap``。下例选用内置色图 ``CN_ref``。

.. code-block:: python

   import matplotlib.pyplot as plt
   from pycwr.draw import Graph

   fig, ax = plt.subplots()
   Graph(radar).plot_ppi(ax, 0, "dBZ", cmap="CN_ref",
                         title="ZG170    29 Mar 2026    06:48 UTC    1.8°")
   fig.savefig("legacy.png")
   plt.close(fig)

速度、缺测和折叠
----------------

负径向速度表示散射体接近雷达，正径向速度表示散射体远离雷达。PyCWR 参考 QX/T 836—2026 表 3 的 RGB 值，按业务图中的正负速度区间分档。**−1 至 +1 m/s（含端点）显示为灰色**。判断速度是否模糊时，应查阅该层的奈奎斯特速度。色标的分档与这一速度无关。

缺测和信号低于门限默认显示为白色。文件保留距离折叠（RF）标志时，相应距离库默认显示为紫色。距离折叠与速度模糊的成因不同，见 :doc:`glossary`。

下面将缺测及低于门限的距离库改成黑色，并保留紫色的 RF 标记。

.. code-block:: python

   bg = "black"
   plot_ppi(radar, field="V", missing_color=bg, under_color=bg,
            save="velocity-black.png")

若要把 RF 也设为黑色，增加参数 ``folded_color=bg``。需要透明底图时，把 ``bg`` 改为 ``"transparent"``，保存图片时传入 ``transparent=True``。

地图与剖面
------------

.. raw:: html

   <span id="graph"></span>

绘制地图前，请先核对雷达站的经纬度。下例保留 PyCWR 自带的省界，关闭需要联网下载的地理图层。

.. code-block:: python

   from pycwr.draw import MapOptions, plot_ppi_map

   offline = MapOptions(add_land=False, add_ocean=False,
                        add_lakes=False, add_rivers=False)
   plot_ppi_map(radar, field="dBZ", map_options=offline, save="map.png")

下面用同一份体扫资料画两条剖面。第一条沿雷达以北 15 km 处自西向东延伸，从站西 50 km 到站东 25 km，显示海拔 0–5 km 的回波。第二条从雷达站向西北延伸（方位角 315°），即沿固定方位重建的伪 RHI。

.. code-block:: python

   from pycwr.draw import plot_rhi, plot_section

   stamp = "ZG170    29 Mar 2026    06:48–06:49 UTC"
   plot_section(radar, start=(-50, 15), end=(25, 15), field="dBZ",
                height_km=(0, 5),
                labels=("Distance from start (km)", "Altitude MSL (km)"),
                title=f"{stamp}    W to E", save="section.png")
   plot_rhi(radar, azimuth=315, field="dBZ",
            labels=("Ground distance (km)", "Altitude MSL (km)"),
            title=f"{stamp}    Pseudo-RHI 315°", save="pseudo-rhi.png")

``plot_section`` 的起止点依次填写相对雷达站的东向、北向距离，默认单位为 km。若坐标以 m 为单位，指定 ``point_units="m"``。按经纬度选取剖面时，使用 ``plot_section_lonlat``，将 ``start_lonlat`` 和 ``end_lonlat`` 写成（经度，纬度），单位为度。

剖面上的空白可能来自波束未覆盖、资料缺测或回波低于色标下限。比较伪 RHI 和 :doc:`实测 RHI <cases/rhi>` 时，还应留意各条径向的观测时间。

用 ``Graph`` 和 ``GraphMap`` 绘制 CR 或 CAPPI 时，可用 ``range_mode`` 选择距离坐标。差分反射率有内置备用色标，水凝物分类采用离散颜色。风场图见 ``plot_vvp`` 和 ``plot_wind_profile``。更多示例见 :doc:`gallery` 和 :doc:`api/draw`。
