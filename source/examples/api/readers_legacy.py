import numpy as np
from pycwr.io.SABFile import SABBaseData, SAB2NRadar
from pycwr.io.WSR98DFile import WSR98DBaseData, WSR98D2NRadar

sab = SABBaseData("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
wsr = WSR98DBaseData("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
for data in (SAB2NRadar(sab), WSR98D2NRadar(wsr)):
    assert data.get_reomve_radial_num() == data.get_remove_radial_indices()
    np.testing.assert_equal(data.get_NRadar_nyquist_speed(),
                            data.get_nradar_nyquist_speed())
    np.testing.assert_equal(data.get_NRadar_unambiguous_range(),
                            data.get_nradar_unambiguous_range())
    volume = data.ToPRD()
    radar = data.ToPyartRadar(use_external=False)
    print(volume.ToPyartRadar(use_external=False).nrays, radar.nrays)
