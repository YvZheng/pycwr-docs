Composite reflectivity
============================================

Composite reflectivity (CR) locates strong echoes in the horizontal plane. PyCWR interpolates reflectivity from each elevation onto a common horizontal grid, then takes the maximum valid value at each point. The altitude of that maximum varies across the domain.

Download the `Nanjing Z9250 volume <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_ from PyRadar and keep its filename. See :doc:`cases/volume` for data usage notes. Run the examples in order in the download directory.

Radar-centred grid
------------------

Use the radar as the origin, with east to the right and north up. Input coordinates are in metres, with 1 km grid spacing. The first product dimension is eastward distance and the second northward distance. Set ``indexing="ij"`` to match the coordinate arrays to that order.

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
   :alt: Nanjing composite reflectivity (dBZ).

   Nanjing Z9250, 1 July 2016, 00:10–00:16 UTC. Composite reflectivity (dBZ) against eastward and northward distances from the radar (km).

Of the 301 × 301 grid points, 89,913 have values. The maximum is about 60.17 dBZ. The sweeps were observed at different times, and CR alone cannot locate the maximum in height. For echoes at 3 km above mean sea level, see :doc:`CAPPI_product`.

Longitude and latitude grid
---------------------------

Use Cartopy to plot a grid with 0.01° spacing in both coordinates. The product dimensions are longitude then latitude. With one-dimensional coordinates, ``pcolormesh`` expects latitude along rows and longitude along columns, so transpose the array before plotting.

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

The maximum on this grid is about 58.11 dBZ. Differences in grid extent and sampling locations can change the interpolated values and their extrema. Points with no valid estimates remain ``NaN``.

With ``range_mode="aligned"``, look up ``radar.product["CR"]`` and ``radar.product["CR_geo"]``. See :doc:`cases/geometry` for site coordinates and echo locations.
