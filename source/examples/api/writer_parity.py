"""Check whether changing writer entry points changes the exported bytes."""
from filecmp import cmp
from pathlib import Path
from tempfile import TemporaryDirectory

from pycwr import io
from pycwr.io import NEXRADLevel2File, SABWrite, WSR98DFile

xband = io.read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
nanjing = io.read_auto("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
exports = [
    (xband, WSR98DFile.write_wsr98d, io.write_wsr98d, {"field_names": ["dBZ"]}),
    (nanjing, SABWrite.write_sab, io.write_sab, {"radar_type": "SA"}),
    (nanjing, NEXRADLevel2File.write_nexrad_level2_msg31, io.write_nexrad_level2_msg31, {}),
    (nanjing, NEXRADLevel2File.write_nexrad_level2_msg1, io.write_nexrad_level2_msg1, {}),
]
for volume, writer, shortcut, options in exports:
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        target = writer(volume, folder / "direct.bin", **options)
        other = shortcut(volume, folder / "short.bin", **options)
        assert Path(target).stat().st_size > 0 and cmp(target, other, shallow=False)
        print(writer.__name__, Path(target).stat().st_size)
