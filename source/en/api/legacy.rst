Earlier plotting interfaces
======================================================

These three modules support existing scripts. For new examples see :doc:`draw` and :doc:`display`. The names below retain their original spelling and have no deprecation notice.

Parameters and results
--------------------------------------------

Display objects
   Pass a ``PRD`` as ``radar`` or with the older keyword ``NuistRadar``. ``sweep`` is zero-based, ``field_name`` names the field and ``range_mode`` selects native or aligned gates.

Coordinates and results
   ``fig`` is a Matplotlib figure, ``ax`` the main axes and ``cx`` or ``cax`` the colour-bar axes. Plotting methods return a mesh. Access its figure with ``mesh.axes.figure``. ``radar_data`` has shape (rays, gates), with NaN for missing values.

Scale and labels
   ``normvar`` gives the field limits, ``cmap`` a colormap or name, ``cmap_bins`` the number of bins and ``continuously`` the continuous-colour switch. ``orient`` or ``colorbar_orientation`` is ``"horizontal"`` or ``"vertical"``. Match ``colorbar_ticks`` with equally many ``colorbar_ticklabels``.
   ``title`` and ``clabel`` are the plot and colour-bar titles. Use ``axis_labels`` or ``label`` for the pair of axis labels. Extra keywords control :doc:`missing colours <draw>` and Matplotlib mesh styling.

.. py:currentmodule:: pycwr.draw.SingleRadarPlot

Radar-relative PPI
------------------------------------

.. py:class:: RadarGraph(radar=None, **legacy_kwargs)
   :no-index:

   Construct a single-radar PPI display.

.. py:attribute:: RadarGraph.NRadar
   :no-index:

   Reference to the input ``PRD``.

.. py:method:: RadarGraph.plot(sweep, field_name, range_mode=None, normvar=None, title=None, clabel=None, dark=False, continuously=False, extent_km=None, axis_labels=None, colorbar_orientation='vertical', colorbar_ticks=None, colorbar_ticklabels=None, reference_options=None, cmap=None, cmap_bins=None, **kwargs)
               RadarGraph.GUI_plot(NRadar, fig, ax, cx, sweep, field_name, range_mode=None, normvar=None, title=None, clabel=None, continuously=False, extent_km=None, axis_labels=None, colorbar_orientation='vertical', colorbar_ticks=None, colorbar_ticklabels=None, reference_options=None, cmap=None, cmap_bins=None, **kwargs)
   :no-index:

   The first creates a figure and accepts ``dark=True`` for a dark background. The second draws ``NRadar`` on existing axes. ``extent_km`` gives (xmin, xmax, ymin, ymax) in km. See :doc:`arrays` for ``reference_options``.

.. py:method:: RadarGraph.simple_plot_ppi(radar_data, _range=None, azimuth=None, elevation=None, normvar=None, cmap=None, max_range=None, title=None, cmap_bins=16, orient='vertical', label=None, clabel=None, dark=False, continuously=False, altitude_m=0.0, effective_earth_radius=None, reference_options=None, **kwargs)
   :no-index:

   Draw a georeferenced DataArray or supply slant ranges in m and azimuth and elevation in degrees. ``altitude_m`` and ``effective_earth_radius`` are in m. ``max_range`` expects four bounds in the order and units of ``extent_km``.

.. py:method:: RadarGraph.simple_plot_ppi_xy(x, y, radar_data, normvar=None, cmap=None, max_range=None, title=None, cmap_bins=16, orient='vertical', label=None, clabel=None, dark=False, continuously=False, reference_options=None, **kwargs)
               RadarGraph.plot_ppi(fig, ax, cx, x, y, radar_data, max_range=None, title=None, normvar=None, cmap=None, cmap_bins=16, orient='vertical', label=None, clabel=None, continuously=False, reference_options=None, **kwargs)
   :no-index:

   Pass 2D east and north coordinates in metres as ``x`` and ``y``. The first creates a figure, the second uses existing axes.

.. py:currentmodule:: pycwr.draw.SingleRadarPlotMap

Mapped PPI
------------------------

.. py:class:: RadarGraphMap(radar=None, **legacy_kwargs)
   :no-index:

   Construct a Cartopy map display.

.. py:attribute:: RadarGraphMap.NRadar
   :no-index:

   Reference to the input ``PRD``.

.. py:function:: ax_projection(map_options)
   :no-index:

   Read ``data_crs`` from ``MapOptions``. Fall back to ``DEFAULT_MAP_CRS``, Plate Carrée with Cartopy installed.

.. py:method:: RadarGraphMap.plot(sweep, field_name, range_mode=None, normvar=None, title=None, clabel=None, continuously=False, extent=None, data_crs=None, map_options=None, colorbar_orientation='vertical', colorbar_ticks=None, colorbar_ticklabels=None, cmap=None, cmap_bins=None, **kwargs)
               RadarGraphMap.GUI_plot(NRadar, fig, ax, cax, sweep, field_name, range_mode=None, normvar=None, title=None, clabel=None, continuously=False, extent=None, data_crs=None, map_options=None, colorbar_orientation='vertical', colorbar_ticks=None, colorbar_ticklabels=None, cmap=None, cmap_bins=None, **kwargs)
   :no-index:

   Draw the selected sweep on a new map or on existing geographic axes. ``extent`` gives west, east, south and north in degrees. ``data_crs`` is the input CRS. See :doc:`display` for ``map_options``.

.. py:method:: RadarGraphMap.simple_plot_ppi_map(radar_data, _range=None, azimuth=None, elevation=None, main_piont=None, title=None, normvar=None, cmap=None, cmap_bins=16, extend=None, projection=DEFAULT_MAP_CRS, orient='vertical', clabel=None, continuously=False, main_point=None, altitude_m=0.0, effective_earth_radius=None, map_options=None, **kwargs)
   :no-index:

   Polar inputs match ``RadarGraph.simple_plot_ppi``. Use embedded geographic coordinates when available or derive them from ``main_point=(lon, lat)`` in degrees. The older spelling ``main_piont`` is accepted. ``extend`` sets the bounds and ``projection`` supplies the default CRS.

.. py:method:: RadarGraphMap.simple_plot_ppi_xy_map(x, y, radar_data, main_piont, title=None, normvar=None, cmap=None, cmap_bins=16, extend=None, projection=DEFAULT_MAP_CRS, orient='vertical', clabel=None, continuously=False, map_options=None, **kwargs)
               RadarGraphMap.plot_ppi_map(fig, ax, cx, lon, lat, radar_data, title=None, normvar=None, cmap=None, cmap_bins=16, extend=None, projection=DEFAULT_MAP_CRS, orient='vertical', clabel=None, continuously=False, map_options=None, **kwargs)
   :no-index:

   The first uses east and north coordinates in m and the required station argument spelled ``main_piont``. The second draws longitude and latitude grids in degrees on existing map axes.

.. py:currentmodule:: pycwr.draw.VerticalSectionPlot

Vertical sections
----------------------------------

.. py:class:: VerticalSection(radar=None, **legacy_kwargs)
   :no-index:

   Create a section display. ``height`` gives altitude limits in km.

.. py:attribute:: VerticalSection.NRadar
   :no-index:

   The ``PRD`` used to extract sections.

.. py:method:: VerticalSection.RHI(azimuth, field_name, range_mode=None, height=(0, 18), title=None, clabel=None, continuously=False, normvar=None, cmap=None, cmap_bins=None, colorbar_orientation='horizontal', colorbar_ticks=None, colorbar_ticklabels=None, axis_labels=None, **kwargs)
   :no-index:

   Extract a section at the specified azimuth in degrees. See ``extract_rhi`` in :doc:`prd`.

.. py:method:: VerticalSection.section(start_point, end_point, field_name, range_mode=None, height=(0, 18), title=None, clabel=None, continuously=False, normvar=None, cmap=None, cmap_bins=None, colorbar_orientation='horizontal', colorbar_ticks=None, colorbar_ticklabels=None, axis_labels=None, point_units='km', **kwargs)
               VerticalSection.GUI_section(fig, ax, cax, NRadar, start_point, end_point, field_name, range_mode=None, title=None, clabel=None, continuously=False, colorbar_orientation='horizontal', colorbar_ticks=None, colorbar_ticklabels=None, normvar=None, cmap=None, cmap_bins=None, height=(0, 18), label=None, **kwargs)
   :no-index:

   Pass endpoints as (east, north) pairs. ``section`` defaults to km and accepts ``point_units="m"``. ``GUI_section`` draws on existing axes and **always takes metres**.

.. py:method:: VerticalSection.section_map(start_lonlat, end_lonlat, field_name, range_mode=None, height=(0, 18), title=None, orient='horizontal', label=None, clabel=None, continuously=False, normvar=None, cmap=None, cmap_bins=None, colorbar_ticks=None, colorbar_ticklabels=None, **kwargs)
               VerticalSection.GUI_section_map(fig, ax, cax, NRadar, start_lonlat, end_lonlat, field_name, range_mode=None, title=None, clabel=None, continuously=False, colorbar_ticks=None, colorbar_ticklabels=None, normvar=None, cmap=None, cmap_bins=None, height=(0, 18), label=None, orient='horizontal', **kwargs)
               VerticalSection.SectionPlot_VCS_map(fig, ax, cx, start_lonlat, end_lonlat, field_name, NRadar, range_mode=None, height=(0, 18), title=None, normvar=None, cmap=None, cmap_bins=None, orient='horizontal', label=None, clabel=None, continuously=False, **kwargs)
   :no-index:

   Specify each endpoint as (longitude, latitude) in degrees. The last two methods draw on supplied axes. Note the different positions of ``NRadar``.

.. py:method:: VerticalSection.SectionPlot_VCS(fig, ax, cx, mesh_xy, mesh_z, field_data, height=(0, 18), title=None, normvar=None, cmap=None, cmap_bins=16, orient='horizontal', label=None, clabel=None, continuously=False, **kwargs)
   :no-index:

   Pass a Dataset from ``extract_section`` as ``mesh_xy``, the field name as ``mesh_z`` and ``None`` as ``field_data``. Alternatively supply distance and altitude grids in m and the observations.

.. py:method:: VerticalSection.get_points_from_ranges(start_points, end_points, distance_from_start)
   :no-index:

   Use one length unit for endpoints and distance from the start. Return the linearly interpolated position (x, y).

Checking the same transect
----------------------------------------------------

Run with the ZG170 file from the :doc:`quickstart <../quickstart>` and full dependencies. The radar-relative transect runs from 20 km west to 20 km east. Its midpoint is the radar (0, 0).

:download:`Download legacy.py </examples/api/legacy.py>`

.. literalinclude:: /examples/api/legacy.py
   :language: python
