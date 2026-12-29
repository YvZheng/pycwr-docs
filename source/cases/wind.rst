检验 VAD 反演的水平风
=========================================

在同一距离圈内，如果水平风近似均匀，径向速度随方位角的变化应接近一条正弦曲线。用南京站最低仰角、斜距 20 km 处的观测检验这一假设。

**资料**　`南京 Z9250 站 SAB 基数据 <https://raw.githubusercontent.com/uniquezhiyuan/PyRadar/f34cec2159539f44bf056b0ce6f79960cad7b3da/Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin>`_，2016 年 7 月 1 日 00:10–00:11 UTC。PyRadar 仓库未单列原始资料许可，再分发前请向提供方确认。

**运行**　按 :doc:`../installation` 安装 PyCWR 和 Matplotlib。将 :download:`wind.py </examples/cases/wind.py>` 与原文件放在同一目录，运行 ``python wind.py``。

.. figure:: /_static/cases/vad.png
   :width: 100%
   :alt: 20 km 距离圈的径向速度散点与一阶谐波拟合曲线，西南方向偏差较大。

   南京站 2016 年 7 月 1 日 00:10–00:11 UTC，标称仰角 0.5°。蓝点为实测径向速度（m/s），橙线为 VAD 拟合值。

由径向速度估计风分量
-------------------------------

速度方位显示法（VAD）在每个距离圈拟合一阶谐波。方位角 :math:`A` 从正北顺时针量取，仰角为 :math:`e`，:math:`u` 和 :math:`v` 分别为向东、向北的风分量，:math:`c` 是径向速度的常数项。

.. math::

   V_r = (u\sin A + v\cos A)\cos e + c

用 ``retrieve_vad`` 计算斜距 40 km 以内的各圈，再取 20 km 一圈。脚本根据反演分量重建径向速度，独立复算均方根误差。

.. literalinclude:: /examples/cases/wind.py
   :language: python

如何判断拟合质量
-----------------------------

370 条径向中有 361 条在该距离有效，方位角覆盖 356.1°。计算采用 Huber 迭代加权。反演的东向分量为 3.63 m/s，北向分量为 8.48 m/s，径向速度拟合的均方根误差为 3.03 m/s。

约 220°–250° 方位的观测值系统性高于拟合值。即使方位覆盖接近一周，单一水平风矢量仍难以描述局地变化。该例直接使用 ``V``，未做速度退模糊。解释残差前应检查速度模糊和非气象回波，不能将拟合结果当作站点地面风。

**参考**　Browning, K. A., and R. Wexler, 1968. The determination of kinematic properties of a wind field using Doppler radar. *Journal of Applied Meteorology*, **7**, 105–113.

参阅 :doc:`../VR` 和 :doc:`../api/wind`。
