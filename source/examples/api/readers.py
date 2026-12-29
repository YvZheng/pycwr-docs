import numpy as np
from pycwr.io.SABFile import SABBaseData, SAB2NRadar
from pycwr.io.WSR98DFile import WSR98DBaseData, WSR98D2NRadar

sab = SABBaseData("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
wsr = WSR98DBaseData("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
for raw, adapter in ((sab, SAB2NRadar), (wsr, WSR98D2NRadar)):
    print(raw.get_sitename(), raw.get_scan_type(), raw.nsweeps, raw.nrays)
    print(raw.get_latitude_longitude_altitude_frequency())
    data = adapter(raw)
    for source in (raw, data):
        start = source.get_sweep_start_ray_index()
        end = source.get_sweep_end_ray_index()
        np.testing.assert_equal(end - start + 1, source.get_rays_per_sweep())
        print(source.get_scan_time()[0], source.get_azimuth()[0],
              source.get_elevation()[0], source.get_nyquist_velocity()[0],
              source.get_unambiguous_range()[0])
    print(data.get_dbz_idx(), data.get_v_idx(), len(data.get_remove_radial_indices()))
    print(data.get_fixed_angle(), data.get_nbins_per_sweep())
    print(data.get_range_per_radial(2), data.get_dbz_range_per_radial(2))
    print(data.get_nradar_nyquist_speed(), data.get_nradar_unambiguous_range())
    volume = data.to_prd()
    radar = data.to_pyart_radar(use_external=False)
    print(volume.nsweeps, volume.nrays, radar.nrays)
