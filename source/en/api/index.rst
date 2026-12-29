API reference
================

.. raw:: html

   <span id="api-overview"></span><span id="how-to-use-this-hub"></span>

To plot a first PPI, see :doc:`../quickstart`. Press **/** to search by name or alias. For example, ``pycwr.read_auto`` takes you to ``pycwr.io.read_auto``. When names differ only in case, the exact match comes first.

All signatures refer to PyCWR 1.1.0.

Volumes and data exchange
---------------------------------

:doc:`io`
   Detect formats, read arrays, iterate over sweeps and write volumes

:doc:`prd`
   Check site metadata, native gates, flags and volume products

:doc:`exchange`
   Move data between Py-ART, xradar and files

:doc:`compat`
   Access fields and coordinates through the built-in Radar class

:doc:`readers`
   Examine radial records, headers, split sweeps and codes


Geometry and algorithms
---------------------------------

:doc:`coordinates`
   Beam propagation, radar-relative coordinates and projections

:doc:`grid`
   Single-radar grids, composite reflectivity, echo tops and VIL

:doc:`network`
   Match observations in time, set up a grid and produce mosaics

:doc:`qc_interp`
   Check polarimetric moments and correct attenuation

:doc:`retrieve`
   Classify hydrometeors from polarimetric observations

:doc:`wind`
   Analyse Doppler rings, local winds and vertical profiles


Plots and the viewer
---------------------------------

:doc:`draw`
   Draw PPIs, RHIs, sections and winds, or select a colour scale

:doc:`display`
   Work with existing Matplotlib or Cartopy axes

:doc:`arrays`
   Plot arrays, style range rings and configure colour bars

:doc:`legacy`
   Maintain scripts using RadarGraph or VerticalSection

:doc:`web`
   Restrict local browsing and request metadata and images

:doc:`config`
   Check station metadata, missing codes and defaults

Version identification
------------------------

.. py:currentmodule:: pycwr

.. py:data:: __version__
   :no-index:

   Package version string. See :doc:`../installation` to check the version and the installed module path. With the full installation and ZG170, :download:`tables.py </examples/api/tables.py>` checks the package version, field units and mappings.

API and example inventory
----------------------------

:download:`Download the API inventory (CSV) </_static/api-coverage.csv>` to look up signatures, aliases, links to both languages and example scripts. Page paths are relative to the documentation root. The ``example`` column names a verified download on the linked page.

``called`` and ``read`` denote direct calls and reads. ``returned`` records an instance returned by another interface. ``present`` only confirms that an instance had the attribute. ``entered`` identifies the blocking viewer tested over HTTP. ``raised`` records an exception caught in the example. Entries marked ``protocol-fixture`` have been tested only with constructed records pending observations in those layouts.

.. toctree::
   :hidden:
   :maxdepth: 1

   io
   prd
   exchange
   compat
   readers
   coordinates
   grid
   network
   qc_interp
   retrieve
   wind
   draw
   display
   arrays
   legacy
   web
   config
