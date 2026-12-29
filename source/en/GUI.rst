Local radar viewer
====================================

.. raw:: html

   <span id="web-viewer"></span>

Use the local viewer to browse sweeps, switch fields and draw vertical sections. Start with the full installation in :doc:`installation` and the ZG170 sample from :doc:`quickstart`.

Launch and browse
-----------------

.. raw:: html

   <span id="startup-flow"></span><span id="what-the-viewer-is-good-at"></span>

.. code-block:: bash

   python -c "from pycwr.GraphicalInterface import launch; launch()"

1. A browser should open at ``http://127.0.0.1:8787/``. If it does not, enter this address in a browser on the same computer. You can also launch the viewer with ``python scripts/LaunchGUI.py`` from the source checkout.
2. Scan the directory containing the sample and select the compressed ZG170 file. Check the volume start time (29 March 2026, 06:48 UTC) and the five sweeps.
3. Select ``dBZ`` for reflectivity on the first sweep, then ``V`` for radial velocity. The nominal elevation is about 1.8°. The viewer reads fields from the file. Corrections made in a separate Python session are invisible to it.
4. Check site coordinates before mapping. Switch time steps or colour scales, draw a vertical section or save the current PNG.
5. Press Ctrl+C in the terminal to stop the server.

Access scope
------------

.. raw:: html

   <span id="security-boundaries"></span>

The built-in server binds to loopback only. The page supplies its token automatically. By default the viewer can browse files accessible to the local user. Serve the app returned by ``create_app(allowed_roots=[...])`` to restrict directories. Calling ``launch()`` creates a separate app. Keep this service private.

The viewer uses ``/api/files`` and ``/api/metadata`` for browsing and ``/plot/ppi.png``, ``/plot/ppi_map.png`` and ``/plot/section.png`` for images. Direct requests require a token. See :doc:`api/web`.
