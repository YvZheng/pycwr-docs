Plot radar observations
==============================================

A plan position indicator (PPI) shows observations at a single nominal elevation. A range–height indicator (RHI) shows a vertical scan at a fixed azimuth. A section reconstructed from several PPIs combines observations made at different times.

Run these examples in order in the ZG170 sample directory from :doc:`quickstart`. The map also requires Cartopy.

Plot a sweep
------------

.. code-block:: python

   from pycwr.draw import plot_ppi
   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   plot_ppi(radar, field="dBZ", sweep=0, save="ppi.png")

Axes show eastward and northward distance in kilometres. Pass ``show=True`` for interactive viewing. The default precipitation scale starts at 5 dBZ, so weaker valid echoes can also appear white. To examine weak echoes, try ``reflectivity_mode="clear_air"``.

Use ``Graph`` or ``GraphMap`` to supply a Matplotlib axis. This example selects the built-in ``CN_ref`` colour map.

.. code-block:: python

   import matplotlib.pyplot as plt
   from pycwr.draw import Graph

   fig, ax = plt.subplots()
   Graph(radar).plot_ppi(ax, 0, "dBZ", cmap="CN_ref",
                         title="ZG170    29 Mar 2026    06:48 UTC    1.8°")
   fig.savefig("legacy.png")
   plt.close(fig)

Velocity, missing data and folding
----------------------------------

Negative radial velocity indicates motion towards the radar, positive velocity away from it. PyCWR uses RGB values from QX/T 836—2026 Table 3 with signed intervals adapted from operational displays. **The interval from −1 to +1 m/s, including both endpoints, is grey.** The colour breaks do not indicate the Nyquist velocity.

Missing data and signals below threshold default to white. Gates flagged for range folding (RF) default to purple. See the :doc:`glossary` for the distinction between range folding and velocity aliasing.

Set missing and below-threshold gates to black while keeping RF purple.

.. code-block:: python

   bg = "black"
   plot_ppi(radar, field="V", missing_color=bg, under_color=bg,
            save="velocity-black.png")

To display RF in black as well, pass ``folded_color=bg``. For overlays, change ``bg`` to ``"transparent"`` and pass ``transparent=True`` when saving the figure.

Maps and sections
-----------------

Verify the site coordinates before mapping. These options skip online map layers and retain the bundled provincial boundaries.

.. code-block:: python

   from pycwr.draw import MapOptions, plot_ppi_map

   offline = MapOptions(add_land=False, add_ocean=False,
                        add_lakes=False, add_rivers=False)
   plot_ppi_map(radar, field="dBZ", map_options=offline, save="map.png")

The transect runs 15 km north of the radar from 50 km west to 25 km east and shows altitudes from 0 to 5 km. A second plot extracts a pseudo-RHI towards the northwest at an azimuth of 315°.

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

The endpoints in ``plot_section`` are east and north offsets in kilometres. For metres, specify ``point_units="m"``. In ``plot_section_lonlat``, give ``start_lonlat`` and ``end_lonlat`` as longitude then latitude in degrees. White areas can indicate gaps in beam coverage, missing values or echoes below the colour scale. See :doc:`cases/rhi` for a measured elevation scan.

Use ``range_mode`` in ``Graph`` and ``GraphMap`` to choose the range grid for CR and CAPPI. Differential reflectivity has a built-in fallback scale. Hydrometeor classes use discrete colours. Plot wind estimates with ``plot_vvp`` and ``plot_wind_profile``. See :doc:`gallery` and :doc:`api/draw`.
