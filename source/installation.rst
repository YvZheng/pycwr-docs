安装
==============

以 CPython 3.12 为例。PyCWR 1.1.0 提供 Linux（x86-64、ARM64）、Windows（x64、ARM64）和 macOS（Intel 和 Apple 芯片）的 wheel。支持 CPython 3.9–3.15，Windows ARM64 从 3.11 起。

找不到匹配的 wheel 时，pip 会从源码编译，需要 C 编译器和 Python 头文件。先创建并激活虚拟环境，再选择下方一种安装方式。

**macOS 和 Linux**

.. code-block:: bash

   python3 -m venv .venv
   source .venv/bin/activate

**Windows PowerShell**

.. code-block:: powershell

   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1

若 PowerShell 禁止运行激活脚本，在同一窗口记录解释器路径。

.. code-block:: powershell

   $PythonExe = (Resolve-Path .\.venv\Scripts\python.exe).Path

后续命令里的 ``python`` 都改用 ``& $PythonExe``，例如 ``& $PythonExe -m pip install pycwr==1.1.0 matplotlib``。切换目录后仍会使用这个虚拟环境。

基础安装
------------------

只需读取基数据、计算雷达产品或反演风场时，安装核心依赖。

.. code-block:: bash

   python -m pip install pycwr==1.1.0

要绘制 :doc:`第一张 PPI <quickstart>` 或垂直剖面，请同时安装 Matplotlib。

.. code-block:: bash

   python -m pip install pycwr==1.1.0 matplotlib

全功能安装
------------------

绘制地图、使用本地查看器或与其他雷达软件交换资料时，安装完整依赖。

.. code-block:: bash

   python -m pip install "pycwr[full]==1.1.0"

Python 3.10 及以上的完整安装包含 Py-ART 和 xradar。只需要 NetCDF4 而无需绘图时，可用 ``python -m pip install "pycwr[netcdf]==1.1.0"``。标准库已支持 bzip2 读写，需要加速解压时可用 ``python -m pip install "pycwr[fast]==1.1.0"``。

检查安装
------------------

保持虚拟环境激活，切换到源码树之外的可写目录。检查依赖、导入路径和两个数组读取接口。

.. code-block:: bash

   python -m pip check
   python -I -c "import pycwr; from pycwr import read_array, iter_sweeps; print(pycwr.__version__, pycwr.__file__)"

版本应为 ``1.1.0``，路径应指向当前虚拟环境的 ``site-packages``。

导入失败时，用同一解释器重新安装，然后重启 Python 会话或 Jupyter 内核。

从源码安装
------------------

下载并解压 `v1.1.0 源码 <https://github.com/YvZheng/pycwr/archive/refs/tags/v1.1.0.zip>`_，在包含 ``pyproject.toml`` 和 ``setup.py`` 的目录运行 ``python -m pip install .``。

pip 在隔离环境中安装构建所需的 NumPy、Cython 和 setuptools。若编译时找不到 C 编译器或 ``Python.h``，请检查本机开发工具及其与 Python 版本的匹配情况。Linux 通常需要 C 开发工具和 Python 开发头文件，macOS 可用 Xcode 命令行工具，Windows 可用 Visual Studio C++ 生成工具。

重编译 Cython 扩展
------------------------------

修改 ``RadarGridC.pyx`` 或 ``_codes.pyx`` 后，重新执行本地安装命令即可。需要在源码树内调试时，先将 ``pyproject.toml`` 列出的构建依赖装入当前环境，再执行以下命令。

.. code-block:: bash

   python setup.py build_ext --inplace

构建发布产物
------------------

要在同一平台上复现实验，可在源码目录构建源码包和 wheel。

.. code-block:: bash

   python -m pip install build
   python -m build

构建产物保存在 ``dist/``。记录源码校验值、解释器版本和平台，核对 wheel 的平台与 Python 标签。
