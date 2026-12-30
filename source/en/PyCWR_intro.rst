Introduction
=========================

PyCWR is a Python library for Chinese weather radar base data. Read a volume with ``read_auto`` to inspect reflectivity, radial velocity and polarimetric variables sweep by sweep. Start with :doc:`installation` and :doc:`quickstart`.

From observations to products
-----------------------------------------------

The WSR-98D, SAB, CC, SC and PA readers return a ``PRD`` volume. Each sweep is an xarray dataset with radar fields and coordinates for time, azimuth, elevation and slant range.

For gate-by-gate comparisons of reflectivity and radial velocity, align both fields to a common range axis. To retain distant echoes, check the :doc:`native reflectivity gates <data_structure>` first. Quality control and attenuation correction produce separate fields for comparison with the measurements.

Save gridded products as NetCDF. For data exchange, convert the volume to a Py-ART or xradar object, or export it to WSR-98D, SAB or NEXRAD Level II when the target format can represent the data.

Choose a workflow
-----------------------------

- Check file formats, site metadata and available measurements in :doc:`data_read` and :doc:`select_data`.
- Compare echoes at different elevations in the :doc:`gallery` or the :doc:`GUI`.
- Estimate path-integrated attenuation and identify hydrometeors with :doc:`PIA` and :doc:`HC`.
- Compute composite reflectivity, echo tops and vertically integrated liquid with :doc:`CR` and :doc:`interp`.
- Estimate horizontal winds from a single radar in :doc:`VR`.
- Choose an output format or check parameters in :doc:`save_data` and :doc:`api/index`.

Reading radar displays
--------------------------------

A :doc:`PPI <quickstart>` shows measurements at one nominal elevation. The beam centre usually rises with range. A measured RHI scans through elevations at a nearly fixed azimuth.

.. figure:: /_static/cases/transect.png
   :width: 100%
   :alt: Vertical section from southwest to northeast across Nanjing with a gap above the radar.

   Nanjing, 1 July 2016, 00:10–00:16 UTC. The :doc:`section <gallery>` crosses the radar from southwest to northeast. Colour shows reflectivity (dBZ). Both distance from the start and altitude above mean sea level are in km.

The gap above the radar reflects the highest elevation sampled. An :doc:`observed RHI <cases/rhi>` instead follows the antenna through a range of elevations at nearly constant azimuth.

A :doc:`CAPPI <CAPPI_product>` interpolates between elevations to show echoes at a specified altitude.

In a :doc:`hydrometeor classification plot <cases/polarimetry>`, colours identify discrete classes. Check each class ID against the legend.

Project information
----------------------

.. image:: /_static/NJIAS.png
   :alt: Nanjing Joint Institute for Atmospheric Sciences (NJIAS)
   :width: 366px

Yu Zheng and the PyCWR community maintain this project. View the source and report issues on `GitHub <https://github.com/YvZheng/pycwr>`_.
