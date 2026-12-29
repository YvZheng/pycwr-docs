from pycwr.io import read_auto

path = "Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin"
radar = read_auto(path)
print(radar.summary()["site"], radar.sweep_summary()[0])
print(radar.available_fields(0))
print(radar.field_alias_candidates("Zc"), radar.resolve_field_name("Zc", 0))
print(radar.has_extended_field(0, "dBZ"))
native = radar.get_native_sweep_field(0, "dBZ")
aligned = radar.get_sweep_field(0, "dBZ", range_mode="aligned")
for field in (native, aligned):
    print(field.shape, field.range.values[[0, 1, -1]])

radar.get_vol_data("dBZ", max_range_km=100)
azimuths, ranges, angles, values, altitude, lon, lat = radar.vol
print(values[0].shape, altitude)
