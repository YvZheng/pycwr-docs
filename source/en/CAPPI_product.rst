Constant-altitude PPI
==========================================

A constant altitude plan position indicator (CAPPI) interpolates between elevations at a specified altitude. Use the Nanjing volume to estimate reflectivity at 3 km above mean sea level and check where the beams sample that altitude.

Download the `Nanjing Z9250 volume <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_ from PyRadar and keep its filename. See :doc:`cases/volume` for data usage notes. Run the examples in order in the download directory.

Radar-centred grid
------------------

The argument ``level_height=3000`` specifies 3,000 m above mean sea level. Horizontal coordinates are in metres from the radar, with 1 km grid spacing. The first dimension points east and the second north. Keep ``indexing="ij"`` to match the coordinate arrays to that order.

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
   :alt: Nanjing reflectivity at 3000 m above mean sea level (dBZ).

   Nanjing Z9250, 1 July 2016, 00:10–00:16 UTC. Reflectivity (dBZ) at 3 km above mean sea level. The axes show eastward and northward distances from the radar (km).

Of the 301 × 301 grid points, 76,383 have values. The maximum is about 56.21 dBZ. Near the radar, even the highest sweep can lie below the requested level. At long range, the lowest beam can overshoot it. In this example points outside the elevation coverage stay ``NaN``. Missing data and weak echoes below the colour scale can both appear white.

Longitude and latitude grid
---------------------------

Use Cartopy to plot the same altitude on a grid with 0.01° spacing. Product dimensions are longitude then latitude. Transpose the array so that ``pcolormesh`` places latitude along rows and longitude along columns.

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

The maximum on this grid is about 56.61 dBZ. The sampling locations differ from the radar-centred grid, so the interpolated maxima can differ. The :doc:`CR` for this volume also includes echoes from other altitudes.

With ``range_mode="aligned"``, look up ``radar.product["CAPPI_3000"]`` and ``radar.product["CAPPI_geo_3000"]``. See the :doc:`gallery` for a PPI and vertical section of the same volume.
