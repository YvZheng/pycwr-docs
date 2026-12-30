Weather radar terminology and units
=====================================

Field names are case sensitive. These definitions distinguish recorded moments from quantities derived by PyCWR. Check the source format before interpreting field names or colour scales.

Standard weather radar base data format · 天气雷达基数据标准格式
   PyCWR refers to this format as WSR-98D. The format identifier is ``WSR98D`` and the reader is ``read_WSR98D``. See :doc:`cases/wsr98d`.

Scanning and coordinates
-------------------------

Volume scan · 体积扫描
   A sequence of sweeps collected according to a scan strategy. Conventional sequential scans usually sample elevations at different times. Phased-array radars may receive several elevations simultaneously. Check the ray times. PyCWR may pair separate reflectivity and Doppler sweeps at the same elevation, so a sweep index in a ``PRD`` may differ from the recorded scan index.

Sweep · 扫描层
   One continuous scan. A plan position indicator (PPI) usually shows an azimuth scan at fixed elevation. A range–height indicator (RHI) usually shows an elevation scan at fixed azimuth. A pseudo-RHI extracted from several PPIs can combine observations taken at different times.

Ray or radial · 径向
   A sequence of gates sampled along a beam direction. Azimuth increases clockwise from north. Elevation is measured from the local horizontal. Both angles are in degrees. The nominal angle held constant during a sweep is ``fixed_angle``.

Range gate · 距离库
   A sampling interval along the beam. The coordinate ``range`` gives slant range in m. The first gate, spacing and maximum range may differ between reflectivity and Doppler moments. Compare :doc:`range coordinates <data_structure>` before pairing gates by index.

Radar-centred Cartesian coordinates · 站心直角坐标
   In a ``PRD``, ``x`` increases eastward, ``y`` northward and ``z`` gives gate altitude above sea level, all in m. Computing altitude requires the antenna altitude. The beam model defaults to an effective Earth radius of 4/3 times 6371 km. Anomalous refraction can bias the heights. The azimuthal equidistant projection (AEQD) uses a separate spherical radius for geographic coordinates.

Reflectivity and Doppler moments
-----------------------------------

Radar reflectivity factor · 雷达反射率因子
   The linear reflectivity factor Z has units of mm⁶ m⁻³. Radar measurements of received power yield the equivalent reflectivity factor Zₑ, commonly reported as 10 log₁₀[Zₑ / (1 mm⁶ m⁻³)] in dBZ. A value of 0 dBZ corresponds to 1 mm⁶ m⁻³. Negative dBZ values can represent valid echoes.

   In WSR-98D, ``dBT`` and ``dBZ`` represent unfiltered and filtered reflectivity respectively. Both are in dBZ. The legacy metadata key for ``dBT`` is ``total_power``. The correction applied to ``Zc`` depends on the data source.

Radial velocity · 径向速度
   ``V`` is the mean line-of-sight velocity of scatterers in m/s, positive away from the radar and negative towards it. ``Vc`` denotes corrected velocity. Verify dealiasing before using it. Near-zero radial velocity can coincide with a strong cross-beam wind.

Spectrum width · 谱宽
   ``W`` measures the spread of the Doppler velocity spectrum in m/s. ``Wc`` is the corrected value. Turbulence and wind shear within the beam can both broaden the spectrum.

Velocity aliasing · 速度模糊
   With a single pulse repetition frequency, velocities outside the unambiguous interval may fold into it. Adjacent alias intervals differ by twice the Nyquist velocity (``nyquist_velocity``, m/s). Inspect velocity discontinuities before wind retrieval.

Range folding · 距离折叠，RF
   An echo from an earlier pulse can arrive during the listening interval of a later pulse. In WSR-98D, code 1 flags range folding and code 0 denotes a signal below threshold. Neither carries a valid measurement. Use ``get_range_folded`` and ``get_below_threshold`` to inspect retained flags. See :doc:`api/prd`.

Polarimetric moments and quality control
------------------------------------------

Differential reflectivity · 差分反射率
   ``ZDR`` is the logarithmic ratio of horizontal to vertical reflectivity factors, 10 log₁₀(Zₕ/Zᵥ) in dB. Differential attenuation and calibration bias can affect inferences about particle shape and orientation.

Differential phase · 差分相位
   ``PhiDP`` is the phase difference between the horizontal and vertical returns in degrees. The Chinese base-data specification calls it 差分相移. Measurements can contain a system offset, propagation phase and backscatter differential phase. Check for phase wrapping before smoothing.

Specific differential phase · 比差分相位
   ``KDP`` is half the range derivative of the two-way propagation differential phase, in °/km. The Chinese base-data specification calls it 差分相移率. ``kdp_from_phidp`` fits a line to smoothed phase over a moving window. Supply gate spacing ``dr`` in km. The window length affects radial resolution.

Copolar correlation coefficient · 相关系数
   ``CC`` gives the magnitude of the correlation between horizontal and vertical copolar returns (ρₕᵥ, dimensionless). Mixed particles, a low signal-to-noise ratio and non-meteorological echoes can all reduce it. ``SNRH`` and ``SNRV`` give the horizontal and vertical signal-to-noise ratios in dB.

Linear depolarization ratio · 线性退偏振比
   ``LDR`` is the ratio of cross-polar to copolar return power, usually in dB. Availability depends on the transmit and receive configuration.

Path-integrated attenuation · 路径积分衰减，PIA
   ``PIA`` gives two-way attenuation along the path and ``PIA_ZDR`` the accumulated differential attenuation, both in dB. In the KDP method each uninterrupted run of valid gates starts a new integral. ``QC_MASK`` identifies accepted gates. Individual moments can still be missing at these gates. See :doc:`api/qc_interp`.

Products and retrievals
------------------------

Composite reflectivity · 组合反射率，CR
   The maximum valid reflectivity in dBZ over a set of sweeps or levels at each horizontal location. The height of the maximum varies spatially. A :doc:`constant altitude plan position indicator <CAPPI_product>` (CAPPI, 等高平面显示) interpolates observations to a specified altitude.

Echo top · 回波顶高，ET
   The highest altitude at which an echo meets a specified reflectivity threshold. The network dataset reports ``ET`` in m, while plots often use km. Where ``ET_TOPPED`` is 1 the highest calculation level still meets the threshold, so the reported height is a lower bound.

Vertically integrated liquid · 垂直积分液态水含量，VIL
   An estimate of liquid water mass per unit area (kg/m²) derived from an empirical reflectivity–liquid water relation. Hail, vertical sampling and missing levels affect the estimate. See :doc:`interp`.

Hydrometeor classification · 水凝物分类
   The PyCWR classifier stores discrete class IDs in ``HCL``. Its maximum fuzzy score measures agreement with class characteristics and has no calibration as a probability. Check class codes separately for external products. See :doc:`api/retrieve`.

Single-Doppler wind retrieval · 单雷达风场反演
   Velocity azimuth display (VAD, 速度方位显示) uses azimuthal variations in radial velocity on rings of constant slant range. PyCWR implements volume velocity processing (VVP, 体积速度处理) over local windows in a single sweep. A vertical wind profile (VWP, 垂直风廓线) gives horizontal winds at several heights. See :doc:`api/wind`.

Sources
--------

- 中国气象局气象探测中心, 《相控阵天气雷达基数据标准格式（试用）》 (October 2020), section 3.1 for ray order. 成都锦江电子集团, 《新一代天气雷达（CINRAD）数据格式（SC、CD）》, sections 1.3–1.4 for geometry and moment encodings.
- Weather radar base-data specification, 《天气雷达基数据标准格式》 (V1.0), Tables 2-4 to 2-6 and 3-3, and the radial and range-gate descriptions in 《SA-SB-CB 雷达数据格式说明》. These define scans, recorded moments and reserved codes.
- China Meteorological Administration. QX/T 836—2026, 《天气雷达观测产品色标要求》, sections 3, 5–9 and 12–16. These cover product names and colours. PyCWR defines separate :doc:`radial velocity intervals <draw>`.
- Doviak, R. J. & D. S. Zrnić (1993). *Doppler Radar and Weather Observations*, 2nd ed., Academic Press. Doppler moments and beam geometry.
- Bringi, V. N. & V. Chandrasekar (2001). *Polarimetric Doppler Weather Radar*, Cambridge University Press. Polarimetric variables and propagation effects.
- The processing fields follow ``pycwr.qc`` and ``pycwr.retrieve``. Method references appear alongside the corresponding functions.
