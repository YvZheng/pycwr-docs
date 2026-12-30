天气雷达术语与单位
====================

同一个观测量在不同格式中可能有不同的名称。使用基数据前，先确认物理量和单位，再对照程序中的字段名。字段名区分大小写。

天气雷达基数据标准格式 · standard weather radar base data format
   本手册沿用 PyCWR 的名称 WSR-98D。程序识别格式时返回 ``WSR98D``，指定格式读取时调用 ``read_WSR98D``。详见 :doc:`cases/wsr98d`。

扫描与坐标
------------

体积扫描 · volume scan
   天线按给定扫描策略完成的一组扫描，简称体扫。常规顺序扫描中，各仰角通常在不同时刻采样。相控阵雷达可以同时接收多个仰角，比较时应核对径向时间。雷达在同一仰角分别采集反射率和多普勒参量时，程序可能合并相邻扫描。``PRD`` 中的层号与文件记录的扫描层号未必一一对应。

扫描层 · sweep
   一次连续扫描。平面位置显示（PPI，plan position indicator）通常对应固定仰角的方位扫描。距离–高度显示（RHI，range–height indicator）通常对应固定方位角的俯仰扫描。由多个 PPI 沿指定方位提取的伪 RHI（pseudo-RHI）可能合并不同时刻的观测。

径向 · ray / radial
   在给定方位角和仰角上，沿波束方向逐库取得的一组观测。方位角 ``azimuth`` 自正北顺时针量取，仰角 ``elevation`` 相对局地水平面量取，单位均为度。``fixed_angle`` 是该扫描层的标称固定角。

距离库 · range gate
   雷达沿波束方向分段取样，每个取样区间称为一个距离库。``range`` 表示雷达到距离库中心的斜距（m）。相邻两个距离库中心的间距称为库距。雷达反射率因子和径向速度的库距、首库中心位置和最大探测距离可能不同。逐库比较前检查 :doc:`距离坐标 <data_structure>`，相同数组下标未必对应同一空间位置。

站心直角坐标 · radar-centred Cartesian coordinates
   在 ``PRD`` 中，``x`` 向东、``y`` 向北，``z`` 为距离库中心的海拔高度，均以 m 为单位。高度计算需要可靠的天线海拔。默认波束传播模型取等效地球半径为 6371 km 的 4/3，异常折射时高度估计存在偏差。经纬度与平面坐标之间的方位等距投影（AEQD）另用球体半径。

回波强度与多普勒参量
------------------------

雷达反射率因子 · radar reflectivity factor
   线性反射率因子 Z 的单位为 mm⁶ m⁻³。雷达由回波功率估算等效反射率因子 Zₑ，通常显示其对数值 10 log₁₀[Zₑ / (1 mm⁶ m⁻³)]，单位为 dBZ。0 dBZ 对应 1 mm⁶ m⁻³，负的 dBZ 值也可代表有效回波。

   在 WSR-98D 数据中，``dBT`` 和 ``dBZ`` 分别为滤波前、滤波后的反射率因子，均以 dBZ 表示。``dBT`` 的历史映射名为 ``total_power``。``Zc`` 为订正值，具体订正方法取决于字段来源。

径向速度 · radial velocity
   ``V`` 为散射体沿波束方向的平均速度（m/s），远离雷达为正，朝向雷达为负。``Vc`` 为订正后的径向速度。字段名本身不能证明速度模糊已消除。径向速度接近零时，垂直于波束的风速仍可很大。

谱宽 · spectrum width
   ``W`` 表示多普勒速度谱的标准差（m/s），反映同一分辨体积内散射体径向速度的离散程度。``Wc`` 为订正值。湍流、波束内风切变等均可使谱宽增大。

速度模糊 · velocity aliasing
   采用单一脉冲重复频率时，若散射体的径向速度超出雷达可测的不模糊速度范围，测得的速度会折回这一范围内。相邻模糊区的速度差为两倍奈奎斯特速度（``nyquist_velocity``，m/s）。反演风场前需检查所用速度场及退模糊处理。

距离折叠 · range folding，RF
   先前发射脉冲的回波可能落入后续脉冲的接收时段，导致距离归属不清。WSR-98D 保留码 1 表示距离折叠，码 0 表示信号低于门限。两者均无有效物理量值。可用 ``get_range_folded`` 和 ``get_below_threshold`` 区分文件中保留的标志。详见 :doc:`api/prd`。

双偏振参量与质量控制
----------------------

差分反射率 · differential reflectivity
   ``ZDR`` 表示水平偏振与垂直偏振的雷达反射率因子之比，取对数后为 10 log₁₀(Zₕ/Zᵥ)，单位为 dB。两者相等时，差分反射率为 0 dB。解释粒子形状和取向前需考虑差分衰减及通道标定偏差。

差分相位 · differential phase
   ``PhiDP`` 是水平与垂直偏振回波的相位差（°），基数据格式中称为差分相移。实测值可能包含系统相位偏置、传播相位差和后向散射相位差。平滑前应检查相位折返。

比差分相位 · specific differential phase
   ``KDP`` 为双程传播差分相位对斜距变化率的一半（°/km），基数据格式中称为差分相移率。``kdp_from_phidp`` 对平滑相位作局地线性拟合，库距参数 ``dr`` 用 km。窗口长度会改变沿径向的有效分辨率。

相关系数 · copolar correlation coefficient
   ``CC`` 表示水平与垂直同偏振回波的相关系数幅值（ρₕᵥ），无量纲。粒子混合、低信噪比和非气象回波都可能降低相关系数。``SNRH``、``SNRV`` 分别为水平、垂直通道信噪比（dB）。

线性退偏振比 · linear depolarization ratio
   ``LDR`` 描述交叉偏振与同偏振回波功率之比，通常以 dB 表示。能否使用该参量取决于雷达的收发方式。

路径积分衰减 · path-integrated attenuation，PIA
   ``PIA`` 为双程路径上的累积衰减量（dB），``PIA_ZDR`` 为累积差分衰减量（dB）。PyCWR 的 KDP 法在每段连续有效的距离库内积分，遇到无效库后重新累计。``QC_MASK`` 表示质控保留的距离库，不能据此推断每个参量都有有效值。见 :doc:`api/qc_interp`。

产品与反演
--------------

组合反射率 · composite reflectivity，CR
   各水平位置上不同扫描层或高度层的有效反射率因子最大值（dBZ）。最大值所在高度随位置变化。:doc:`等高平面显示 <CAPPI_product>` （CAPPI，constant altitude plan position indicator）则在指定海拔高度插值。

回波顶高 · echo top，ET
   给定反射率因子阈值下的最高回波高度。组网数据集中的 ``ET`` 单位为 m，绘图时常换算为 km。``ET_TOPPED`` 为 1 表示最高计算层仍达到阈值，所报高度仅为下限。

垂直积分液态水含量 · vertically integrated liquid，VIL
   由反射率因子与液态水含量的经验关系估算单位水平面积上空的液态水质量（kg/m²）。冰雹、垂直采样间隔和缺层都会影响估计。见 :doc:`interp`。

水凝物分类 · hydrometeor classification
   PyCWR 以 ``HCL`` 保存离散类别编号。分类器输出的最大模糊隶属得分反映观测与类别特征的匹配程度，不能直接解释为概率。外部资料的类别编码需另查其说明。见 :doc:`api/retrieve`。

单雷达风场反演 · single-Doppler wind retrieval
   速度方位显示（VAD，velocity azimuth display）利用等斜距圈上的径向速度随方位角的变化估计水平风。体积速度处理（VVP，volume velocity processing）在本软件中用单个扫描层内的局地窗口拟合。垂直风廓线（VWP，vertical wind profile）给出不同高度的水平风。详见 :doc:`api/wind`。

术语依据
-----------

- 径向排列见中国气象局气象探测中心《相控阵天气雷达基数据标准格式（试用）》（2020 年 10 月）第 3.1 节。SC/CD 扫描几何和编码见成都锦江电子集团《新一代天气雷达（CINRAD）数据格式（SC、CD）》第 1.3–1.4 节。
- 扫描、字段和特殊码采用《天气雷达基数据标准格式》（V1.0）表 2-4 至表 2-6、表 3-3 及《SA-SB-CB 雷达数据格式说明》中的距离库和径向数据定义。
- 产品名称和色标参照中国气象局 QX/T 836—2026《天气雷达观测产品色标要求》第 3、5–9、12–16 章。PyCWR 的 :doc:`径向速度分档 <draw>` 另行定义。
- Doviak, R. J. & D. S. Zrnić (1993). *Doppler Radar and Weather Observations*, 2nd ed., Academic Press. 用于多普勒参量和波束几何。
- Bringi, V. N. & V. Chandrasekar (2001). *Polarimetric Doppler Weather Radar*, Cambridge University Press. 用于双偏振参量定义及传播效应。
- 质控、分类与风场的字段含义以 ``pycwr.qc`` 和 ``pycwr.retrieve`` 为准，算法文献列于相应的 API 页面。
