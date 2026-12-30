回读并核对两种导出文件
==================================

导出后，距离库的位置、观测值和缺测位置是否都保留了？下面把 ZG170 站的一次体扫分别保存为压缩的天气雷达基数据标准格式（WSR-98D）文件和分组 NetCDF 文件，再逐层核对雷达反射率因子和径向速度。

**资料**　`ZG170 站天气雷达基数据（标准格式 WSR-98D） <https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD/e2e84ff12438ed4db7fbdad668aae8ac1ce446f9/Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2>`_，2026 年 3 月 29 日 06:48–06:49 UTC。CINRAD2NEXRAD 仓库未单列原始资料许可，再分发前请向提供方确认。

**运行**　按 :doc:`../installation` 安装含 xradar 和 NetCDF4 的完整依赖。将 :download:`export.py </examples/cases/export.py>` 与原始压缩文件放在同一可写目录，运行 ``python export.py``。脚本新建 ``ZG170-export`` 目录，若目录已存在会停止，避免覆盖之前的结果。

选择比较基准
----------------------

- ``to_wsr98d`` 根据 ``.bin.bz2`` 后缀启用 bzip2 压缩，脚本将压缩级别设为 5。用 ``read_auto`` 重新读取文件后，按 ``native`` 模式比较 ``dBZ`` 和 ``V``，分别使用各自的原始距离坐标。
- ``to_xradar`` 将同一扫描层的两个参量放在公共距离网格上。用 xarray 逐组读取 ``DBZ`` （dBZ）和 ``VR`` （m/s）后，与原体扫中按 ``aligned`` 模式取出的数组比较。

.. literalinclude:: /examples/cases/export.py
   :language: python

回读结果
----------------------

``ZG170-copy.bin.bz2`` 包含 5 个扫描层、1,815 条径向。``ZG170.nc`` 的 ``sweep_0`` 至 ``sweep_4`` 每组各有两个 363 × 973 的数组。两种文件的距离坐标（m）、观测值和缺测位置均与相应的参照数组一致。这份资料中，两个参量在全部 5 层的原生距离轴都恰好与对齐后的距离轴相同。

本例只核对这两个参量。信号低于门限和距离折叠都可能显示为 ``NaN``，仅凭缺测位置无法区分。其他参量、完整元数据和文件字节未作比较。换用其他资料时，还要检查编码的量化精度和可表示范围。

参阅 :doc:`../save_data` 和 :doc:`../api/exchange`。
