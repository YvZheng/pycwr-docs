Installation
=================

The examples use CPython 3.12. PyCWR 1.1.0 wheels cover CPython 3.9–3.15 on Linux (x86-64 and ARM64), Windows x64 and macOS (Intel and Apple silicon). Windows ARM64 starts at Python 3.11.

When no wheel matches, pip builds from source and requires a C compiler and Python headers. Create and activate a virtual environment, then choose one installation command below.

**macOS and Linux**

.. code-block:: bash

   python3 -m venv .venv
   source .venv/bin/activate

**Windows PowerShell**

.. code-block:: powershell

   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1

If PowerShell blocks activation scripts, save the interpreter path in the same session.

.. code-block:: powershell

   $PythonExe = (Resolve-Path .\.venv\Scripts\python.exe).Path

Use ``& $PythonExe`` wherever the instructions say ``python``, for example ``& $PythonExe -m pip install pycwr==1.1.0 matplotlib``. This keeps the same interpreter after a change of directory.

Core installation
-------------------------

For reading volumes, computing products or retrieving winds, install the core dependencies.

.. code-block:: bash

   python -m pip install pycwr==1.1.0

To plot your :doc:`first PPI <quickstart>` or a vertical section, include Matplotlib in the installation.

.. code-block:: bash

   python -m pip install pycwr==1.1.0 matplotlib

Full installation
-------------------------

Install the full set of dependencies for maps, the local viewer and data exchange with other radar software.

.. code-block:: bash

   python -m pip install "pycwr[full]==1.1.0"

On Python 3.10 and later this includes Py-ART and xradar. To add only NetCDF4, use ``python -m pip install "pycwr[netcdf]==1.1.0"``. The standard library handles bzip2 input and output. Use ``python -m pip install "pycwr[fast]==1.1.0"`` for accelerated decompression.

Check the installation
------------------------------

Keep the virtual environment active and change to a writable directory outside the source tree. Check dependencies, the import path and the two array readers.

.. code-block:: bash

   python -m pip check
   python -I -c "import pycwr; from pycwr import read_array, iter_sweeps; print(pycwr.__version__, pycwr.__file__)"

Expect version ``1.1.0`` and a path inside the active environment’s ``site-packages`` directory.

If the import fails, reinstall with the same interpreter and restart your Python session or Jupyter kernel.

Install from source
-------------------------

Extract the `v1.1.0 source archive <https://github.com/YvZheng/pycwr/archive/refs/tags/v1.1.0.zip>`_ and run ``python -m pip install .`` in the directory containing ``pyproject.toml`` and ``setup.py``.

pip installs NumPy, Cython and setuptools in an isolated build environment. If the build fails to find a C compiler or ``Python.h``, check your development tools and Python headers. Use your distribution’s C and Python development packages on Linux, Xcode Command Line Tools on macOS or Visual Studio C++ Build Tools on Windows.

Rebuild Cython extensions
------------------------------------

After changing ``RadarGridC.pyx`` or ``_codes.pyx``, repeat the installation. To debug inside the source tree, install the build requirements from ``pyproject.toml`` in the active environment and run

.. code-block:: bash

   python setup.py build_ext --inplace

Build distributions
-------------------------

To reproduce the analysis on a compatible system, build a source distribution and wheel from the source directory.

.. code-block:: bash

   python -m pip install build
   python -m build

The files are in ``dist/``. Record the source checksum, interpreter version and platform. Check the wheel’s Python and platform tags before installing it on another system.
