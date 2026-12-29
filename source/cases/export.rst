回读并核对两种导出文件
==================================

将 ZG170 站一次体扫分别写成压缩的 WSR-98D 和分组 NetCDF 文件，再逐层检查雷达反射率因子与径向速度。回读时按各自的导出方式选取参照数组。本次体扫的两个字段在全部 5 层上，原生距离轴与对齐后的距离轴恰好一致。

**资料**　`ZG170 站 WSR-98D 基数据 <https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD/e2e84ff12438ed4db7fbdad668aae8ac1ce446f9/Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2>`_，2026 年 3 月 29 日 06:48–06:49 UTC。CINRAD2NEXRAD 仓库未单列原始资料许可，再分发前请向提供方确认。

**运行**　按 :doc:`../installation` 安装含 xradar 和 NetCDF4 的完整依赖。将 :download:`export.py </examples/cases/export.py>` 与原始压缩文件放在同一可写目录，运行 ``python export.py``。脚本新建 ``ZG170-export`` 目录，若目录已存在会停止，避免覆盖之前的结果。

选择比较基准
----------------------

- ``to_wsr98d`` 根据 ``.bin.bz2`` 后缀启用 bzip2 压缩，压缩级别为 5。以 ``read_auto`` 回读后，分别取 ``dBZ`` 和 ``V`` 的原生距离坐标（``native``）。
- ``to_xradar`` 将两个参量放入同一扫描层的公共距离网格（``aligned``）。保存数据树后，用 xarray 按组回读 ``DBZ`` （dBZ）和 ``VR`` （m/s）。

.. literalinclude:: /examples/cases/export.py
   :language: python

回读结果
----------------------

``ZG170-copy.bin.bz2`` 回读得到 5 个扫描层、1,815 条径向。``ZG170.nc`` 中的 ``sweep_0`` 至 ``sweep_4`` 各含两个尺寸为 363 × 973 的数组。距离坐标单位为 m。上述两条路径的坐标、数值与缺测位置均与各自的参照数组一致。

本次核对限于这个样本的两个参量。比较 ``NaN`` 所在位置无法区分信号低于门限和距离折叠，也未验证其他参量、全部元数据或文件字节是否相同。换用其他资料时，还要检查编码量化精度和可表示范围。

参阅 :doc:`../save_data` 和 :doc:`../api/exchange`。
