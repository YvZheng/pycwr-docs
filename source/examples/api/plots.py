"""Draw one ZG170 volume with the function and bound-method interfaces."""
import matplotlib.pyplot as plt
from pycwr import read_auto
from pycwr import draw

r = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
p = draw.EasyRadarPlotter(r)
options = draw.MapOptions(add_ocean=False, add_land=False, add_lakes=False,
                          add_rivers=False, add_province_outline=False)
line = dict(start_lonlat=(112.88, 23.14), end_lonlat=(113.14, 23.14))
vvp = dict(azimuth_step=12, range_step=10, max_range_km=40)
vwp = dict(sweeps=[0, 1, 2], height_step=500, max_range_km=40)


def check(result):
    assert isinstance(result, draw.EasyPlotResult) and result.artist is not None
    result.fig.canvas.draw()
    plt.close(result.fig)


check(draw.plot(r, kind="ppi", save="ppi.png"))
check(draw.plot_ppi(r, field="V", title=""))
check(draw.plot_ppi_map(r, map_options=options, extent=(112.7, 113.3, 22.85, 23.45)))
check(draw.plot_rhi(r, azimuth=90))
check(draw.plot_section(r, start=(-15, 0), end=(15, 0), sample_spacing=1200))
check(draw.plot_section_lonlat(r, **line, interpolation="linear", sample_spacing=1200))
retrieval = r.retrieve_vvp(2, field_name="V", **vvp)
check(draw.plot_vvp(retrieval))
check(draw.plot_vvp(r, retrieval=retrieval, background_field="dBZ", max_range_km=40))
check(draw.plot_wind_profile(r.retrieve_vwp(**vwp)))

check(p.quicklook(kind="ppi"))
check(p.ppi(field="V"))
check(p.ppi_map(map_options=options))
check(p.rhi(azimuth=90))
check(p.section(start=(-15, 0), end=(15, 0)))
check(p.section_lonlat(**line))
check(p.vvp(sweep=0, field="V", **vvp))
check(p.wind_profile(**vwp))
