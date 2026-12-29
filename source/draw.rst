绘制雷达图
==============

平面位置显示（PPI）展示同一标称仰角上回波的水平分布。距离–高度显示（RHI）展示固定方位角的垂直扫描。用多个 PPI 重建剖面时，各仰角的观测时刻不同。

在 :doc:`quickstart` 的 ZG170 样本目录中依次运行以下代码。绘制地图一节还需安装 Cartopy。

绘制首层反射率
--------------

.. code-block:: python

   from pycwr.draw import plot_ppi
   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   plot_ppi(radar, field="dBZ", sweep=0, save="ppi.png")

横轴向东、纵轴向北，单位均为 km。传入 ``show=True`` 可以交互显示。默认降水色标从 5 dBZ 开始，较弱的有效回波也可能显示为白色。检查弱回波时可选 ``reflectivity_mode="clear_air"``。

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

径向速度为负表示散射体朝向雷达运动，为正表示远离雷达。PyCWR 采用 QX/T 836—2026 表 3 的 RGB 值，按业务图的正负速度重新分档。**−1 至 +1 m/s（含端点）显示为灰色**。色标分界不代表奈奎斯特速度。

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

先核实站址。下例关闭需要联网下载的地理图层，保留随包提供的省界。

.. code-block:: python

   from pycwr.draw import MapOptions, plot_ppi_map

   offline = MapOptions(add_land=False, add_ocean=False,
                        add_lakes=False, add_rivers=False)
   plot_ppi_map(radar, field="dBZ", map_options=offline, save="map.png")

下例沿雷达以北 15 km 的东西向线段绘制海拔 0–5 km 的剖面。起点在站西 50 km，终点在站东 25 km。另沿西北方向（方位角 315°）提取伪 RHI。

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

``plot_section`` 的起止点按东、北顺序给出，默认单位为 km。传米制坐标时指定 ``point_units="m"``。``plot_section_lonlat`` 的 ``start_lonlat`` 和 ``end_lonlat`` 按经度、纬度顺序填写，单位为度。图中留白可能来自波束覆盖不足、缺测或数值低于色标下限。实测俯仰扫描见 :doc:`cases/rhi`。

用 ``Graph`` 和 ``GraphMap`` 绘制 CR 或 CAPPI 时，可用 ``range_mode`` 选择距离坐标。差分反射率有内置备用色标，水凝物分类采用离散颜色。风场图见 ``plot_vvp`` 和 ``plot_wind_profile``。更多示例见 :doc:`gallery` 和 :doc:`api/draw`。
