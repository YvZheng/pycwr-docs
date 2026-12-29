from pycwr import iter_sweeps, read_auto
from pycwr.io.SABFile import SABBaseData

path = "Z_RADR_I_Z9250_20160701001000_O_DOR_SA_CAP.bin"
raw = SABBaseData(path)
start = raw.get_sweep_start_ray_index()
print(raw.nsweeps, raw.nrays)
end = raw.get_sweep_end_ray_index()
times = raw.get_scan_time()
for i, j in zip(start[:2], end[:2]):
    print(times[i].isoformat(timespec="milliseconds"), times[j].time())

for i, data in enumerate(iter_sweeps(path, fields=["dBZ", "V"])):
    print(i, {name: array.shape for name, array in data.items()})

radar = read_auto(path)
print(radar.nsweeps, radar.nrays)
for field in ("dBZ", "V"):
    native = radar.get_sweep_field(0, field, range_mode="native")
    print(field, native.shape, native.range[-1].item(), int(native.count()))

v = radar.get_sweep_field(0, "V", range_mode="native")
low = radar.get_below_threshold(0, "V", range_mode="native")
folded = radar.get_range_folded(0, "V", range_mode="native")
print(int(low.sum()), int(folded.sum()), v.size)
