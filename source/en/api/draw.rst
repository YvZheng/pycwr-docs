Plotting
========================

.. py:currentmodule:: pycwr.draw

Pass a :doc:`PRD volume <prd>` and select the field and sweep. All plotting functions here return an ``EasyPlotResult``. For a multi-panel figure, see :doc:`display`.

.. py:function:: plot(radar, kind='ppi', field='dBZ', sweep=None, show=False, save=None, **kwargs)
   :no-index:

   Set ``kind`` to ``"ppi"``, ``"ppi_map"``, ``"rhi"``, ``"section"``, ``"section_lonlat"``, ``"vvp"`` or ``"wind_profile"``. Unknown names raise ``ValueError``. Extra keywords go to the corresponding ``plot_*`` function. PPI plots and new VVP estimates default to sweep 0. Sections through a volume can sample multiple sweeps.

``field`` and ``sweep``
   Field name (string) and zero-based sweep index (integer). Sections ignore ``sweep``. For wind retrievals, select radial velocity with ``field_name``.

``ax``, ``figsize`` and ``title``
   Reuse a Matplotlib axes or create a figure of the given width and height in inches. Pass ``title=""`` to leave it blank. Omit the title string to derive it from the data.

``save``, ``transparent`` and ``show``
   A path saves the figure at 150 dpi and creates parent directories. ``transparent=True`` makes the saved figure background transparent. Gate colours are independent. ``show=True`` displays the figure after saving.

Plan position indicators
------------------------------------------------

.. py:function:: plot_ppi(radar, field='dBZ', sweep=0, ax=None, figsize=(8, 8), show=False, save=None, title=None, *, transparent=None, **kwargs)
   :no-index:

   Plot a sweep relative to the radar, east and north in km. Antenna altitude is required. Set ``extent_km=(xmin, xmax, ymin, ymax)`` to crop the view and ``range_mode="native"`` to use native gates.

.. py:function:: plot_ppi_map(radar, field='dBZ', sweep=0, ax=None, figsize=(8, 8), projection=None, data_crs=None, show=False, save=None, title=None, *, transparent=None, extent=None, **kwargs)
   :no-index:

   Requires site coordinates. ``projection`` sets the projection of a new Cartopy axes. ``data_crs`` describes the input coordinates. Both default to Plate Carrée. When passing ``map_options`` set the data CRS there. See :doc:`../cases/geometry`. Set ``extent=(west, east, south, north)`` in degrees. The old spelling ``extend`` is accepted. Passing both raises ``ValueError``. An explicit ``MapOptions.data_crs`` takes precedence over ``data_crs``. The plot leaves the supplied options intact.

Vertical sections
----------------------------------

.. py:function:: plot_rhi(radar, azimuth=None, field='dBZ', ax=None, figsize=(10, 5), show=False, save=None, title=None, range_mode=None, *, transparent=None, **kwargs)
   :no-index:

   Extract a section at an azimuth in degrees from a PPI volume. Omit the azimuth for a :doc:`measured RHI <../cases/rhi>`. ``range_mode`` selects native or aligned gates. ``height_km`` limits the altitude range. For a PPI volume, specify the target azimuth explicitly. Omitting it raises ``ValueError``. A fallback to another field issues a warning and uses the colour scale of the displayed field.

.. py:function:: plot_section(radar, start=(-50.0, 0.0), end=(50.0, 0.0), field='dBZ', ax=None, figsize=(10, 5), show=False, save=None, title=None, point_units='km', *, transparent=None, interpolation='linear', sample_spacing=None, **kwargs)
   :no-index:

   ``start`` and ``end`` are pairs of east and north offsets from the radar in ``"km"`` or ``"m"``. The horizontal axis gives distance from the start.

.. py:function:: plot_section_lonlat(radar, start_lonlat, end_lonlat, field='dBZ', ax=None, figsize=(10, 5), show=False, save=None, title=None, *, transparent=None, interpolation='linear', sample_spacing=None, **kwargs)
   :no-index:

   Each endpoint is a (longitude, latitude) pair in degrees. The section follows a straight line in the radar-centred projection. Both section functions use regular Matplotlib axes. Both functions pass ``sample_spacing`` and ``interpolation`` to the section sampler.

The positive ``sample_spacing`` is in metres. It defaults to the spacing between the first two gate centres of the selected field on sweep 0. Sampling includes both endpoints, so the actual step may be shorter. Continuous fields support only ``interpolation="linear"``. Classes, flags and boolean masks use nearest neighbours to preserve category codes.

Wind and colour scales
--------------------------------------------

.. py:function:: plot_vvp(radar_or_retrieval, sweep=None, ax=None, figsize=(8, 8), show=False, save=None, title=None, *, transparent=None, field=None, **kwargs)
   :no-index:

   Pass a ``PRD`` or the Dataset from :doc:`local VVP <wind>`. Arrows show horizontal wind components (m/s) at radar-relative positions (km). A supplied retrieval skips the calculation. To add a radar background, pass ``plot_vvp(radar, retrieval=result, background_field="dBZ")``. By default the background uses ``result.attrs["sweep"]``. Choosing another sweep raises a warning. An unknown sweep with no explicit override warns and uses sweep 0. Limit background range with ``max_range_km``.

.. py:function:: plot_wind_profile(radar_or_profile, ax=None, figsize=(6, 8), show=False, save=None, title=None, *, transparent=None, field=None, **kwargs)
   :no-index:

   Pass a ``PRD`` or a Dataset from ``retrieve_vwp``. Plot speed in m/s against altitude in km. Set ``show_barbs=False`` to omit wind barbs. For a new retrieval choose ``field="V"`` or ``field="Vc"``. Both wind functions accept ``velocity`` and ``corrected_velocity``. Specify custom radial velocities with ``field_name``. Precomputed results need no field selection.

.. py:function:: get_color_scale(field, *, reflectivity_mode='precipitation', missing_color='white', under_color='white', folded_color='#7c007c', velocity_mode='signed', hcl_mode='pycwr', units=None)
   :no-index:

   Return a new ``ColorScale`` for a field or product code. An unknown field raises ``KeyError``. Colours follow QX/T 836—2026 with the conventions below for velocity, missing data and hydrometeor classes.

``velocity_mode``
   The default ``"signed"`` uses table 3 colours and operational speed breaks at 1, 5, 10, 15, 20 and 27 m/s. Negative velocities run from green to cyan, positive from red to yellow. The entire closed interval [−1, +1] m/s is grey (224, 224, 224). ``"table"`` follows the printed intervals and rejects valid negative values.

``missing_color``, ``under_color`` and ``folded_color``
   Missing and below-threshold gates default to white. Each accepts ``"black"``, ``"transparent"`` or a Matplotlib colour. Range folding defaults to purple. NaNs alone cannot distinguish these conditions. Supply separate masks.

``reflectivity_mode``, ``hcl_mode`` and ``units``
   Use ``"precipitation"`` or ``"clear_air"`` for reflectivity. For HCL, ``"pycwr"`` selects classes 1–10 and ``"table"`` uses table 15 IDs. Echo tops default to km and shear to 10⁻⁴ s⁻¹. For data in metres or s⁻¹, rescale the breaks with ``units="m"`` or ``units="s^-1"``, respectively.

.. py:class:: ColorScale(name, table_number, units, levels, colors, ticks, ticklabels, cmap, norm)
   :no-index:

   Frozen record created by ``get_color_scale``. If constructed directly, supply one colour per grade.

.. py:attribute:: ColorScale.name
                  ColorScale.table_number
                  ColorScale.units
   :no-index:

   Scale name (str), table number (int) and input units (str).

.. py:attribute:: ColorScale.levels
                  ColorScale.colors
   :no-index:

   Tuples of values and colours by grade. For signed velocity, ``levels`` contains representative values. Use ``ticks`` for the actual breaks.

.. py:attribute:: ColorScale.ticks
                  ColorScale.ticklabels
                  ColorScale.cmap
                  ColorScale.norm
   :no-index:

   Tick positions and text as tuples, plus the Matplotlib ``ListedColormap`` and ``BoundaryNorm`` to use together.

.. py:method:: ColorScale.rgba(values, *, below_threshold=None, range_folded=None, bytes=False)
   :no-index:

   Pass a scalar or array. The two boolean masks must match its shape and affect only NaNs. Range folding takes precedence on overlap. Return a tuple or an array with four channels on the last axis, floating point in [0, 1] or ``uint8`` for ``bytes=True``.

Check the breaks, then map ZG170 radial velocity from the :doc:`quickstart <../quickstart>` to a (363, 973, 4) array.

:download:`Download scales.py </examples/api/scales.py>`

.. literalinclude:: /examples/api/scales.py
   :language: python

Results and repeated plots
----------------------------------------------------

.. py:class:: EasyPlotResult(fig, ax, artist)
   :no-index:

   Record returned by each plot. Save a copy with ``fig.savefig`` and close figures with ``plt.close(result.fig)`` in a loop.

.. py:attribute:: EasyPlotResult.fig
                  EasyPlotResult.ax
                  EasyPlotResult.artist
   :no-index:

   Matplotlib figure, axes and main artist. A PPI usually returns a ``QuadMesh``. Winds use arrows, barbs or a line.

.. py:class:: EasyRadarPlotter(radar)
   :no-index:

   Retain one ``PRD`` as the ``radar`` attribute for repeated plots.

.. py:attribute:: EasyRadarPlotter.radar
   :no-index:

   Reference to the original volume.

.. py:method:: EasyRadarPlotter.ppi(**kwargs)
               EasyRadarPlotter.ppi_map(**kwargs)
               EasyRadarPlotter.rhi(**kwargs)
   :no-index:

   Call ``plot_ppi``, ``plot_ppi_map`` or ``plot_rhi`` with the stored radar. Other keywords and results match the functions above.

.. py:method:: EasyRadarPlotter.section(**kwargs)
               EasyRadarPlotter.section_lonlat(**kwargs)
   :no-index:

   Take Cartesian or geographic endpoints and return the corresponding section result.

.. py:method:: EasyRadarPlotter.vvp(**kwargs)
               EasyRadarPlotter.wind_profile(**kwargs)
               EasyRadarPlotter.quicklook(**kwargs)
   :no-index:

   Forward the keywords above to ``plot_vvp``, ``plot_wind_profile`` and ``plot`` respectively. Each returns an ``EasyPlotResult``.

Run in the ZG170 data directory to save ``ppi.png`` and render every view with online map features disabled.

:download:`Download plots.py </examples/api/plots.py>`

.. literalinclude:: /examples/api/plots.py
   :language: python

:doc:`../draw` · :doc:`display` · :doc:`legacy` · :doc:`../gallery`
