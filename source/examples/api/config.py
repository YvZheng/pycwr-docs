from pathlib import Path

from pycwr.configure import default_config as conf, location_config as sites
from pycwr.configure.config import cfg
from pycwr.io import read_SAB

volume = read_SAB("Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin")
site = sites.radar_info.loc[9250]
print(site.Name, site.Longitude, site.Latitude, site.Elevation)
assert site.Name == volume.sitename
assert Path(sites.Radar_info_Path).is_file()
assert Path(sites.CN_shp_path).is_file()
print(sum(1 for shape in sites.get_cn_shp_info().geometries() if shape is not None))
print(cfg.interp.mroi, cfg.interp.coeff, cfg.network.max_range_km)

name = conf.CINRAD_field_mapping["dBZ"]
print(name, conf.DEFAULT_METADATA[name]["units"], conf.FILL_VALUE)
print(conf.CINRAD_COLORMAP[name], conf.CINRAD_field_bins[name],
      conf.CINRAD_field_normvar[name])
names = conf.HYDROMETEOR_CLASS_NAMES_ZH
labels = conf.HYDROMETEOR_CLASS_SHORT_LABELS_ZH
colors = conf.HYDROMETEOR_CLASS_COLORS
assert len(names) == len(labels) == len(colors) == 10
print(labels[0], colors[0])
