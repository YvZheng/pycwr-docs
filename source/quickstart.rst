绘制第一张 PPI
===========================

用 ZG170 站一次体积扫描的最低仰角观测，绘制雷达反射率因子平面位置显示图（PPI）。本例只需 PyCWR 和 Matplotlib。

1. 安装绘图环境
-----------------------------

先按 :doc:`installation` 创建并激活虚拟环境。

.. code-block:: bash

   python -m pip install pycwr==1.1.0 matplotlib

切换到源码目录之外的可写目录。在 PowerShell 中若未激活虚拟环境，请继续使用安装时的 ``& $PythonExe`` 运行脚本。

2. 下载基数据并绘图
------------------------------

:download:`下载 first_ppi.py </examples/first_ppi.py>`，在当前目录运行 ``python first_ppi.py``，也可将以下代码复制到 Python。脚本首次运行时从 CINRAD2NEXRAD 下载约 2.4 MiB 的压缩基数据并核验 SHA-256。保留样本文件即可离线重绘。

.. literalinclude:: /examples/first_ppi.py
   :language: python

如果无法访问下载地址，可手动保存
`原始样本 <https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD/e2e84ff12438ed4db7fbdad668aae8ac1ce446f9/Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2>`_
到当前工作目录，保留原文件名和压缩格式。原始观测未单列使用许可，再分发前请向提供方确认。

3. 核对结果
-------------------------

终端应显示 ``5 1815`` 和 ``(363, 973)``。这次体积扫描共 5 层、1,815 条径向。首层有 363 条径向，每条含 973 个距离库。

在当前工作目录打开 ``ppi.png``。雷达位于图中心，横轴向东、纵轴向北，单位均为 km。色标表示雷达反射率因子的对数值（dBZ）。

.. figure:: /_static/first_ppi.png
   :alt: ZG170 站首层反射率因子，回波主要分布在雷达西北方
   :width: 560px

   ZG170 站，2026 年 3 月 29 日 06:48 UTC。首层标称仰角 1.8°，各径向记录的仰角约为 1.73°。同心圆标示距站水平距离。

要绘制自己的体扫，保留导入语句，把 ``path`` 设为基数据路径，跳过样本下载和校验，从 ``radar = read_auto(str(path))`` 继续。先用 ``radar.available_fields(sweep=0)`` 确认首层含 ``dBZ``。

继续阅读 :doc:`data_read` 或 :doc:`gallery`。
