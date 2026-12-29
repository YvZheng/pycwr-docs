双偏振质控与水凝物分类
===================================

质控保留的每个距离库都能做衰减订正吗？用 ZG170 站最低仰角的 X 波段观测，分别统计质控保留、路径积分衰减有效和水凝物分类的距离库。

**资料**　`ZG170 站 WSR-98D 基数据 <https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD/e2e84ff12438ed4db7fbdad668aae8ac1ce446f9/Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2>`_，2026 年 3 月 29 日 06:48 UTC。CINRAD2NEXRAD 仓库未单列原始资料许可，再分发前请向提供方确认。

**运行**　按 :doc:`../installation` 安装 PyCWR 和 Matplotlib。将 :download:`polarimetry.py </examples/cases/polarimetry.py>` 与原始压缩文件放在同一目录，运行 ``python polarimetry.py``。

.. figure:: /_static/cases/classification.png
   :width: 100%
   :alt: ZG170 站西北方向的水凝物分类局部图，绿色和青色区域分别标为雨和干雪聚合体。

   ZG170 站，2026 年 3 月 29 日 06:48 UTC，仰角 1.8°。横轴向东、纵轴向北，单位为 km。颜色表示类别，图例编号无量纲。

检查衰减订正
-----------------------

文件头记录的频率为 9.464 GHz，选用 ``band="X"``。首层有 363 条径向，每条 973 个距离库，库距 75 m。
默认流程优先使用文件中的比差分相位 ``KDP`` （°/km），在连续有效段内累加双程路径积分衰减（PIA）。每库增量为 :math:`2\gamma\max(K_{DP},0)\,\Delta r`，本例 :math:`\gamma` 为 0.28 dB/°，:math:`\Delta r` 为 0.075 km。遇到无效库后重新累计。

.. literalinclude:: /examples/cases/polarimetry.py
   :language: python

77,932 个库的 ``dBZ`` 有数值，``QC_MASK`` 保留 64,663 个，其中 63,440 个有有效的 ``PIA``，中位数为 1.91 dB。另有 1,223 个库缺少有效的 ``KDP``，这些库的 ``Zc`` 仍等于输入的 ``dBZ``。因此，用 ``Zc`` 评估订正量时还应检查 ``PIA``。

质控保留的距离库中有 3,469 个的相关系数 ``CC`` 大于 1，超出了理论范围。使用这批资料做定量分析前，应核对估算方法、标定及资料编码。

解释分类结果
-----------------------

本例在质控后分类，优先使用 ``Zc``、``ZDRc`` 和 ``KDPc``，未输入温度场。分类程序按可用参量的模糊隶属度评分，``HCL`` 取最高得分对应的类别，``HCL_CONF`` 记录最高得分，未经概率校准。

图中冰晶（3）与竖直冰晶（6）同色，低密度霰（7）与高密度霰（8）也同色。区分这两组类别时，请读取 ``HCL`` 的数值。

整层有 30,981 个库归为雨（2），14,054 个归为干雪聚合体（4）。图中只显示部分范围。库数不代表地面降水面积，判别冰相粒子还需结合波束高度、温度廓线和其他观测。

参阅 :doc:`../api/qc_interp`、:doc:`../api/retrieve` 和 :doc:`../HC`。
