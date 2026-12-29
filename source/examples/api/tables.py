"""Inspect the installed reference tables and the actual metadata of one sweep."""
import pycwr
from pycwr.configure import location_config as sites
from pycwr.core import RadarProduct, interop
from pycwr.draw.SingleRadarPlotMap import DEFAULT_MAP_CRS
from pycwr.io import NEXRADLevel2File, WSR98DFile, util
from pycwr.io.BaseDataProtocol import (
    CCProtocol, PAProtocol, SABProtocol, SCProtocol, WSR98DProtocol,
)
from pycwr.qc import attenuation
from pycwr.retrieve import HID

radar = pycwr.read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
print(pycwr.__version__, util.DEFAULT_MAX_READ_BYTES)
print(radar.FIELD_ALIASES["dBZ"], interop.XRADAR_FIELD_MAPPING["dBZ"])
print(radar.fields[0].dBZ.attrs["units"], WSR98DFile.WSR98D_WRITE_FIELD_SPECS["dBZ"])
print(NEXRADLevel2File.NEXRAD_MSG1_FIELD_SPECS["dBZ"])
print(NEXRADLevel2File.NEXRAD_MSG31_FIELD_SPECS["dBZ"])
print(SABProtocol.GATE_LIMITS)
for layout in (SABProtocol.dtype_sab, CCProtocol.dtype_cc, SCProtocol.dtype_sc,
               WSR98DProtocol.dtype_98D, PAProtocol.dtype_PA):
    print(type(layout).__name__)

print(attenuation.KDP_ATTENUATION_COEFFICIENTS["X"])
print(HID.DEFAULT_WEIGHTS, HID.HYDROMETEOR_CLASS_MEANINGS)
print(RadarProduct.PRODUCT_REFERENCE_NOTES["VIL"][0])
print(type(DEFAULT_MAP_CRS).__name__)
assert sites.CN_shp_info is sites.get_cn_shp_info()
