from pycwr.io import read_auto, read_SAB, read_WSR98D
from pycwr.io.util import radar_format

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
print(radar_format(path))
radar = read_auto(path)
print(radar.nsweeps, radar.nrays, radar.fields[0]["dBZ"].shape)

volume = read_WSR98D(path)
print(volume.scan_info["fixed_angle"].values)
nanjing = read_SAB("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
print(nanjing.sitename, nanjing.nsweeps, nanjing.nrays)
