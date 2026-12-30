安装
==============

第一次使用 PyCWR，建议先创建虚拟环境，再按需要选择一条安装命令。以下以 CPython 3.12 为例。若要跟着教程绘制第一张 PPI，选择包含 Matplotlib 的命令即可。

PyCWR 1.1.0 提供适用于 Linux（x86-64、ARM64）、Windows（x64、ARM64）和 macOS（Intel 和 Apple 芯片）的预编译安装包（wheel）。Windows ARM64 支持 CPython 3.11–3.15，其他平台支持 3.9–3.15。找不到匹配的 wheel 时，pip 会从源码编译，需要 C 编译器和 Python 头文件。

**macOS 和 Linux**

.. code-block:: bash

   python3 -m venv .venv
   source .venv/bin/activate

**Windows PowerShell**

.. code-block:: powershell

   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1

如果 PowerShell 不允许运行激活脚本，可以在同一窗口用变量保存虚拟环境中 Python 的路径。

.. code-block:: powershell

   $PythonExe = (Resolve-Path .\.venv\Scripts\python.exe).Path

随后将命令开头的 ``python`` 换成 ``& $PythonExe``，例如 ``& $PythonExe -m pip install pycwr==1.1.0 matplotlib``。即使切换到其他目录，命令仍会使用这个虚拟环境。

基础安装
------------------

读取基数据、计算雷达产品或反演风场，只需安装 PyCWR 基础包。

.. code-block:: bash

   python -m pip install pycwr==1.1.0

要绘制 :doc:`第一张 PPI <quickstart>` 或垂直剖面，请同时安装 Matplotlib。

.. code-block:: bash

   python -m pip install pycwr==1.1.0 matplotlib

全功能安装
------------------

绘制带地理底图的雷达图、启动本地查看器，或与其他雷达软件交换数据时，可用下面的命令安装完整依赖。

.. code-block:: bash

   python -m pip install "pycwr[full]==1.1.0"

在 Python 3.10 及以上版本中，``full`` 包含 Py-ART 和 xradar。若只需要某一项功能，也可单独安装相应的扩展包。

- 读写 NetCDF4 文件可用 ``python -m pip install "pycwr[netcdf]==1.1.0"``。
- 读取 ``.bz2`` 文件无需额外安装软件。要加快解压，可用 ``python -m pip install "pycwr[fast]==1.1.0"``。

检查安装
------------------

在刚才的虚拟环境中运行以下两条命令。第一条检查安装包之间的依赖关系，第二条检查能否导入两个数组读取接口，并显示 PyCWR 的版本和安装路径。

.. code-block:: bash

   python -m pip check
   python -I -c "import pycwr; from pycwr import read_array, iter_sweeps; print(pycwr.__version__, pycwr.__file__)"

确认版本为 ``1.1.0``，路径指向当前虚拟环境的 ``site-packages`` 目录。如果只打算用 PyCWR 处理资料，接下来就可以 :doc:`绘制第一张 PPI <quickstart>`。

导入失败时，用同一解释器重新安装，然后重启 Python 会话或 Jupyter 内核。

从源码安装
------------------

下载并解压 `v1.1.0 源码 <https://github.com/YvZheng/pycwr/archive/refs/tags/v1.1.0.zip>`_，在包含 ``pyproject.toml`` 和 ``setup.py`` 的目录运行 ``python -m pip install .``。

pip 会在隔离环境中安装编译所需的 NumPy、Cython 和 setuptools。若提示找不到 C 编译器或 ``Python.h``，请检查本机是否装有编译工具及对应 Python 版本的头文件。Linux 通常需要 C 开发工具和 Python 开发头文件，macOS 可用 Xcode 命令行工具，Windows 可用 Visual Studio C++ 生成工具。

重编译 Cython 扩展
------------------------------

修改 ``RadarGridC.pyx`` 或 ``_codes.pyx`` 后，重新执行本地安装命令即可。需要在源码树内调试时，先将 ``pyproject.toml`` 列出的构建依赖装入当前环境，再执行以下命令。

.. code-block:: bash

   python setup.py build_ext --inplace

构建发布产物
------------------

要为当前平台生成源码包和 wheel，在源码目录运行以下命令。

.. code-block:: bash

   python -m pip install build
   python -m build

安装包保存在 ``dist/`` 目录。分发前请核对 wheel 文件名中的 Python 版本和平台标签，并记录源码校验值。
