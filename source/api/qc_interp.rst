双偏振质量控制
======================

.. raw:: html

   <span id="qc-api"></span>

以下函数位于 ``pycwr.qc``。订正前先核实雷达波段、库距和相位连续性。缺测值用 NaN 表示，布尔掩码中 ``True`` 的含义随函数而定。

:download:`下载 qc.py </examples/api/qc.py>` ，在 :doc:`快速入门 <../quickstart>` 的 ZG170 文件所在目录运行。各段代码按顺序执行，均使用首层 X 波段资料。

.. py:currentmodule:: pycwr.qc

单层数组与体积扫描
----------------------

.. py:function:: run_dualpol_qc(ref, zdr=None, phidp=None, kdp=None, rhohv=None, snr=None, dr=0.075, band='C', use_existing_kdp=True, clear_air_mode='label', clear_air_max_ref=15.0, clear_air_max_rhohv=0.97, clear_air_max_phidp_texture=10.0, clear_air_max_snr=20.0)

   在单个扫描层上筛选气象回波，去除孤立斑点，再用比差分相位估算双程衰减。推荐输入形状为（径向数，距离库数），最后一维沿斜距递增。

   .. list-table::
      :header-rows: 1
      :widths: 33 67

      * - 参数
        - 类型与约定
      * - ``ref``、``zdr``
        - 同网格的实数数组。雷达反射率因子（dBZ）必需，差分反射率（dB）可选。
      * - ``phidp``、``kdp``
        - 差分相位（°）与比差分相位（°/km）数组。至少提供其一。布尔参数 ``use_existing_kdp`` 默认为真，优先使用已有的整幅 KDP。设为假时必须提供相位。
      * - ``rhohv``、``snr``
        - 可选的相关系数（无量纲）与信噪比（dB）数组。
      * - ``dr``、``band``
        - 正浮点库距（km）与波段字符串 ``'S'``、``'C'`` 或 ``'X'``。默认库距 0.075 km，默认波段为 C。
      * - ``clear_air_mode``
        - ``'label'`` 标记疑似晴空回波，``'mask'`` 还在去除孤立斑点前剔除它们，``'ignore'`` 不计算该诊断。
      * - ``clear_air_max_*``
        - 四个上限依次为反射率因子（dBZ）、相关系数、相位纹理（°）和信噪比（dB）。规则同 ``build_clear_air_mask``。

   返回字典，各数组与 ``ref`` 同形。``meteo_mask``、``clear_air_mask``、``qc_mask`` 分别标记气象回波候选、疑似晴空回波和最终保留的距离库。``phidp_smooth`` 与 ``phidp_texture`` 以度为单位。``kdp_used`` 为实际使用的比差分相位。``ref_corrected`` （dBZ）、``zdr_corrected`` （dB）、``pia`` 和 ``pia_zdr`` （dB）在质控未通过处为 NaN。

.. py:function:: apply_dualpol_qc(prd, sweeps=None, inplace=False, band='C', use_existing_kdp=True, clear_air_mode='label', clear_air_max_ref=15.0, clear_air_max_rhohv=0.97, clear_air_max_phidp_texture=10.0, clear_air_max_snr=20.0)

   ``prd`` 为 :doc:`PRD 体扫 <prd>`。``sweeps`` 为从 0 起的层号序列，省略时处理所有层。默认返回深复制的 PRD。布尔参数 ``inplace=True`` 直接修改并返回原对象。其余选项同 ``run_dualpol_qc``。

   函数在各层的对齐网格上读取 ``dBZ``、``KDP`` 或 ``PhiDP``，并使用已有的 ``ZDR``、``CC``、``SNRH``。库距取 ``range`` 相邻差值的中位数，至少需要两个距离库。结果写入 ``Zc``、``ZDRc``、``KDPc``、``PIA``、``PIA_ZDR``、``PhiDP_smooth``、``PhiDP_texture``、``METEO_MASK``、``CLEAR_AIR_MASK`` 和 ``QC_MASK``。已选层的同名字段会被替换。

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 3-14

此例保留 64 663 个距离库，但只有 63 440 个具有有效的积分衰减量。通过回波筛选而 KDP 缺测时，``Zc`` 仍保留输入值。统计实际有衰减估计的区域时应检查 ``PIA`` 的有效性。

三维组网
-------------

.. raw:: html

   <span id="pycwr.interp.select_radar_files"></span><span id="pycwr.interp.radar_network_3d_to_netcdf"></span>

跨站合成前分别检查各站资料的质量、时间和扫描策略。``select_radar_files``、``run_radar_network_3d`` 与 ``radar_network_3d_to_netcdf`` 的选时、插值和输出参数见 :doc:`network`。

相位平滑与局地估计
----------------------

以下三个函数输入实数数组，沿最后一维处理，输出同形的浮点数组。窗口以距离库数计，须为正整数，偶数自动加 1。窗口边缘补 NaN，统计时忽略缺测库。

.. py:function:: smooth_phidp(phidp, mask=None, median_window=5, fit_window=7, enforce_monotonic=True)

   ``phidp`` 为差分相位（°）。``mask`` 为可选布尔数组，真值对应参与计算的库。先用 ``median_window`` 库中值滤波，再用 ``fit_window`` 库滑动平均。默认 ``enforce_monotonic=True``，将连续有效段约束为非递减。输出单位为度。

   平滑可填入邻近的缺测库，不能消除相位折返。冰相粒子等造成的真实负相位梯度也可能被单调约束抑制。

.. py:function:: kdp_from_phidp(phidp_smooth, dr, fit_window=7)

   对平滑相位 ``phidp_smooth`` （°）在 ``fit_window`` 库内作最小二乘直线拟合。距离库须等间隔，``dr`` 为正浮点数（km）。输出为沿斜距的相位斜率的一半（°/km）。窗口内不足两个有效点时返回 NaN。

.. py:function:: phidp_texture(phidp, window=7)

   返回 ``phidp`` 在 ``window`` 库内的总体标准差（°）。质控流程以平滑相位作为输入。比较纹理阈值时应使用相同库距和窗口。

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 17-21

此处取约 344° 方位、斜距 7.275–37.575 km 的 405 个连续距离库。平滑后相位纹理的第 95 百分位数为 0.319°。

回波筛选
------------

.. py:function:: build_meteo_mask(ref, rhohv=None, phidp_texture=None, snr=None, min_ref=0.0, min_rhohv=0.85, max_phidp_texture=20.0, min_snr=3.0)

   输入 ``ref`` 及同网格的可选数组 ``rhohv``、``phidp_texture``、``snr``。返回同形布尔数组。真值要求各已提供参量均有限，并同时满足反射率因子 ≥ ``min_ref`` （dBZ）、相关系数 ≥ ``min_rhohv``、相位纹理 ≤ ``max_phidp_texture`` （°）和信噪比 ≥ ``min_snr`` （dB）。阈值为浮点数，未提供的参量不参与判断。

.. py:function:: build_clear_air_mask(ref, rhohv=None, phidp_texture=None, snr=None, max_ref=15.0, max_rhohv=0.97, max_phidp_texture=10.0, max_snr=20.0)

   输入类型和单位同上。以 ``max_ref``、``max_rhohv``、``max_phidp_texture``、``max_snr`` 为含端点的上限，返回疑似晴空回波的同形布尔数组。除 ``ref`` 外至少需要一项启用的诊断量，否则全为假。该标记可能包含弱降水回波。

.. py:function:: despeckle_mask(mask, min_size=9, connectivity=8)

   在布尔数组 ``mask`` 中保留至少含 ``min_size`` 个真值的连通区域，返回同形布尔数组。二维网格上整数 ``connectivity`` 取 4（共边）或 8（共边或共角）。首末径向不会循环相连。

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 24-28

气象回波候选和疑似晴空回波可以重叠。显式排除后再去除孤立斑点，剩余 62 489 个距离库。

衰减与差分衰减
------------------

.. py:function:: resolve_kdp_coefficients(band='C', gamma=None, beta=None)

   根据波段字符串 ``band`` 返回一对浮点系数（γ，β），单位 dB/°。默认值分别为 S 波段（0.02，0.002）、C 波段（0.08，0.02）和 X 波段（0.28，0.04）。可用浮点数 ``gamma``、``beta`` 覆盖。这些经验系数须结合波长、降水类型和温度评估。

.. py:function:: pia_from_kdp(kdp, dr, gamma=0.08, mask=None, clip_negative=True)

   对比差分相位数组 ``kdp`` （°/km）逐径向积分。``dr`` 为正浮点库距（km），``gamma`` 为比衰减系数与 KDP 的比例系数。每库累加 2 γ KDP Δr，含当前库，输出同形浮点数组（dB）。

   默认布尔参数 ``clip_negative=True`` 将负 KDP 按零积分。遇到非有限值或布尔数组 ``mask`` 中的假值，输出 NaN 并中断积分，下一有效段从零重新累积。缺测段前的路径损耗不会带入后段。

.. py:function:: correct_attenuation_kdp(ref, kdp, dr, zdr=None, gamma=0.08, beta=0.02, mask=None)

   ``ref``、``kdp``、可选的 ``zdr`` 和 ``mask`` 采用同一距离网格。``dr``、``gamma``、``beta`` 的单位同上。函数将负 KDP 按零积分，分别用 γ、β 订正反射率因子和差分反射率。

   返回四个同形浮点数组组成的元组，依次为订正反射率因子（dBZ）、双程衰减（dB）、订正差分反射率（dB）和双程差分衰减（dB）。没有 ``zdr`` 时后两项均为 NaN。不能订正处保留输入场数值，相应衰减量为 NaN。

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 31-37

单偏振算法
------------

.. py:function:: correct_attenuation_HB(Ref, a=0.000167, b=0.7, gate_length=0.075, thrs=59)

   Hitschfeld–Bordan 递推法。``Ref`` 是以距离为最后一维的反射率因子数组（dBZ）。浮点参数 ``a``、``b`` 定义比衰减 k = a Zᵇ，其中 Z 为线性反射率因子（mm⁶ m⁻³），k 以 dB/km 表示。``gate_length`` 是正浮点库距（km）。

   返回订正反射率因子（dBZ）和双程路径衰减（dB）两个同形数组。每库使用此前各库的累积衰减。订正值超过浮点阈值 ``thrs`` （dBZ）时，该库至当前连续段末尾均置为 NaN。遇缺测库后重置。强衰减时误差会沿径向放大。

.. py:function:: correct_attenuation(ref, wavelength='C', rscale=0.075)

   兼容接口。``ref`` 为二维反射率因子数组（dBZ），``wavelength`` 为波段字符串，``rscale`` 为正浮点库距（km）。由 Z = 200 R¹·⁶ 估计雨强 R（mm/h），仅累加超过 4 dBZ 的贡献。缺测库不增加衰减，也不清零此前累计值。

   返回订正场（dBZ）和无量纲质量指数两个同形数组。累计衰减从 1 dB 增至 5 dB 时，指数由 1 线性降至 0。第二项不能当成路径积分衰减。

.. literalinclude:: /examples/api/qc.py
   :language: python
   :lines: 40-42

上例只演示两种算法的调用。应用前需独立校验系数。单偏振接口及 ``pia_from_kdp`` 收到含多个 ``range`` 坐标值的 DataArray 时，会按米读取坐标并以相邻差的中位数推算库距。传入 NumPy 数组时须自行给出正确的库距。

依据与相关页面
-----------------

.. py:data:: QC_REFERENCE_NOTES

   字典，按文献键提供回波筛选的参考资料。默认阈值是软件参数，应结合雷达噪声、库距和观测目的检验。

- Hitschfeld, W. & J. Bordan (1954). Errors inherent in the radar measurement of rainfall at attenuating wavelengths. *Journal of Meteorology*, 11, 58–67.
- 双偏振测量、相位和衰减的物理意义见 :doc:`../glossary`。体扫订正与字段选择见 :doc:`../PIA` 和 :doc:`../select_data`。
