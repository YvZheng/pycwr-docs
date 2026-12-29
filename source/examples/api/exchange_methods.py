from pyart.io import read_nexrad_archive
from pycwr.io import read_SAB

volume = read_SAB("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
out31 = volume.to_nexrad_level2_msg31("Z9250-31.ar2v")
out1 = volume.to_nexrad_level2_msg1("Z9250-1.ar2v")
for path in (out31, out1):
    radar = read_nexrad_archive(path)
    assert (radar.nsweeps, radar.nrays) == (volume.nsweeps, volume.nrays)
    assert {"reflectivity", "velocity", "spectrum_width"} <= radar.fields.keys()
    print(radar.nsweeps, radar.nrays, sorted(radar.fields))
