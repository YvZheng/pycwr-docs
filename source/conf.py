"""Build the bilingual manual without importing a local PyCWR checkout."""
from pathlib import Path
import csv
import json
import shutil
from docutils import nodes
from docutils.utils.math.latex2mathml import tex2mathml
from sphinx import addnodes
from sphinx.util import docname_join

project = "PyCWR"
copyright = "2019–2026, PyCWR developers"
author = "Yu Zheng"
release = "1.1.0"
version = release
language = "zh_CN"
html_math_renderer = "mathml"
templates_path = ["_templates"]
html_static_path = ["_static"]
html_extra_path = ["_extra"]
html_title = f"PyCWR {release} · 使用手册"
html_favicon = "_static/radar.svg"
html_css_files = ["custom.css"]
html_js_files = ["manual.js"]
html_theme = "furo"
html_theme_options = {
    "light_css_variables": {"color-brand-primary": "#006963", "color-brand-content": "#006963"},
    "dark_css_variables": {"color-brand-primary": "#77ded4", "color-brand-content": "#77ded4"},
}

# Show the current collection. The top bar links the four collections.
GUIDES = [
    ("开始使用", "Get started", "quickstart installation PyCWR_intro questions glossary"),
    ("用户指南", "User guide", "data_read data_structure select_data draw save_data GUI"),
]
SCIENCE = [
    ("观测资料", "Observations", "gallery cases/volume cases/sc cases/cc cases/wsr98d cases/xad"),
    ("分析与处理", "Analysis", "cases/geometry cases/rhi cases/polarimetry cases/wind cases/network cases/export"),
    ("产品与方法", "Products and methods", "CR CAPPI_product HC PIA VR interp"),
]
API = [
    ("API 参考", "API reference", "api/index api/io api/prd api/exchange api/compat api/readers"),
    ("逐径向记录", "Ray records", "api/readers/wsr98d api/readers/sab api/readers/cc api/readers/sc "
     "api/readers/pa api/readers/layouts"),
    ("科学计算", "Computation", "api/coordinates api/grid api/network api/qc_interp api/retrieve api/wind"),
    ("绘图与配置", "Plotting and settings", "api/draw api/display api/arrays api/legacy api/web api/config"),
]


def page_context(app, name, template, context, doctree):
    context["headings"] = {key: title.astext() for key, title in app.env.titles.items()}
    slug = name.removeprefix("en/")
    context["groups"] = next((groups for groups in (API, SCIENCE)
                              if any(slug in paths.split() for _, _, paths in groups)), GUIDES)
    # Sphinx's default object list can contain hundreds of individual signatures.
    context["sections"] = [
        (section["ids"][0], section[0].astext())
        for section in doctree.findall(nodes.section)
        if isinstance(section.parent, nodes.section)
        and isinstance(section.parent.parent, nodes.document)
    ] if doctree else []
    if name.startswith("en/"):
        context["language"] = "en"
        context["docstitle"] = f"PyCWR {release} · Documentation"


def signature_anchors(app, doctree):
    """Give translations the same local anchors without re-registering objects."""
    for sig in doctree.findall(addnodes.desc_signature):
        # Sphinx omits an explicitly empty argument list on Python classes.
        if (sig.parent.get("objtype") == "class" and sig.rawsource.endswith("()")
                and not any(sig.findall(addnodes.desc_parameterlist))):
            sig += addnodes.desc_parameterlist()
        if sig["ids"] or not sig.get("fullname"):
            continue
        anchor = ".".join(filter(None, (sig.get("module"), sig["fullname"])))
        if anchor not in doctree.ids:
            sig["ids"].append(anchor)
            doctree.ids[anchor] = sig


def search_catalog(app, error):
    """Local heading and text search, including Chinese substrings and API names."""
    if error or app.builder.name != "html":
        return
    # Readers have bookmarked these earlier figure URLs directly.
    for name in ("CAPPI", "HC", "PPI", "RHI", "cappi_01", "cappi_02", "cr_01", "cr_02"):
        target = Path(app.outdir) / "_images" / (name + ".png")
        if not target.exists():
            shutil.copyfile(Path(app.srcdir) / "_static" / target.name, target)
    # Search every public import path, but show just one result per object.
    with (Path(app.srcdir) / "_static/api-coverage.csv").open(encoding="utf-8-sig", newline="") as stream:
        aliases = {row["symbol"]: row["aliases"].split() for row in csv.DictReader(stream) if row["aliases"]}
    alternate = {alias for paths in aliases.values() for alias in paths}
    for prefix, lang in [("", "zh"), ("en/", "en")]:
        rows = []
        for name in sorted(app.env.found_docs):
            if name.startswith("en/") != bool(prefix):
                continue
            doc = app.env.get_doctree(name)
            for ref in list(doc.findall(addnodes.pending_xref)):
                if ref.get("reftype") == "doc" and not ref.get("refexplicit"):
                    target = docname_join(name, ref["reftarget"])
                    if target in app.env.titles:
                        ref.replace_self(nodes.Text(app.env.titles[target].astext()))
            for sig in doc.findall(addnodes.desc_signature):
                if sig["ids"] and sig["ids"][0] not in alternate:
                    key = sig["ids"][0]
                    desc = next(sig.parent.findall(addnodes.desc_content), None)
                    text = desc.astext() if desc else ""
                    row = [name, key, key, " ".join(text.split()) + "\n" + sig.astext()]
                    if key in aliases:
                        row.append(aliases[key])
                    rows.append(row)
            for section in doc.findall(nodes.section):
                title = section[0].astext()
                # Index explanations, tables and lists, excluding raw HTML, source
                # code, hidden navigation and the separate API entries above.
                content = " ".join(n.astext() for n in section.children[1:] if isinstance(
                    n, (nodes.paragraph, nodes.bullet_list, nodes.enumerated_list,
                        nodes.definition_list, nodes.table, nodes.container, nodes.caption)))
                rows.append([name, section["ids"][0], title, " ".join(content.split())])
        path = Path(app.outdir) / "_static" / f"catalog-{lang}.js"
        path.write_text("window.manualIndex = " + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";",
                        encoding="utf8")


def render_formula(translator, node):
    """Keep mathematics readable offline without a client-side typesetter."""
    block = isinstance(node, nodes.math_block)
    if block:
        translator.body.append(translator.starttag(node, "div", CLASS="formula"))
    translator.body.append(tex2mathml(node.astext(), as_block=block))
    if block:
        translator.body.append("</div>")
    raise nodes.SkipNode


def setup(app):
    app.add_html_math_renderer("mathml", (render_formula, None), (render_formula, None))
    app.connect("doctree-read", signature_anchors)
    app.connect("html-page-context", page_context)
    app.connect("build-finished", search_catalog)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
