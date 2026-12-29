from pathlib import Path
from pycwr.io.BaseDataProtocol.CCProtocol import CCFormat
from pycwr.io.BaseDataProtocol.PAProtocol import PAFormat
from pycwr.io.BaseDataProtocol.SABProtocol import SABFormat, record_layout
from pycwr.io.BaseDataProtocol.SCProtocol import SCFormat
from pycwr.io.BaseDataProtocol.WSR98DProtocol import WSR98DFormat

path = Path("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
print(record_layout(path.stat().st_size))
for fmt in (SABFormat(), SCFormat(), WSR98DFormat(), PAFormat()):
    print(type(fmt).__name__, fmt.RadialHeader()[0])
for fmt in (WSR98DFormat(), PAFormat()):
    print(fmt.RadialData()[0], fmt.flag2Product[2])
print(SABFormat().RadialData(460, 920).itemsize)
print(SCFormat().RadialData().names, CCFormat().RadialData(500).names)
