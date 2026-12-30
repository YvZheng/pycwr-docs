检验 VAD 反演的水平风
=========================================

如果同一距离圈上的水平风近似均匀，径向速度随方位角的变化应接近正弦曲线。下面用南京站最低仰角、斜距 20 km 处的观测估计水平风，并对照散点图检查哪些方位的实测值偏离拟合曲线。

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

用 ``retrieve_vad`` 反演斜距 40 km 以内各距离圈的水平风。距离坐标 ``range`` 的单位是米，因此用 ``range=20000`` 选取 20 km 距离圈上的实测径向速度。脚本将这一圈的风分量和常数项代回上式，计算拟合值与实测值的均方根误差，再与程序返回的 ``fit_rmse`` 核对。

.. literalinclude:: /examples/cases/wind.py
   :language: python

如何判断拟合质量
-----------------------------

20 km 距离圈上，370 条径向中有 361 条提供了有效的速度观测，方位角覆盖 356.1°。采用 Huber 迭代加权拟合，得到东向风分量 3.63 m/s、北向风分量 8.48 m/s。拟合径向速度的均方根误差为 3.03 m/s。

在西南方向（方位角约 220°–250°），蓝点大多落在橙线上方。虽然观测几乎覆盖一整圈，用同一个水平风矢量仍难以解释这一区间的速度变化。

本例直接使用 ``V``，未做速度退模糊。解释残差前应先检查速度模糊和非气象回波。反演的风分量代表该距离圈上的整体风况，不能代替雷达站的地面风观测。

**参考**　Browning, K. A., and R. Wexler, 1968. The determination of kinematic properties of a wind field using Doppler radar. *Journal of Applied Meteorology*, **7**, 105–113.

参阅 :doc:`../VR` 和 :doc:`../api/wind`。
