Local viewer
========================

.. py:currentmodule:: pycwr.GraphicalInterface

Install the full dependencies in :doc:`../installation`. See :doc:`../GUI` to browse volumes and download figures.

Local launch
------------------------

.. py:function:: launch(host='127.0.0.1', port=8787, open_browser=True)
   :no-index:

   Start a blocking local Flask server. Return ``None`` when stopped. ``host`` accepts only ``"127.0.0.1"`` and ``"localhost"``. ``port`` is an integer. ``open_browser`` controls automatic browser launch. By default the viewer can browse local directories accessible to the current user.

Run the script and open ``http://127.0.0.1:8787/``. Press Ctrl+C to stop.

:download:`Download viewer_launch.py </examples/api/viewer_launch.py>`

.. literalinclude:: /examples/api/viewer_launch.py
   :language: python

Restrict directories
----------------------------------------

.. py:function:: create_app(allowed_roots=None, auth_token=None)
   :no-index:

   Return a Flask application. ``allowed_roots`` takes a sequence of existing directory paths. The default imposes no directory limit. Check paths first, as a list without a valid directory falls back to the default directory. Omit the string ``auth_token`` for a random token. Both entry points are also available from ``pycwr.GraphicalInterface.web_app``.

Run this code in the data directory and serve the returned app directly. A separate call to ``launch()`` creates another app.

:download:`Download viewer_restricted.py </examples/api/viewer_restricted.py>`

.. literalinclude:: /examples/api/viewer_restricted.py
   :language: python

HTTP requests
--------------------------

The home page at ``GET /`` includes the token. Send it in the ``X-Pycwr-Token`` header on the following GET requests. The ``token`` query parameter is also accepted, but URLs can be logged. Keep this service local because the home page supplies the token.

``/api/files``, ``/api/tree``, ``/api/catalog``
   Set ``dir`` to a directory path for a JSON file list, tree or catalogue.

``/api/metadata``
   Set ``path`` to a file for site coordinates, available fields, sweep indices and fixed angles.

``/plot/ppi.png``, ``/plot/ppi_map.png``
   Pass ``path``, ``field``, zero-based ``sweep``, ``range_mode`` (default ``"native"``) and optional ``max_range_km`` for PNG output. A map requires site coordinates.

``/plot/section.png``
   In addition to file and field, supply endpoints ``start_x_km``, ``start_y_km``, ``end_x_km`` and ``end_y_km`` in km east and north of the radar.

Use a directory containing the ZG170 file from the :doc:`quickstart <../quickstart>`. This Flask test client checks a request without a token, exercises all seven endpoints and saves three PNGs.

:download:`Download viewer.py </examples/api/viewer.py>`

.. literalinclude:: /examples/api/viewer.py
   :language: python

File cache and styles
------------------------------------------

.. py:currentmodule:: pycwr.GraphicalInterface.web_app

.. py:class:: RadarFileCache(max_items=6)
   :no-index:

   Create a process-local cache with capacity ``max_items`` volumes (non-negative integer).

.. py:attribute:: RadarFileCache.max_items
   :no-index:

   Cache capacity in files.

.. py:method:: RadarFileCache.get(file_path)
   :no-index:

   Read a path and return a ``PRD``. Reuse the same object while file identity, size and timestamps match. Evict the least recently used entry when full.

.. py:currentmodule:: pycwr.GraphicalInterface.web_colors

.. py:data:: PALETTES
             SPECIAL_COLORS
   :no-index:

   A dictionary mapping field names to ``FieldPalette`` records and a colour dictionary for text, background, range folding and other elements.

.. py:function:: get_palette(field_name)
   :no-index:

   Look up a palette by field name, including aliases for the standard scales. Return ``None`` for an unknown field.

.. py:class:: FieldPalette(levels, labels, colors)
   :no-index:

   Create a palette record from three tuples of equal length.

.. py:attribute:: FieldPalette.levels
                  FieldPalette.labels
                  FieldPalette.colors
   :no-index:

   Values, text labels and colours by grade.

.. py:method:: FieldPalette.boundaries()
   :no-index:

   Append an edge using the last interval and return a 1D array with one more element than the grade count. For signed velocity breaks use ``get_color_scale("V").ticks`` in :doc:`draw`.

.. py:method:: FieldPalette.discrete_cmap(field_name)
               FieldPalette.continuous_cmap(field_name)
   :no-index:

   Use the field name as part of the map name and return a Matplotlib ``ListedColormap`` or ``LinearSegmentedColormap`` respectively.

.. py:function:: build_web_style(radar, sweep, field_key, field_data, *, continuous=False, preset='standard', clabel=None, colorbar_visible=True, colorbar_orientation='vertical', range_mode=None, source_gates=False, **color_options)
   :no-index:

   Build a :doc:`PlotStyle <arrays>` from a ``PRD``, sweep index, field name and 2D data. ``continuous`` requests continuous colour. Choose ``"standard"``, ``"weak_echo"`` or ``"fine_detail"`` for ``preset``. Radial velocity and hydrometeor classes retain discrete grades.
   ``clabel``, ``colorbar_visible`` and ``colorbar_orientation`` set the bar title, visibility and orientation. For ``source_gates=True`` match ``range_mode`` to the original gate data. See :doc:`draw` for other colour options.

:download:`Download viewer_style.py </examples/api/viewer_style.py>`

.. literalinclude:: /examples/api/viewer_style.py
   :language: python
