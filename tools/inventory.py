"""List public callables, data exports and attributes of the installed PyCWR release.

Run with the isolated interpreter, outside the source tree. Output CSV
goes to the path given on the command line. No PyCWR import during a site build.
"""
import ast
import csv
import dataclasses
import importlib
import inspect
import sys
import textwrap
from pathlib import Path

import pycwr

PACKAGES = ("io", "draw", "qc", "retrieve", "interp", "GraphicalInterface")
# These records are defined in a private helper but publicly imported by RadarPlot.
OPTIONS = ("ColorbarOptions", "PlotStyle", "CartesianReferenceOptions")
# Configuration/data objects with a documented meaning for analysis.
DATA = {
    "configure.config": "cfg",
    "configure.location_config": "radar_info Radar_info_Path CN_shp_path CN_shp_info",
    "configure.default_config": (
        "FILL_VALUE DEFAULT_METADATA CINRAD_COLORMAP CINRAD_field_bins "
        "CINRAD_field_mapping CINRAD_field_normvar HYDROMETEOR_CLASS_COLORS "
        "HYDROMETEOR_CLASS_NAMES_ZH HYDROMETEOR_CLASS_SHORT_LABELS_ZH"
    ),
    "core.transforms": "DEFAULT_EFFECTIVE_EARTH_RADIUS",
    "core.RadarProduct": "PRODUCT_REFERENCE_NOTES",
    "core.interop": "XRADAR_FIELD_MAPPING",
    "draw.SingleRadarPlotMap": "DEFAULT_MAP_CRS",
    "io.util": "DEFAULT_MAX_READ_BYTES",
    "io.WSR98DFile": "WSR98D_WRITE_FIELD_SPECS",
    "io.NEXRADLevel2File": "NEXRAD_MSG1_FIELD_SPECS NEXRAD_MSG31_FIELD_SPECS",
    "io.BaseDataProtocol.CCProtocol": "dtype_cc",
    "io.BaseDataProtocol.SABProtocol": "dtype_sab GATE_LIMITS",
    "io.BaseDataProtocol.SCProtocol": "dtype_sc",
    "io.BaseDataProtocol.WSR98DProtocol": "dtype_98D",
    "io.BaseDataProtocol.PAProtocol": "dtype_PA",
    "qc.attenuation": "KDP_ATTENUATION_COEFFICIENTS",
    "retrieve.HID": "HYDROMETEOR_CLASS_MEANINGS DEFAULT_WEIGHTS",
    "GraphicalInterface.web_colors": "PALETTES SPECIAL_COLORS",
}


def attributes(cls):
    """Include public instance state and generated dataclass attributes."""
    if "FIELD_ALIASES" in vars(cls):
        yield "FIELD_ALIASES"
    if dataclasses.is_dataclass(cls):
        yield from (f.name for f in dataclasses.fields(cls))
    for node in ast.walk(ast.parse(textwrap.dedent(inspect.getsource(cls)))):
        if (isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store)
                and isinstance(node.value, ast.Name) and node.value.id == "self"):
            yield node.attr


def signature(obj):
    try:
        sig = inspect.signature(obj)
    except (TypeError, ValueError):
        return ""
    params = [p.replace(annotation=inspect.Parameter.empty) for p in sig.parameters.values()]
    if params and params[0].name in ("self", "cls"):
        params.pop(0)
    rendered = str(sig.replace(parameters=params, return_annotation=inspect.Signature.empty))
    for p in params:
        if p.default is sys.stdout:
            rendered = rendered.replace(repr(p.default), "sys.stdout")
        elif type(p.default).__name__ == "PlateCarree":
            rendered = rendered.replace(repr(p.default), "DEFAULT_MAP_CRS")
    return rendered.replace("<factory>", "ColorbarOptions()")


def inventory():
    root = Path(pycwr.__file__).parent
    if not root.is_relative_to(sys.prefix) or pycwr.__version__ != "1.1.0":
        raise RuntimeError("Use PyCWR 1.1.0 in an isolated environment")
    # Prefer package exports to implementation paths and report each alias.
    symbols = {}
    aliases = {}

    def add(path, obj):
        if inspect.ismodule(obj):
            return
        if not callable(obj):
            symbols[path] = ("data", "")
            return
        if obj in aliases:
            aliases[obj].add(path)
            return
        aliases[obj] = {path}
        if not inspect.isclass(obj):
            symbols[path] = ("function", signature(obj))
            return
        symbols[path] = ("class", signature(obj))
        for name in attributes(obj):
            if not name.startswith("_"):
                symbols[f"{path}.{name}"] = ("attribute", "")
        for name, member in vars(obj).items():
            if name.startswith("_"):
                continue
            if isinstance(member, property):
                symbols[f"{path}.{name}"] = ("attribute", "")
            elif inspect.isroutine(member) or isinstance(member, (classmethod, staticmethod)):
                symbols[f"{path}.{name}"] = ("method", signature(getattr(obj, name)))

    for suffix in (*PACKAGES, ""):
        mod = importlib.import_module("pycwr." + suffix if suffix else "pycwr")
        for name in mod.__all__:
            add(f"{mod.__name__}.{name}", getattr(mod, name))
    # Prefer the documented transform names when RadarGrid aliases them.
    for file in sorted(root.rglob("*.py"), key=lambda p: (p.name != "transforms.py", str(p))):
        parts = file.relative_to(root).with_suffix("").parts
        if any(part.startswith("_") for part in parts):
            continue
        module = ".".join(parts)
        mod = importlib.import_module("pycwr." + module)
        names = {n for n, v in vars(mod).items() if not n.startswith("_")
                 and (inspect.isroutine(v) or inspect.isclass(v))
                 and getattr(v, "__module__", None) == mod.__name__}
        names.update(DATA.get(module, "").split())
        if module == "draw.RadarPlot":
            names.update(OPTIONS)
        if module == "core.RadarGrid":
            names.update(("antenna_to_cartesian", "xye_to_antenna", "cartesian_to_antenna", "xy_to_azimuth"))
        names.update(getattr(mod, "__all__", ()))
        for name in sorted(names, key=lambda n: (n != getattr(getattr(mod, n), "__name__", n), n)):
            add(f"{mod.__name__}.{name}", getattr(mod, name))
    groups = {path: sorted(paths - {path}) for paths in aliases.values() for path in paths}
    for path, (kind, sig) in sorted(symbols.items()):
        yield path, kind, sig, " ".join(groups.get(path, ()))


if __name__ == "__main__":
    with Path(sys.argv[1]).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("symbol", "kind", "signature", "aliases"))
        writer.writerows(inventory())
