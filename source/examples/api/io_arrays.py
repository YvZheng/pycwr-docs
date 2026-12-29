from pycwr.io import iter_sweeps, read_array

path = "Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2"
dbz = read_array(path, "dBZ", sweep=0, max_range_km=40)
print(dbz.shape, dbz.dtype)
for i, fields in enumerate(iter_sweeps(path, fields=["dBZ", "V"])):
    print(i, {name: data.shape for name, data in fields.items()})
