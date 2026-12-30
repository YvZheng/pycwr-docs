衰减订正
==============

利用比差分相位（KDP）估算双程路径积分衰减（PIA），可以订正降水对雷达反射率因子和差分反射率的影响。系数取决于雷达波段，差分相位的测量误差和径向上的连续缺测也会影响订正结果。

在 :doc:`quickstart` 的 ZG170 样本目录依次运行以下代码。文件头记录的频率是 9.464 GHz，故指定 ``band="X"``。

订正体扫中的一层
----------------

.. raw:: html

   <span id="id8"></span><span id="id4"></span><span id="id5"></span><span id="prd"></span>

.. code-block:: python

   from pycwr.io import read_auto

   radar = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
   qc = radar.apply_dualpol_qc(sweeps=[0], inplace=False, band="X")
   raw = qc.get_sweep_field(0, "dBZ", range_mode="aligned")
   corrected = qc.get_sweep_field(0, "Zc", range_mode="aligned")
   pia = qc.get_sweep_field(0, "PIA", range_mode="aligned")
   kept = qc.fields[0]["QC_MASK"].astype(bool)
   no_pia = kept & pia.isnull()
   print(int(kept.sum()), int(pia.count()), int(no_pia.sum()))
   print(int((no_pia & (raw == corrected)).sum()))

``QC_MASK`` 保留 64,663 个距离库，其中 63,440 个库的 ``PIA`` 有效。另有 1,223 个库缺少有效的 ``KDP``，这些库的 ``Zc`` 与 ``dBZ`` 相同。统计订正量时，应同时检查 ``QC_MASK`` 和 ``PIA``。

``Zc`` 和 ``ZDRc`` 分别为订正后的雷达反射率因子（dBZ）和差分反射率（dB），原始 ``dBZ`` 和 ``ZDR`` 仍保留。``PIA`` 和 ``PIA_ZDR`` 分别为路径积分衰减和累积差分衰减量，单位均为 dB。还可检查实际采用的 ``KDPc`` 和平滑后的 ``PhiDP_smooth``。

通过质控后，仍有 3,469 个距离库的 ``CC`` 大于 1。做定量分析前请核对相关系数的估算方法和编码，见 :doc:`cases/polarimetry`。

在数组上运行质量控制
--------------------

.. raw:: html

   <span id="api"></span><span id="id6"></span><span id="id7"></span>

各数组使用相同的二维网格，最后一维为距离库。``dr`` 为库距（km），本例为 0.075 km。

默认优先使用文件中的 ``KDP``。缺少该字段时，可由平滑的差分相位 ``PhiDP`` 估算。应先检查原始相位是否折返，直接平滑跨越折返处的数值可能产生虚假的相位梯度。两个字段都不存在时无法使用此方法。

.. code-block:: python

   from pycwr.qc import run_dualpol_qc

   s = radar.fields[0]
   dr = (s.range[1] - s.range[0]).item() / 1000
   result = run_dualpol_qc(
       ref=s.dBZ.values, zdr=s.ZDR.values, phidp=s.PhiDP.values,
       kdp=s.KDP.values, rhohv=s.CC.values, dr=dr, band="X",
   )
   print(result["ref_corrected"].shape)

输出的订正场形状为 ``(363, 973)``。若有信噪比资料，可另传 ``snr``。已有质控后的 ``KDP`` 时，可单独调用以下订正函数。

.. code-block:: python

   from pycwr.qc import correct_attenuation_kdp, resolve_kdp_coefficients

   gamma, beta = resolve_kdp_coefficients("X")
   zc, pia_array, zdrc, pia_zdr = correct_attenuation_kdp(
       ref=s.dBZ.values, kdp=result["kdp_used"], zdr=s.ZDR.values,
       dr=dr, gamma=gamma, beta=beta,
   )
   print(gamma, beta)

X 波段下，``gamma`` 和 ``beta`` 分别为 0.28 和 0.04 dB/°。积分时将负 KDP 的贡献置零，每遇到无效库重新累计。单独调用订正函数时，未参与订正的库可能仍保留原值，需要另行应用质控掩码。

绘图和 :doc:`save_data` 时请明确选择字段。单偏振衰减订正函数 ``correct_attenuation`` 和 ``correct_attenuation_HB`` 的假设和参数见 :doc:`api/qc_interp`。
