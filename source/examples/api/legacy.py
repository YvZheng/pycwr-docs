"""Render the retained single-radar and section interfaces on ZG170."""
import matplotlib.pyplot as plt
from pycwr import read_auto
from pycwr.draw import MapOptions
from pycwr.draw.SingleRadarPlot import RadarGraph
from pycwr.draw.SingleRadarPlotMap import RadarGraphMap, ax_projection
from pycwr.draw.VerticalSectionPlot import VerticalSection

r = read_auto("Z_RADR_I_ZG170_20260329064800_O_DOR_YTD2_CAP_FMT.bin.bz2")
z = r.get_sweep_field(0, "dBZ", sort_by_azimuth=True)
site = (r.scan_info.longitude.item(), r.scan_info.latitude.item())
opts = MapOptions(add_ocean=False, add_land=False, add_lakes=False,
                  add_rivers=False, add_province_outline=False)


def axes(projection=None, horizontal=False):
    fig = plt.figure(figsize=(7, 5))
    ax = fig.add_axes([.12, .22, .65, .68], projection=projection)
    box = [.12, .08, .65, .03] if horizontal else [.82, .22, .03, .68]
    return fig, ax, fig.add_axes(box)


def render(mesh):
    fig = mesh.axes.figure
    fig.canvas.draw()
    plt.close(fig)


g = RadarGraph(r)
render(g.plot(0, "dBZ"))
render(g.GUI_plot(r, *axes(), 0, "dBZ"))
render(g.simple_plot_ppi(z))
render(g.simple_plot_ppi_xy(z.x, z.y, z))
render(g.plot_ppi(*axes(), z.x, z.y, z))

m = RadarGraphMap(r)
crs = ax_projection(opts)
render(m.plot(0, "dBZ", map_options=opts))
render(m.GUI_plot(r, *axes(crs), 0, "dBZ", map_options=opts))
render(m.simple_plot_ppi_map(z, main_point=site, map_options=opts))
render(m.simple_plot_ppi_xy_map(z.x, z.y, z.values, site, map_options=opts))
render(m.plot_ppi_map(*axes(crs), z.lon, z.lat, z, map_options=opts))

s = VerticalSection(r)
start, end = (-20, 0), (20, 0)
line = ((112.88, 23.14), (113.14, 23.14))
render(s.RHI(90, "dBZ"))
render(s.section(start, end, "dBZ"))
render(s.section_map(*line, "dBZ"))
render(s.GUI_section(*axes(horizontal=True), r, (-20000, 0), (20000, 0), "dBZ"))
render(s.GUI_section_map(*axes(horizontal=True), r, *line, "dBZ"))
data = r.extract_section(start, end, "dBZ", point_units="km")
render(s.SectionPlot_VCS(*axes(horizontal=True), data, "dBZ", None))
render(s.SectionPlot_VCS_map(*axes(horizontal=True), *line, "dBZ", r))
print(s.get_points_from_ranges(start, end, 20))
