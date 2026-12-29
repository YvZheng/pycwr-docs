等高平面显示
==============

.. raw:: html

   <span id="cappi"></span>

等高平面显示（CAPPI）将多个仰角的观测插值到指定海拔高度。本例从南京站一次体积扫描估算海拔 3 km 处的雷达反射率因子，检查这个高度有哪些区域能被波束覆盖。

下载 `南京 Z9250 基数据 <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_，保留原文件名。资料来自 PyRadar，使用条件见 :doc:`cases/volume`。在下载目录依次运行以下代码。

以雷达为中心的直角坐标
----------------------------

``level_height=3000`` 表示海拔 3,000 m。水平坐标以雷达为原点，单位为 m，格距 1 km。数组的第一维向东，第二维向北。绘图时用 ``indexing="ij"`` 保持维度一致。

.. code-block:: python

   import numpy as np
   import matplotlib.pyplot as plt
   from pycwr.draw.RadarPlot import plot_xy
   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
   axis = np.arange(-150_000, 150_001, 1_000)
   radar.add_product_CAPPI_xy(axis, axis, level_height=3000, range_mode="native")
   data = radar.product["CAPPI_3000_native"]
   print(data.shape, int(data.count()), round(data.max().item(), 2))
   x, y = np.meshgrid(axis, axis, indexing="ij")
   fig, ax = plt.subplots(figsize=(7, 7))
   plot_xy(ax, x, y, data, extent_km=[-150, 150, -150, 150])
   ax.set_title("Nanjing    1 Jul 2016    00:10–00:16 UTC    CAPPI 3 km MSL",
                fontsize=10, pad=8)
   fig.savefig("nanjing-cappi.png", dpi=150, bbox_inches="tight")
   plt.close(fig)

.. figure:: /_static/nanjing-cappi.png
   :width: 100%
   :alt: 南京站海拔 3000 m 反射率因子（dBZ）。

   南京 Z9250 站，2016 年 7 月 1 日 00:10–00:16 UTC。海拔 3 km 的雷达反射率因子（dBZ），横纵轴表示距雷达的东向和北向距离（km）。

301 × 301 个格点中，76,383 个有数值，最大值约 56.21 dBZ。近站处的最高仰角可能仍低于目标高度，远处的最低仰角则可能已越过目标高度。本例将扫描范围以外的格点保留为 ``NaN``。缺测和低于色标下限的弱回波都可能显示为白色。

经纬度网格
------------

用 Cartopy 将同一高度的回波绘制到经纬度网格，间隔为 0.01°。产品维度依次为经度、纬度。将数组转置后，``pcolormesh`` 的行对应纬度，列对应经度。

.. code-block:: python

   import cartopy.crs as ccrs
   from pycwr.draw import get_color_scale

   lon = np.linspace(117, 120, 301)
   lat = np.linspace(31, 34, 301)
   radar.add_product_CAPPI_lonlat(lon, lat, level_height=3000, range_mode="native")
   grid = radar.product["CAPPI_geo_3000_native"]
   scale = get_color_scale("dBZ")
   crs = ccrs.PlateCarree()
   fig, ax = plt.subplots(figsize=(7, 6), subplot_kw={"projection": crs})
   mesh = ax.pcolormesh(lon, lat, grid.values.T, transform=crs,
                        cmap=scale.cmap, norm=scale.norm)
   lines = ax.gridlines(draw_labels=True)
   lines.top_labels = lines.right_labels = False
   ax.set_title("Nanjing    1 Jul 2016    00:10–00:16 UTC    CAPPI 3 km MSL",
                fontsize=10)
   bar = fig.colorbar(mesh, ax=ax, label="dBZ", ticks=scale.ticks)
   bar.set_ticklabels(scale.ticklabels)
   fig.savefig("CAPPI-map.png", bbox_inches="tight")
   plt.close(fig)

经纬度网格中的最大值约 56.61 dBZ。格点位置与站心直角坐标网格不同，极值会随插值位置变化。与同一体扫的 :doc:`CR` 对照时，要考虑后者还包括其他高度上的回波。

改用 ``range_mode="aligned"`` 时，两种产品分别保存在 ``radar.product["CAPPI_3000"]`` 和 ``radar.product["CAPPI_geo_3000"]``。同一体扫的 PPI 和垂直剖面见 :doc:`gallery`。
