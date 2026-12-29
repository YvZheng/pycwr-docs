import numpy as np
from pycwr.core import interop
from pycwr.io import read_auto

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
volume = read_auto(path)
fields = ["dBZ", "V"]
radar = volume.to_pyart_radar(field_names=fields, use_external=True, strict=True)
sweeps = volume.to_xradar_sweeps(field_names=fields)
tree = volume.to_xradar(field_names=fields)
print(radar.nrays, radar.ngates, list(radar.fields))
print(list(sweeps), tree["sweep_0"]["DBZ"].shape)

# In this volume all sweeps share the same gate centres.
for i, source in enumerate(volume.fields):
    name = f"sweep_{i}"
    group = tree[name]
    np.testing.assert_equal(radar.range["data"], source.range.values)
    np.testing.assert_equal(group["range"].values, source.range.values)
    for key, pyart_key, xradar_key in [("dBZ", "reflectivity", "DBZ"), ("V", "velocity", "VR")]:
        expected = source[key].values
        np.testing.assert_equal(radar.get_field(i, pyart_key).filled(np.nan), expected)
        np.testing.assert_equal(sweeps[name][xradar_key].values, expected)
        np.testing.assert_equal(group[xradar_key].values, expected)

cls, external = interop.resolve_pyart_radar_class(use_external=False)
local = interop.build_radar_from_prd(volume, field_names=fields, radar_class=cls)
upstream = interop.clone_radar_to_class(local, type(radar))
print(external, upstream.nrays)
print(interop.export_pyart_radar(volume, field_names=fields).nrays)
print(len(interop.build_xradar_sweep_datasets(volume, field_names=fields)))
print(interop.export_xradar_tree(volume, field_names=fields)["sweep_0"]["DBZ"].shape)
