from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from pycwr.draw import plot_ppi
from pycwr.io import read_auto

path = Path("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
base = "https://raw.githubusercontent.com/Nameless-Fan/CINRAD2NEXRAD"
revision = "e2e84ff12438ed4db7fbdad668aae8ac1ce446f9"
digest = "95530179888ad2c1de7caee56c9ff3a6f8d0793709db28382de20565bc321038"

if path.exists():
    data = path.read_bytes()
else:
    with urlopen(f"{base}/{revision}/{path.name}", timeout=30) as response:
        data = response.read()
if sha256(data).hexdigest() != digest:
    raise ValueError("Check the ZG170 sample and download it again.")

if not path.exists():
    path.write_bytes(data)

radar = read_auto(str(path))
print(radar.nsweeps, radar.nrays)
print(radar.get_sweep_field(0, "dBZ").shape)
plot_ppi(radar, field="dBZ", sweep=0, save="ppi.png")
