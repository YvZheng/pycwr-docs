Plotting observation arrays
======================================================

.. py:currentmodule:: pycwr.draw.RadarPlot

Supply gate coordinates with a 2D array in (ray, gate) order. These functions work without a ``PRD`` and cannot infer why a gate is missing. Use NaNs or a mask.

Coordinate inputs
----------------------------------

.. py:function:: plot_xy(ax, x, y, data, cmap=None, bounds=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, extent_km=None, labels=None, reference_options=None, **kwargs)
   :no-index:

   Plot radar-relative data on Matplotlib axes ``ax``. Pass east and north coordinates ``x``, ``y`` in metres, e.g. centres matching ``data``. Return a ``QuadMesh`` with axes in km.

.. py:function:: plot_az_ranges(ax, _range, azimuth, elevation, data, cmap=None, bounds=None, cbar=True, orientation='vertical', cbar_ticks=None, cbar_ticklabels=None, clabel=None, extent_km=None, labels=None, reference_options=None, **kwargs)
   :no-index:

   Pass 1D slant ranges in metres and azimuths and elevations in degrees. Compute gate edges before calling ``plot_xy``. Return the mesh. To specify site altitude or effective Earth radius, compute the positions first using :doc:`coordinates`.

.. py:function:: add_rings(ax, rings, color='#5B5B5B', linestyle='-', linewidth=0.6, **kwargs)
   :no-index:

   Add rings and spokes and return the axes. Supply increasing radii in km and line width in points. Other keywords go to ``ax.plot``.

Colour scales
   Named DataArrays select their field scale. For a plain array use e.g. ``field_name="V"`` or the scale defaults to reflectivity. Override the colormap and increasing bin boundaries with ``cmap`` and ``bounds``. See :doc:`display` for ``cbar``, ``orientation``, ``cbar_ticks``, ``cbar_ticklabels``, ``clabel`` and ``extent_km``.

Range rings and style records
----------------------------------------------------------

.. py:class:: CartesianReferenceOptions(visible=True, ring_spacing_km=None, ring_color='#6A6A6A', ring_linewidth=0.6, ring_linestyle='-', spoke_count=12, spoke_color='#6A6A6A', spoke_linewidth=0.6, spoke_linestyle='-')
   :no-index:

   Pass this record as ``reference_options`` on radar-relative plots. See :download:`displays.py </examples/api/displays.py>` to hide range rings and spokes on a ZG170 PPI.

.. py:attribute:: CartesianReferenceOptions.visible
                  CartesianReferenceOptions.ring_spacing_km
                  CartesianReferenceOptions.spoke_count
   :no-index:

   Visibility flag, positive ring interval in km (automatic by default) and integer number of spokes.

.. py:attribute:: CartesianReferenceOptions.ring_color
                  CartesianReferenceOptions.ring_linewidth
                  CartesianReferenceOptions.ring_linestyle
   :no-index:

   Matplotlib colour, width in points and style for rings.

.. py:attribute:: CartesianReferenceOptions.spoke_color
                  CartesianReferenceOptions.spoke_linewidth
                  CartesianReferenceOptions.spoke_linestyle
   :no-index:

   Colour, width in points and style for spokes.

.. py:class:: ColorbarOptions(visible=True, orientation='vertical', label=None, ticks=None, ticklabels=None, cax=None)
   :no-index:

   Store colour-bar options. Plotting functions construct the record from their colour-bar keywords.

.. py:attribute:: ColorbarOptions.visible
                  ColorbarOptions.orientation
                  ColorbarOptions.label
                  ColorbarOptions.cax
   :no-index:

   Visibility, orientation (``"vertical"`` or ``"horizontal"``), title and dedicated Matplotlib axes.

.. py:attribute:: ColorbarOptions.ticks
                  ColorbarOptions.ticklabels
   :no-index:

   Tick positions in field units and a sequence of matching labels.

.. py:class:: PlotStyle(cmap, value_range=None, bins=None, levels=None, norm=None, continuous=False, colorbar=ColorbarOptions(), gate_flags=None)
   :no-index:

   Record used while drawing. The public plotting functions above take keywords such as ``cmap``. They have no ``style`` record parameter.

.. py:attribute:: PlotStyle.cmap
                  PlotStyle.value_range
                  PlotStyle.bins
                  PlotStyle.levels
                  PlotStyle.norm
   :no-index:

   Colormap, pair of limits, number of bins, boundaries and Matplotlib normalization.

.. py:attribute:: PlotStyle.continuous
                  PlotStyle.colorbar
                  PlotStyle.gate_flags
   :no-index:

   Continuous-colour flag, a fresh ``ColorbarOptions`` instance and optional gate-flag dictionary.

.. py:currentmodule:: pycwr.draw.colormap.cm

.. py:function:: revcmap(data)
   :no-index:

   Reverse a segmented colormap dictionary and return a new mapping. Each channel is a callable or a sequence of (position, left, right) tuples. Retain the prescribed order for radar products.

Example
------------------------

Use the ZG170 observations from :doc:`../quickstart` to plot the same sweep twice in ``coordinates.png``. The final single-channel example illustrates the dictionary structure only.

:download:`Download plot_arrays.py </examples/api/plot_arrays.py>`

.. literalinclude:: /examples/api/plot_arrays.py
   :language: python
