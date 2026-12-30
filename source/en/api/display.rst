Plotting on existing axes
==================================================

.. py:currentmodule:: pycwr.draw

Use ``Graph`` for radar-relative plots and ``GraphMap`` for geographic maps. Both draw on the supplied axes. See :doc:`draw` to create and save figures automatically.

Common parameters
----------------------------------

``ax``, ``sweep_num``, ``field_name``, ``range_mode``
   Matplotlib axes, zero-based sweep, field name and range mode. ``None`` defers to the data selection method. See :doc:`prd` for ``"native"`` and ``"aligned"``.

``cmap``, ``min_max``, ``cmap_bins``, ``continuously``
   Colormap or name, range in field units, integer number of bins and continuous-colour switch. Defaults select the field scale. ``kwargs`` may include :doc:`missing colours <draw>` and Matplotlib mesh options.

``cbar``, ``orientation``, ``cbar_ticks``, ``cbar_ticklabels``, ``clabel``
   Control visibility, orientation (``"vertical"`` or ``"horizontal"``), tick values, matching text labels and colour-bar title.

``extent_km``, ``height_km``, ``labels``, ``title``
   Plan-view limits (xmin, xmax, ymin, ymax) and section altitude limits (zmin, zmax) are in km. Supply a pair of strings for axis labels and a string for the title. See :doc:`arrays` for ``reference_options``.

Radar-relative axes
--------------------------------------

.. py:class:: Graph(NRadar)
              RadarDisplay(NRadar)
   :no-index:

   Construct a display from a ``PRD``. ``RadarDisplay`` inherits all ``Graph`` methods.

.. py:attribute:: Graph.Radar
   :no-index:

   Reference to the input ``PRD``. Derived products are stored in its ``product`` dataset.

.. py:method:: Graph.plot_ppi(ax, sweep_num, field_name, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, extent_km=None, labels=None, reference_options=None, continuously=False, **kwargs)
   :no-index:

   Draw a PPI for one sweep and return its Matplotlib ``QuadMesh``. Missing gates follow the field scale.

.. py:method:: Graph.plot_rhi(ax, sweep_num, field_name, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, height_km=None, labels=None, continuously=False, **kwargs)
   :no-index:

   Plot horizontal distance against altitude and return the mesh. Pass the index of a :doc:`measured RHI <../cases/rhi>` as ``sweep_num``. To extract a section at a given azimuth from a PPI volume, use :doc:`plot_rhi <draw>`. A PPI input draws a single sweep with a warning. The :download:`ARM SGP C-SAPR example </examples/cases/rhi.py>` compares both plotting interfaces on an observed scan.

.. py:method:: Graph.plot_vcs(ax, start_xy, end_xy, field_name, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, height_km=(0, 18), labels=None, continuously=False, point_units='km', *, interpolation='linear', sample_spacing=None, **kwargs)
   :no-index:

   Extract a vertical section between two (east, north) pairs in ``"km"`` or ``"m"`` and return the mesh. Set a positive ``sample_spacing`` in metres. Continuous fields use linear interpolation, classes use nearest neighbours.

.. py:method:: Graph.plot_crf(ax, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title='Composite Reflectivity', extent_km=None, labels=None, reference_options=None, continuously=False, **kwargs)
               Graph.plot_cappi(ax, level_height=3000, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, extent_km=None, labels=None, reference_options=None, continuously=False, **kwargs)
   :no-index:

   Compute composite reflectivity or a CAPPI from volume reflectivity and return the mesh. The horizontal grid interval is 1 km and ``level_height`` is altitude in metres. ``extent_km`` changes the view only.

.. py:method:: Graph.add_rings(ax, rings, color='#5B5B5B', linestyle='-', linewidth=0.6, **kwargs)
   :no-index:

   Draw rings at increasing radii in km and add spokes. Set colour, line style, width in points and other line options. Return the axes.

.. py:method:: Graph.add_lines(ax, start_xy, end_xy, color='red', marker='x', markersize=12, **kwargs)
   :no-index:

   Join two (east, north) pairs in km. ``marker`` and ``markersize`` set endpoint symbols and their size in points. Return a list of ``Line2D`` objects.

Wind profiles and local vectors
--------------------------------------------------------------

.. py:method:: Graph.plot_wind_profile(ax, profile=None, sweeps=None, field_name=None, range_mode='aligned', title=None, color='C0', marker='o', linewidth=1.5, show_barbs=True, barb_color='0.2', annotate_samples=True, *, cbar=True, **kwargs)
   :no-index:

   Pass a Dataset from ``retrieve_vwp`` as ``profile`` or supply a sequence of sweep indices, velocity field and extra retrieval options. ``color``, ``marker`` and ``linewidth`` style the speed curve. ``annotate_samples`` labels sample counts. ``show_barbs`` and ``barb_color`` control barbs. Return ``Barbs`` or a ``Line2D`` when barbs are off.

.. py:method:: Graph.plot_vvp(ax, sweep, retrieval=None, field_name=None, range_mode='aligned', title=None, background='speed', background_field=None, background_alpha=0.8, background_cmap=None, background_min_max=None, background_cmap_bins=None, cbar=True, quiver_color='black', quiver_scale=None, extent_km=None, **kwargs)
   :no-index:

   Supply the Dataset from ``retrieve_vvp`` as ``retrieval`` or retrieve winds on the indexed sweep. Use ``"speed"`` or ``None`` for the background. A radar ``background_field`` takes precedence, with its own opacity (0–1), colormap, limits and bins. Set arrow colour and scale with ``quiver_color`` and ``quiver_scale``. Return a ``Quiver``. See :doc:`wind` for components in m/s. Pass ``sweep=None`` to match a radar background to the sweep stored on a supplied retrieval.

Maps and projections
----------------------------------------

.. py:class:: GraphMap(NRadar, transform)
              RadarMapDisplay(NRadar, transform)
   :no-index:

   Pass a ``PRD`` and the input CRS, normally Cartopy ``PlateCarree()``. ``RadarMapDisplay`` inherits the methods of ``GraphMap``. Supply ``extent=(west, east, south, north)`` in degrees. Use the old ``extend`` spelling on its own if needed.

.. py:attribute:: GraphMap.Radar
                  GraphMap.transform
   :no-index:

   The original volume and the input CRS object.

.. py:method:: GraphMap.plot_ppi_map(ax, sweep_num, field_name, range_mode=None, extend=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, continuously=False, map_options=None, *, extent=None, **kwargs)
   :no-index:

   Draw a PPI on a Cartopy ``GeoAxes`` and return the axes. ``extent`` gives the west, east, south and north bounds in degrees.

.. py:method:: GraphMap.plot_crf_map(ax, range_mode=None, extend=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title='Composite Reflectivity', continuously=False, map_options=None, *, extent=None, **kwargs)
               GraphMap.plot_cappi_map(ax, level_height, range_mode=None, extend=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, continuously=False, map_options=None, *, extent=None, **kwargs)
   :no-index:

   Compute a composite or CAPPI on a 0.01° grid inside ``extent`` and return the map axes. Supply ``level_height`` in metres above sea level.

.. py:method:: GraphMap.plot_vcs_map(ax, start_lonlat, end_lonlat, field_name, range_mode=None, cmap=None, min_max=None, cmap_bins=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, title=None, height_km=(0, 18), labels=None, continuously=False, *, interpolation='linear', sample_spacing=None, **kwargs)
   :no-index:

   Pass two (longitude, latitude) pairs in degrees and regular axes for the vertical section. Return the mesh. The ``sample_spacing`` is measured in metres in the radar-centred plane.

.. py:method:: GraphMap.add_lines_map(ax, start_lonlat, end_lonlat, color='red', marker='x', **kwargs)
   :no-index:

   Connect two geographic endpoints in degrees and return the list of lines. Colour, marker and other line options follow ``ax.plot``.

.. py:class:: MapOptions(data_crs=None, feature_scale='50m', tick_step_degrees=None, add_ocean=True, add_land=True, add_lakes=True, add_rivers=True, add_province_outline=True, province_linewidth=0.5, province_alpha=0.8, province_color=None)
   :no-index:

   Pass this record as ``map_options``. Natural Earth features may need a download on first use.

.. py:attribute:: MapOptions.data_crs
                  MapOptions.feature_scale
                  MapOptions.tick_step_degrees
   :no-index:

   Input CRS, Natural Earth scale (e.g. ``"50m"``) and tick spacing in degrees (float).

.. py:attribute:: MapOptions.add_ocean
                  MapOptions.add_land
                  MapOptions.add_lakes
                  MapOptions.add_rivers
                  MapOptions.add_province_outline
   :no-index:

   Boolean switches for ocean, land, lakes, rivers and province outlines.

.. py:attribute:: MapOptions.province_linewidth
                  MapOptions.province_alpha
                  MapOptions.province_color
   :no-index:

   Outline width in points, opacity (0–1) and Matplotlib colour.

Three views of a volume
----------------------------------------------

Use the ZG170 file from the :doc:`quickstart <../quickstart>` and the full dependencies. The script saves product, wind and map figures. For RHI axes see :doc:`../cases/rhi`.

:download:`Download displays.py </examples/api/displays.py>`

.. literalinclude:: /examples/api/displays.py
   :language: python
