from pycwr import read_auto
from pycwr.io.util import radar_format

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
print(radar_format(path))
radar = read_auto(path)
print(radar.nsweeps, radar.nrays)
print(radar.available_fields(sweep=0))
print(radar.get_sweep_field(0, "dBZ").shape)
