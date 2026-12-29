雷达组网与插值
==============

先用单站资料核对组网选时、网格覆盖和产品高度，再加入其他雷达。将 :doc:`quickstart` 的 ZG170 基数据放在单独的可写目录。输出文件名为 ``network.nc``，运行前请确认没有需要保留的同名文件。

本例目标时刻为 2026 年 3 月 29 日 06:48 UTC，水平网格间隔为 0.01°。需要支持 NetCDF 写出的环境，见 :doc:`installation`。

生成三维反射率网格
------------------

.. code-block:: python

   from pycwr.interp import run_radar_network_3d

   ds = run_radar_network_3d(
       target_time="2026-03-29T06:48:00Z",
       radar_dirs=["."], pattern="*ZG170*.bin.bz2",
       lon_min=112.8, lon_max=113.3, lat_min=22.9, lat_max=23.4,
       lon_res_deg=0.01, lat_res_deg=0.01,
       level_heights=[1000, 3000, 5000, 7000],
       field_names=["dBZ"], output_products=["CR", "VIL", "ET"],
       parallel=False, plot=False, output_path="network.nc",
   )
   print(ds["dBZ"].shape, int(ds["CR"].count()))
   print(ds["dBZ"].count(dim=("lat", "lon")).values)
   print(round(ds.CR.max().item(), 2), round(ds.dBZ.max().item(), 2))

``dBZ`` 的形状为 ``(4, 51, 51)``，维度依次为海拔高度（m）、纬度和经度。用 ``ds["dBZ"].isel(z=0)`` 取海拔 1 km 的 CAPPI。海拔 1、3、5、7 km 各层分别有 1,060、118、0、0 个格点取得数值。后两层在本区域内缺少波束覆盖，不能据此判断高空无回波。

- **组合反射率**　``CR`` 有 1,635 个有效格点，最大值约 52.01 dBZ。程序先根据各站不同仰角的观测计算单站 CR，再逐格取站间最大值。只对输出的四个高度层求最大值会得到 37.01 dBZ。
- **垂直积分液态水含量**　``VIL`` （kg/m²）和回波顶高另用 ``product_level_heights`` 指定的高度层。本例采用默认设置，在海拔 1–7 km 之间每 500 m 计算一次，共 13 层。积分受高度范围和缺测影响。
- **回波顶高**　``ET`` （m）采用 18 dBZ 阈值。若 ``ET_TOPPED`` 为 1，最高计算层仍达到阈值，所报高度仅为下限。

增加站点
------------

每站使用一个目录，同时调整 ``radar_dirs``、``pattern`` 和网格范围。程序按文件名时间，在目标时刻前后 10 分钟内从每个目录选取最接近的一次体扫。可用 ``time_tolerance_minutes`` 修改时间容差。核对 ``ds.attrs["radar_files"]`` 和文件头时间，尤其注意时区与跨日情况。

``coverage_count`` 表示各格点具备观测条件的雷达数。``blind_mask`` 为 1 表示盲区。即使存在波束覆盖，原始资料仍可能缺测。

雷达反射率因子默认采用原生距离库，可用 ``field_range_mode`` 调整。做双偏振质控时指定 ``use_qc=True`` 和实际波段 ``qc_band``。不同雷达的径向速度投影方向各异，组网接口不支持直接拼接。双站重叠区对比见 :doc:`cases/network`，参数见 :doc:`api/network`。
