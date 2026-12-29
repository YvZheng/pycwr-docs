"""Join installed API signatures to bilingual Sphinx targets and verified examples."""
import argparse
import ast
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
from bs4 import BeautifulSoup


def normalized(signature):
    """Compare defaults, positional-only and keyword-only markers, ignoring whitespace."""
    if not signature:
        return ""
    try:
        return ast.dump(ast.parse(f"def f{signature}: pass").body[0].args)
    except SyntaxError:
        return signature.strip()


def targets(folder):
    found = {}
    for p in folder.rglob("*.html"):
        page = BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser")
        downloads = {Path(a["href"]).name for a in page.select("a.download[href]")}
        for sig in page.select(".sig[id]"):
            symbol = sig["id"]
            if symbol in found:
                raise ValueError(f"Duplicate API target {symbol}")
            params = [arg.get_text().strip() for arg in sig.select(".sig-param")]
            signature = f"({', '.join(params)})" if sig.select_one(".sig-paren") else ""
            desc = sig.find_next_sibling("dd")
            found[symbol] = (p.relative_to(folder.parent).as_posix() + "#" + symbol,
                             signature, bool(desc and desc.get_text(strip=True)), downloads)
    return found


def evidence(build, clean, traced):
    hits = defaultdict(lambda: defaultdict(set))
    if bool(clean) != bool(traced):
        raise ValueError("Provide both --clean and --traced for execution coverage")
    if not clean:
        return hits
    clean_results = json.loads((clean / "summary.json").read_text())
    traced_results = json.loads((traced / "summary.json").read_text())
    if clean_results.keys() != traced_results.keys():
        raise ValueError("Unmodified and traced runs have different scripts")
    downloads = {(p.name, sha256(p.read_bytes()).hexdigest())
                 for p in (build / "_downloads").rglob("*.py")}
    tested = {(Path(script).name + ".py", run["sha256"]) for script, run in clean_results.items()
              if not script.startswith("guide/")}
    if tested != downloads:
        raise ValueError("Tested scripts differ from the downloads in this build")
    for script, run in clean_results.items():
        second = traced_results[script]
        if run["status"] not in ("passed", "fixture") or run["status"] != second["status"]:
            raise ValueError(f"Failed execution of {script}")
        if run["sha256"] != second["sha256"] or run["inputs"] != second["inputs"]:
            raise ValueError(f"Inputs changed for {script}")
        trace = json.loads((traced / script / "trace.json").read_text())
        for mode, names in trace.items():
            for name in names:
                hits[name][mode].add(script + ".py")
    return hits


def audit(args):
    zh = targets(args.build / "api")
    en = targets(args.build / "en" / "api")
    with args.inventory.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    hits = evidence(args.build, args.clean, args.traced)
    issues = []
    totals = Counter()
    counts = Counter()
    for row in rows:
        name = row["symbol"]
        counts[row["kind"]] += 1
        linked = []
        for lang, pages in (("zh", zh), ("en", en)):
            link, signature, text, scripts = pages.get(name, ("", "", False, set()))
            linked.append(scripts)
            row[lang] = ("en/" if lang == "en" else "") + link
            if not link or not text:
                issues.append(f"{lang} {name}: missing documentation")
            elif normalized(signature) != normalized(row["signature"]):
                issues.append(f"{lang} {name}: {signature} != {row['signature']}")
        matched = hits[name]
        modes = ("called", "read", "returned", "entered", "raised", "present")
        for mode in modes:
            row[mode] = " ".join(sorted(matched[mode]))
        examples = set().union(*matched.values())
        # Prefer a direct call or read to observing an attribute on a result object.
        shared = set.intersection(*linked)
        row["example"] = next((s for mode in modes for s in sorted(matched[mode])
                               if not s.startswith("guide/") and Path(s).name in shared), "")
        if examples and not row["example"]:
            issues.append(f"{name}: no verified example linked on both API pages")
        if not examples:
            status = "unobserved"
            if args.clean:
                issues.append(f"{name}: no execution evidence")
        elif all(s in ("api/readers_sc_cd.py", "api/readers_pa.py",
                       "guide/api/readers/sc.py", "guide/api/readers/pa.py") for s in examples):
            status = "protocol-fixture"
        else:
            status = next(k for k in modes if matched[k])
        row["evidence"] = status
        totals[status] += 1
    with args.output.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "symbols", dict(counts), "evidence", dict(totals), "issues", len(issues))
    if issues:
        raise SystemExit("\n".join(issues))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("build", "inventory", "output"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--clean", type=Path)
    parser.add_argument("--traced", type=Path)
    audit(parser.parse_args())
