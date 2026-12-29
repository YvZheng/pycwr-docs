from pyart.io import read_nexrad_archive
from pycwr.io import read_SAB, write_nexrad_level2_msg1, write_nexrad_level2_msg31
from pycwr.io.util import radar_format

volume = read_SAB("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
out31 = write_nexrad_level2_msg31(volume, "Nanjing-MSG31.ar2v")
out1 = write_nexrad_level2_msg1(volume, "Nanjing-MSG1.ar2v")
for path, prefix in ((out31, b"AR2V"), (out1, b"ARCHIVE2")):
    with open(path, "rb") as archive:
        assert archive.read(8).startswith(prefix)
    assert radar_format(path) == "NEXRAD_LEVEL2"
    check = read_nexrad_archive(path)
    print(check.nsweeps, check.nrays, sorted(check.fields))
    assert (check.nsweeps, check.nrays) == (volume.nsweeps, volume.nrays)
