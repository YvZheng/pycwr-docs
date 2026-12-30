水凝物分类
==============

水凝物分类利用各类粒子的双偏振散射特征，在给定波段下对候选类别评分。若有同一时次、同一区域的温度资料，可结合温度判断粒子更可能处于冰相还是液相。

用 :doc:`quickstart` 中 ZG170 站的 X 波段观测，直接对首层分类。这里未输入温度，也未先做衰减订正。下例在样本目录运行。

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   hcl = radar.classify_hydrometeors(
       sweeps=[0], band="X", inplace=False, confidence_field="HCL_CONF",
   )
   classes = hcl.fields[0]["HCL"]
   print(int(classes.count()), int((classes == 2).sum()))
   print(classes.attrs["flag_meanings"])

解释分类结果
------------

.. raw:: html

   <span id="id3"></span><span id="id4"></span>

本例有 69,681 个距离库得到类别编号，其中 22,617 个判为雨（编号 2）。库数不能直接换算为降水面积，距离库的水平投影面积会随距离变化。

- ``HCL`` 为离散类别编号。请按 ``flag_values`` 和 ``flag_meanings`` 对照类别，保留缺测，避免对编号求平均。
- ``HCL_CONF`` 为各候选类别中最高的模糊隶属得分，未经概率校准。即使得分接近 1，也需检查输入质量。样本中有 :doc:`相关系数超出理论范围的距离库 <select_data>`。
- 默认色标中，冰晶（3）与竖直冰晶（6）同色，低密度霰（7）与高密度霰（8）也同色。区分这些类别时读取 ``HCL`` 的数值。

有匹配的探空或模式廓线时，同时传入一维的 ``profile_height`` 和 ``profile_temperature``。两者长度相同，默认分别为海拔高度（m）和气温（°C）。指定 ``temperature_field="HCL_T"`` 可保存插值到距离库的温度。缺少温度时，分类器省略该项。

若扫描层已有 ``Zc``、``ZDRc`` 和 ``KDPc``，分类器默认优先使用这些订正场。先做质控再分类的结果见 :doc:`cases/polarimetry`。数组接口 ``pycwr.retrieve.classify_hydrometeors`` 和体扫方法 ``radar.add_hydrometeor_classification`` 见 :doc:`api/retrieve`。
