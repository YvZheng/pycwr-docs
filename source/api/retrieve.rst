水凝物分类
==============

.. raw:: html

   <span id="api"></span>

``pycwr.retrieve`` 提供基于模糊隶属函数的暖季水凝物分类。算法按雷达波段选择参数表，给出每个距离库得分最高的类别。解释结果时，应同时检查亮带位置、温度廓线和输入资料质量。

:download:`下载 hid.py </examples/api/hid.py>` ，按顺序在 :doc:`快速入门 <../quickstart>` 的 ZG170 样本目录运行。首层示例使用原始观测，没有匹配的温度廓线。输出用于核对分类过程，不能据此确认粒子相态。

.. py:currentmodule:: pycwr.retrieve

逐库分类
------------

.. py:function:: classify_hydrometeors(dBZ=None, ZDR=None, KDP=None, CC=None, LDR=None, T=None, method='hybrid', band='C', weights=None, return_scores=False, return_confidence=False)

   按同一位置的雷达参量计算类别。以 ``dBZ`` 数组的形状为准，其余输入须能广播到该形状。缺测值用 NaN 表示。

   .. list-table::
      :header-rows: 1
      :widths: 31 69

      * - 参数
        - 类型与含义
      * - ``dBZ``
        - 必需的雷达反射率因子实数数组（dBZ）。缺测库不分类。
      * - ``ZDR``、``KDP``、``CC``、``LDR``
        - 至少提供一个实数数组。依次为差分反射率（dB）、比差分相位（°/km）、相关系数（无量纲）和线性退偏振比（dB）。
      * - ``T``
        - 逐库温度（°C），可省略。省略时不使用温度约束。
      * - ``method``、``band``
        - 组合方法字符串 ``'hybrid'`` 或 ``'linear'``，波段字符串 ``'S'``、``'C'`` 或 ``'X'``。
      * - ``weights``
        - 按参数名覆盖权重的字典。``dBZ``、``ZDR``、``KDP``、``CC``、``LDR``、``T`` 的默认值依次为 1.5、0.8、1.0、0.8、0.5、0.4。负权重按零处理。
      * - ``return_scores``、``return_confidence``
        - 布尔值。分别请求全部类别得分和最高得分，默认均关闭。

   ``'hybrid'`` 对有效双偏振参量的隶属度作加权平均，再乘反射率因子隶属度。若提供有效温度且温度权重大于零，再乘温度隶属度。此模式下反射率因子始终参与，温度权重只控制是否使用温度。``'linear'`` 对所有可用且权重为正的参量求加权平均，某些库可能仅有反射率因子参与。

   默认返回与 ``dBZ`` 同形的 float32 类别数组，编号 1–10，未分类为 NaN。请求附加结果时返回元组，先是类别数组，再按请求依次附加得分数组（末尾新增长度为 10 的类别维）和同形最高得分数组。最高得分没有经过概率校准。未分类库应按类别数组识别。

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 3-13

结果的形状为 ``(363, 973)`` 和 ``(363, 973, 10)``，共有 69 681 个距离库得到分类。``scores[..., 0]`` 对应编号 1。

类别字典 HCL
----------------

.. py:data:: HYDROMETEOR_CLASSES

   按编号排列的英文类别名称元组。编号从 1 起，元组下标从 0 起。

.. py:data:: HYDROMETEOR_CLASS_IDS

   将英文类别名称映射到整数编号的字典。使用外部分类资料前需核对其编码方案。

.. py:function:: available_hydrometeor_classes()

   返回 ``HYDROMETEOR_CLASSES``。可用于生成图例。

.. py:function:: hydrometeor_class_name(class_id)

   输入整数 ``class_id``，返回英文类别名字符串。编号超出 1–10 时抛出 ``ValueError``。

.. list-table::
   :header-rows: 1
   :widths: 12 35 53

   * - 编号
     - 中文名称
     - 返回值
   * - 1
     - 毛毛雨
     - Drizzle
   * - 2
     - 雨
     - Rain
   * - 3
     - 冰晶
     - Ice Crystals
   * - 4
     - 干雪聚合体
     - Dry Aggregates Snow
   * - 5
     - 湿雪
     - Wet Snow
   * - 6
     - 竖直冰晶
     - Vertical Ice
   * - 7
     - 低密度霰
     - Low-Density Graupel
   * - 8
     - 高密度霰
     - High-Density Graupel
   * - 9
     - 冰雹
     - Hail
   * - 10
     - 大水滴
     - Big Drops

PyCWR 的默认分类色标中，3 与 6 同色，7 与 8 同色。9 借用了 QX/T 836—2026 表 15 的“未知”色，类别编号仍指冰雹。判读以类别编号为准，空间重采样时避免对编号作线性插值。

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 16-19

扫描层与 PRD
-----------------

.. raw:: html

   <span id="pycwr.core.NRadar.PRD.classify_hydrometeors"></span><span id="pycwr.core.NRadar.PRD.add_hydrometeor_classification"></span>

.. py:function:: classify_sweep_hydrometeors(sweep_dataset, band='C', method='hybrid', weights=None, temperature=None, profile_height=None, profile_temperature=None, radar_altitude=0.0, height_reference='asl', return_scores=False, return_confidence=False, field_map=None)

   对一个 ``xarray.Dataset`` 扫描层分类。``band``、``method``、``weights`` 及两个输出开关与逐库函数相同。默认按字段优先选择 ``Zc``、``ZDRc``、``KDPc``，仅在字段不存在时使用 ``dBZ``、``ZDR``、``KDP``。通过 ``field_map`` 字典指定候选字段名序列，例如 ``{"dBZ": ("dBZ",)}``。

   可直接传入与回波场同网格的温度数组 ``temperature`` （°C），或成对传入 ``profile_height`` 和 ``profile_temperature``。后者根据扫描层 ``z`` 坐标插值，``radar_altitude`` 与 ``height_reference`` 见下文。两种输入方式互斥。

   返回字典，含 ``hcl``，按请求增加 ``scores``、``confidence``。若提供温度信息，还返回 ``temperature``。各值为 float32 数组，形状同逐库分类结果。

.. py:function:: apply_hydrometeor_classification(prd, sweeps=None, inplace=False, band='C', method='hybrid', weights=None, temperature=None, profile_height=None, profile_temperature=None, height_reference='asl', output_field='HCL', confidence_field=None, temperature_field=None, field_map=None)

   ``prd`` 为雷达体扫，``sweeps`` 为从 0 起的扫描层号序列，默认处理所有层。返回 PRD 深复制对象。设 ``inplace=True`` 后修改并返回原对象。``temperature`` 可为温度场、以层号为键的字典，或长度与总扫描层数一致的逐层列表。输入廓线时从站点信息读取天线海拔。

   ``output_field`` 为输出类别字段名，默认为 ``'HCL'``。可用字符串 ``confidence_field`` 保存最高得分，用 ``temperature_field`` 保存实际使用的温度。其余参数同单层分类。对象方法 ``classify_hydrometeors`` 和 ``add_hydrometeor_classification`` 见 :doc:`prd`。

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 22-27

温度廓线 T
--------------

.. py:function:: interpolate_temperature_profile(gate_altitude, profile_height, profile_temperature, radar_altitude=0.0, height_reference='asl')

   把环境温度线性插值到 ``gate_altitude`` 数组指定的海拔高度（m）。``profile_height`` （m）和 ``profile_temperature`` （°C）须为等长一维数组，至少包含两个有效高度–温度对。高度应互异，程序按升序排列。

   ``height_reference`` 取 ``'asl'`` 或 ``'msl'`` 时，廓线高度为海拔。取 ``'agl'`` 时，程序加上 ``radar_altitude`` （天线海拔，浮点数，m），按相对雷达的高度处理。返回同 ``gate_altitude`` 形状的温度数组（°C），廓线以外沿用端点温度。

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 30-35

本段仅用 6.5 °C/km 的参考直减率检验插值，结果未用于上述分类。实测分析应选取与雷达观测时空匹配的探空或模式廓线，并检查廓线覆盖高度。

隶属函数与兼容接口 HID
---------------------------

.. py:function:: hid_beta_function(x, m, a, b)

   对实数数组 ``x`` 计算 1 / (1 + ((x − m) / a)²ᵇ)。各类别的中心 ``m`` 和非零宽度 ``a`` 与输入同单位，形状参数 ``b`` 无量纲。使用等长一维参数数组及正整数阶数。返回末尾增加类别维的隶属度数组，非有限输入对应 NaN。

.. py:function:: fhc_HCL(dBZ=None, ZDR=None, KDP=None, CC=None, LDR=None, T=None, method='hybrid', band='C', weights={'dBZ': 1.5, 'ZDR': 0.8, 'KDP': 1.0, 'CC': 0.8, 'LDR': 0.5, 'T': 0.4})

   兼容接口，与 ``classify_hydrometeors`` 的同名参数、输入单位及类别输出一致，仅返回类别数组。

.. py:function:: fhc_hcl(dBZ=None, ZDR=None, KDP=None, CC=None, LDR=None, T=None, method='hybrid', band='C', weights={'dBZ': 1.5, 'ZDR': 0.8, 'KDP': 1.0, 'CC': 0.8, 'LDR': 0.5, 'T': 0.4})

   ``fhc_HCL`` 的小写别名。

.. literalinclude:: /examples/api/hid.py
   :language: python
   :lines: 38-41

示例曲线仅用于检验数组维度。分类器实际使用各波段的参数表。

.. py:data:: HID_REFERENCE_NOTES

   文献条目字符串列表。模糊分类的波段适用性见 Dolan 等（2013），*Journal of Applied Meteorology and Climatology*, 52, 2162–2186。实测应用见 :doc:`../HC`。

单雷达风场
------------

.. raw:: html

   <span id="pycwr.core.NRadar.PRD.retrieve_vad"></span><span id="pycwr.core.NRadar.PRD.retrieve_vvp"></span><span id="pycwr.core.NRadar.PRD.retrieve_vwp"></span><span id="pycwr.core.NRadar.PRD.retrieve_wind_volume_xy"></span>

从径向速度反演水平风，请查阅 :doc:`wind`。``PRD`` 对应方法见 :doc:`prd`，示例见 :doc:`../VR`。
