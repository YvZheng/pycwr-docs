"""Check the built manual, local search targets and optional older builds."""
from argparse import ArgumentParser
from collections import Counter
import csv
import json
from pathlib import Path
from unicodedata import normalize
from urllib.parse import urljoin, urlsplit, unquote

from bs4 import BeautifulSoup


def parse(file):
    return BeautifulSoup(file.read_text(encoding="utf-8"), "html.parser")


def check_code(pages, root, export, errors):
    """Match bilingual Python blocks and extract the self-contained tutorial pages."""
    scripts = [file.read_text(encoding="utf-8") for file in (root / "_downloads").rglob("*.py")]
    total = inline = guides = 0
    if export:
        export.mkdir(parents=True, exist_ok=False)
    for path, page in pages.items():
        if path.startswith("en/") or "en/" + path not in pages:
            continue
        zh, en = ([pre.get_text().strip() for pre in doc.select("article .highlight-python pre")]
                  for doc in (page, pages["en/" + path]))
        if zh != en:
            errors.append(f"{path} bilingual example mismatch")
        total += len(zh)
        if any(not any(block in script for script in scripts) for block in zh):
            inline += len(zh)
            guides += 1
            if export:
                target = export / Path(path).with_suffix(".py")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("\n\n".join(zh) + "\n", encoding="utf-8")
    print(total, "paired Python blocks,", inline, "inline blocks on", guides, "pages")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("previous", nargs="*", type=Path)
    parser.add_argument("--extract", type=Path, help="Save rendered inline examples to a new directory")
    args = parser.parse_args()
    root = args.build
    pages = {p.relative_to(root).as_posix(): parse(p) for p in root.rglob("*.html")}
    ids, links, errors = {}, set(), []
    # Sphinx flattens figure paths into _images. A case-insensitive volume
    # must not silently replace a different observation or a legacy image.
    filenames = {item.relative_to(root).as_posix() for item in root.rglob("*") if item.is_file()}
    portable = {}
    for name in sorted(filenames):
        previous = portable.setdefault(normalize("NFC", name).casefold(), name)
        if previous != name:
            errors.append(f"case-insensitive path collision: {previous} and {name}")
    check_code(pages, root, args.extract, errors)
    for path, page in pages.items():
        counter = Counter(t["id"] for t in page.select("[id]"))
        ids[path] = set(counter)
        for key, count in counter.items():
            if count > 1:
                errors.append(f"{path} duplicate #{key}")
        for tag in page.select("a[href],img[src],script[src],link[href]"):
            href = tag.get("href") or tag.get("src", "")
            url = urlsplit(urljoin("/" + path, href))
            if not url.scheme and not url.netloc:
                links.add((unquote(url.path.lstrip("/")), unquote(url.fragment)))
        if path in ("genindex.html", "search.html", "py-modindex.html"):
            continue
        redirect = page.find("meta", attrs={"http-equiv": "refresh"})
        if redirect:
            link = page.select_one("a[href]")
            if not link or redirect["content"] != "0; url=" + link["href"]:
                errors.append(f"{path} inconsistent redirect")
            continue
        target = path[3:] if path.startswith("en/") else "en/" + path
        switch = page.select_one(".switch")
        if not switch or urljoin("/" + path, switch["href"]) != "/" + target:
            errors.append(f"{path} invalid language switch")
        if path not in ("index.html", "en/index.html"):
            for selector in (".chapters", "#drawer"):
                here = page.select(f"{selector} [aria-current=page]")
                if len(here) != 1 or urljoin("/" + path, here[0]["href"]) != "/" + path:
                    errors.append(f"{path} inconsistent {selector} navigation")
        for item in page.select("article p,article dt"):
            if "`" in item.get_text() or item.select_one(".problematic"):
                errors.append(f"{path} invalid markup: {item.get_text(strip=True)[:75]}")
    for path, fragment in sorted(links):
        if path not in filenames or (fragment and path in ids and fragment not in ids[path]):
            errors.append(f"broken link {path}#{fragment}")
    with (root / "_static/api-coverage.csv").open(encoding="utf-8-sig", newline="") as stream:
        inventory = list(csv.DictReader(stream))
    for lang in ("zh", "en"):
        script = (root / "_static" / f"catalog-{lang}.js").read_text(encoding="utf-8")
        rows = json.loads(script.partition(" = ")[2].rstrip(";\n"))
        targets = {}
        for doc, anchor, title, snippet, *extra in rows:
            if anchor.startswith("pycwr."):
                for name in [anchor, *(extra[0] if extra else [])]:
                    if name in targets:
                        errors.append(f"{lang} duplicate API search name {name}")
                    targets[name] = f"{doc}.html#{anchor}"
            if any(fragment in snippet for fragment in ("<span", "<div", "</a>", "../")):
                errors.append(f"{lang} raw markup or path in search: {doc}#{anchor}")
            if doc.startswith("en/") != (lang == "en") or anchor not in ids.get(doc + ".html", ()):
                errors.append(f"{lang} search target {doc}#{anchor} ({title})")
        for item in inventory:
            for name in [item["symbol"], *item["aliases"].split()]:
                if targets.get(name) != item[lang]:
                    errors.append(f"{lang} wrong search destination for {name}")
        print(lang, len(rows), "search targets,", len(targets), "API names")
    for before in args.previous:
        checked = 0
        for old in before.rglob("*.html"):
            path = old.relative_to(before).as_posix()
            if path not in pages:
                errors.append(f"missing page {path}")
                continue
            for tag in parse(old).select("section[id],span[id],dt[id],table[id],.hero[id],.tasks[id]"):
                checked += 1
                if tag["id"] not in ids[path]:
                    errors.append(f"legacy {path}#{tag['id']} {tag.get_text(strip=True)[:32]}")
        assets = [file.relative_to(before) for folder in ("_images", "_downloads")
                  for file in (before / folder).rglob("*") if file.is_file()]
        for asset in assets:
            if asset.as_posix() not in filenames:
                errors.append(f"missing legacy file {asset}")
        print(before.name, checked, "legacy targets,", len(assets), "files")
    print(len(pages), "pages,", len(links), "distinct links,", len(errors), "errors")
    if errors:
        raise SystemExit("\n".join(errors))


if __name__ == "__main__":
    main()
