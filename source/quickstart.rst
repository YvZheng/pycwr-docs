绘制第一张 PPI
===========================

本例用 PyCWR 和 Matplotlib 绘制 ZG170 站最低仰角的雷达反射率因子平面位置显示图（PPI）。基数据采用天气雷达基数据标准格式（WSR-98D）。

1. 安装绘图环境
-----------------------------

按 :doc:`安装指南 <installation>` 创建并激活虚拟环境，再运行以下命令。

.. code-block:: bash

   python -m pip install pycwr==1.1.0 matplotlib

新建一个工作目录，用来保存基数据和图片。如果下载过 PyCWR 源码，请把工作目录放在源码目录之外。若 PowerShell 未激活虚拟环境，运行脚本时仍用 ``& $PythonExe`` 代替 ``python``。

2. 下载基数据并绘图
------------------------------

:download:`下载 first_ppi.py </examples/first_ppi.py>` 并保存到工作目录。在该目录运行 ``python first_ppi.py``，也可以把下面的代码复制到 Python 中运行。第一次运行时，脚本会从 CINRAD2NEXRAD 下载约 2.4 MiB 的压缩文件，并用 SHA-256 校验文件内容。保留这个文件，以后就能离线重绘。

.. literalinclude:: /examples/first_ppi.py
   :language: python

如果脚本下载失败，可手动将
`原始样本 <https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD/e2e84ff12438ed4db7fbdad668aae8ac1ce446f9/Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2>`_
保存到工作目录，保留原文件名，无需解压。资料提供方未单独说明使用许可，转发前请先征得同意。

3. 核对结果
-------------------------

第一行 ``5 1815`` 表示这次体积扫描有 5 层，共 1,815 条径向。第二行 ``(363, 973)`` 是首层反射率因子数组的形状，即 363 条径向，每条径向有 973 个距离库。

打开工作目录中的 ``ppi.png``，从图中心的雷达站向西北看，可以找到主要回波区。横轴向东、纵轴向北，单位均为 km。色标表示雷达反射率因子的对数值（dBZ）。

.. figure:: /_static/first_ppi.png
   :alt: ZG170 站首层反射率因子，回波主要分布在雷达西北方
   :width: 560px

   ZG170 站，2026 年 3 月 29 日 06:48 UTC。首层标称仰角 1.8°，各径向记录的仰角约为 1.73°。同心圆标示距站水平距离。

**换用自己的基数据**

保留脚本开头的导入语句，将 ``path`` 改为自己的文件路径。跳过样本下载和校验，直接执行 ``radar = read_auto(str(path))``。绘图前运行 ``radar.available_fields(sweep=0)``，确认首层有 ``dBZ`` 字段。

如果首层没有 ``dBZ``，可按 :doc:`读取基数据 <data_read>` 中的方法查看其他扫描层。更多绘图示例见 :doc:`gallery`。
