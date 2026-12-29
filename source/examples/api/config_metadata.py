from pycwr.configure import pyart_config as conf
from pycwr.configure.pyart_default_config import spectrum_width_limit, velocity_limit
from pycwr.io import read_auto

# Restore the bundled configuration in this example process.
conf.load_config()
name = conf.get_field_name("reflectivity")
print(name, conf.get_metadata(name)["units"], conf.get_fillvalue())
print(conf.get_field_colormap(name), conf.get_field_limits(name))

mapping = conf.get_field_mapping("nexrad_archive")
meta = conf.FileMetadata("nexrad_archive", include_fields=[name])
assert meta.get_field_name("REF") == mapping["REF"] == name
assert meta.get_field_name("VEL") is None
print(meta.get_metadata(name)["units"])

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
radar = read_auto(path).to_pyart_radar(field_names=["V"], use_external=False)
limits = conf.get_field_limits("velocity", container=radar, selection=0)
assert limits == velocity_limit(radar, 0)
print(limits, spectrum_width_limit(radar, 0))
