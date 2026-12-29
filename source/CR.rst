组合反射率
==============

组合反射率（CR）用于定位水平面上的强回波区。程序先将各仰角的雷达反射率因子插值到同一水平网格，再对每个格点取有效值中的最大值。最大值的高度因位置而异。

下载 `南京 Z9250 基数据 <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_，保留原文件名。资料来自 PyRadar，使用条件见 :doc:`cases/volume`。在下载目录依次运行以下代码。

以雷达为中心的直角坐标
----------------------------

以雷达为原点，横轴向东、纵轴向北。输入坐标用 m，格距 1 km。产品的第一个维度为东向距离，第二个维度为北向距离。用 ``indexing="ij"`` 生成与之对应的坐标数组。

.. code-block:: python

   import numpy as np
   import matplotlib.pyplot as plt
   from pycwr.draw.RadarPlot import plot_xy
   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
   axis = np.arange(-150_000, 150_001, 1_000)
   radar.add_product_CR_xy(axis, axis, range_mode="native")
   data = radar.product["CR_native"]
   print(data.shape, int(data.count()), round(data.max().item(), 2))
   x, y = np.meshgrid(axis, axis, indexing="ij")
   fig, ax = plt.subplots(figsize=(7, 7))
   plot_xy(ax, x, y, data, extent_km=[-150, 150, -150, 150])
   ax.set_title("Nanjing    1 Jul 2016    00:10–00:16 UTC    Composite reflectivity",
                fontsize=10, pad=8)
   fig.savefig("nanjing-cr.png", dpi=150, bbox_inches="tight")
   plt.close(fig)

.. figure:: /_static/nanjing-cr.png
   :width: 100%
   :alt: 南京站组合反射率（dBZ）。

   南京 Z9250 站，2016 年 7 月 1 日 00:10–00:16 UTC。组合反射率（dBZ），横纵轴表示距雷达的东向和北向距离（km）。

301 × 301 个格点中，89,913 个有数值，最大值约 60.17 dBZ。各仰角并非同时观测，不能仅凭 CR 判断强回波位于哪一高度。要检查海拔 3 km 处的回波，见 :doc:`CAPPI_product`。

经纬度网格
------------

用 Cartopy 绘制经纬度网格，间隔为 0.01°。产品的维度按经度、纬度排列，``pcolormesh`` 使用一维经纬度坐标时要求行对应纬度、列对应经度，因此绘图前将数组转置。

.. code-block:: python

   import cartopy.crs as ccrs
   from pycwr.draw import get_color_scale

   lon = np.linspace(117, 120, 301)
   lat = np.linspace(31, 34, 301)
   radar.add_product_CR_lonlat(lon, lat, range_mode="native")
   grid = radar.product["CR_geo_native"]
   scale = get_color_scale("dBZ")
   crs = ccrs.PlateCarree()
   fig, ax = plt.subplots(figsize=(7, 6), subplot_kw={"projection": crs})
   mesh = ax.pcolormesh(lon, lat, grid.values.T, transform=crs,
                        cmap=scale.cmap, norm=scale.norm)
   lines = ax.gridlines(draw_labels=True)
   lines.top_labels = lines.right_labels = False
   ax.set_title("Nanjing    1 Jul 2016    00:10–00:16 UTC    Composite reflectivity",
                fontsize=10)
   bar = fig.colorbar(mesh, ax=ax, label="dBZ", ticks=scale.ticks)
   bar.set_ticklabels(scale.ticklabels)
   fig.savefig("CR-map.png", bbox_inches="tight")
   plt.close(fig)

经纬度网格中的最大值约 58.11 dBZ。两种网格的覆盖范围和格点位置不同，插值结果和极值可以不同。无有效值处保留 ``NaN``。

改用 ``range_mode="aligned"`` 时，两种产品分别保存在 ``radar.product["CR"]`` 和 ``radar.product["CR_geo"]``。测站坐标与强回波定位见 :doc:`cases/geometry`。
