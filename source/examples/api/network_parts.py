"""Use one station to inspect a shared grid and its coverage diagnostics."""
from datetime import datetime
from pathlib import Path

import numpy as np
from pycwr import interp, read_auto
from pycwr.core.transforms import geographic_to_cartesian_aeqd
from pycwr.interp import RadarInterp as ri

name = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
target = datetime(2026, 3, 29, 6, 48)
selected = interp.select_radar_files(["."], target, pattern=name)
site = selected[0]["radar_id"]
r = read_auto(name)
lon0, lat0 = r.scan_info.longitude.item(), r.scan_info.latitude.item()
bounds = (112.8, 113.3, 22.9, 23.4)
lon, lat, glon, glat = interp.build_latlon_grid(*bounds, 0.01, 0.01)
x, y = geographic_to_cartesian_aeqd(glon, glat, lon0, lat0)
levels = np.array([1000., 2000., 3000.])
cube, meta = ri.grid_single_radar_to_latlon_3d(
    r, "dBZ", x, y, levels, 0., 0., range_mode="native", return_metadata=True,
)
cr = ri.grid_single_radar_cr_to_latlon(r, "dBZ", x, y, 0., 0.)
field, count = interp.compose_network_volume([cube], [(0., 0.)], x, y)
np.testing.assert_allclose(field, cube)
print(field.shape, int((cr != -999.).sum()))

coverage = {"dBZ": {site: meta["actual_max_range_km"]}}
by_sweep = {"dBZ": {site: meta["actual_max_range_km_by_sweep"]}}
ds = ri.build_network_dataset(
    {"dBZ": field}, lon, lat, levels, selected, target,
    composite_method="exp_weighted", influence_radius_m=300000., fillvalue=-999.,
    effective_earth_radius=None, projection_origin=(lon0, lat0),
    field_range_mode={"dBZ": "native"}, blind_method="mask",
    requested_max_range_km=None, actual_max_range_km_by_field=coverage,
    actual_max_range_km_by_sweep_by_field=by_sweep, use_qc=False,
    qc_method="dualpol", qc_clear_air_mode="label", qc_clear_air_max_ref=15.,
    qc_clear_air_max_rhohv=0.97, qc_clear_air_max_phidp_texture=10.,
    qc_clear_air_max_snr=20., qc_applied_by_radar={site: {"applied": False}},
    source_field_by_radar={"dBZ": {site: "dBZ"}}, quality_weight_terms=[],
)
print(ds.dBZ.dims, int(ds.dBZ.count()))

station = dict(radar_id=site, radar_lon=lon0, radar_lat=lat0,
               actual_max_range_km_by_field={"dBZ": coverage["dBZ"][site]})
overview = ri.plot_network_overview(selected, [station], *bounds, "extent.png")
# Flag the near-range blind zone only, independently of missing echoes.
near = np.hypot(x, y) < float(r.fields[0].range[0])
diagnostic = ri.plot_network_level_diagnostic(
    lon, lat, levels[0], ds.dBZ.values[0], count[0], near, "diagnostic.png",
)
assert all(Path(p).stat().st_size for p in (overview, diagnostic))
