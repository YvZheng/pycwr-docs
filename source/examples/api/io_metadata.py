from pycwr.io.util import (
    UnknownStationError, date2num, get_radar_info, get_radar_sitename,
    julian2date, julian2date_SEC, make_time_unit_str,
)

path = "Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin"
print(get_radar_sitename(path), get_radar_info(path))
try:
    get_radar_info("anonymous.bin")
except UnknownStationError:
    print("Missing station ID")

epoch = julian2date(1, 0)
time = julian2date_SEC(1, 500000)
print(date2num(time, make_time_unit_str(epoch)))
