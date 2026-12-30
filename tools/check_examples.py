"""Run the manual's Python downloads from clean directories with an isolated wheel.

Use a full PyCWR environment. Preserve original filenames in the sample directory.
Synthetic records are taken from the built download. Missing inputs, stale
downloads and missing outputs are failures.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from zipfile import ZipFile

SOURCE = Path(__file__).resolve().parents[1] / "source"
OUTPUTS = {
    "first_ppi": "ppi.png",
    "observation": "observation.png",
    "api/displays": "products.png winds.png geographic.png",
    "api/exchange_files": "ZG170-export.bin.bz2 Z9250-export.bin.bz2 ZG170-reflectivity.bin Z9250-reflectivity.bin",
    "api/exchange_methods": "Z9250-31.ar2v Z9250-1.ar2v",
    "api/exchange_nexrad": "Nanjing-MSG31.ar2v Nanjing-MSG1.ar2v",
    "api/network": "grid.json mosaic.nc",
    "api/network_parts": "extent.png diagnostic.png",
    "api/plots": "ppi.png",
    "api/plot_arrays": "coordinates.png",
    "api/viewer": "viewer-ppi.png viewer-ppi_map.png viewer-section.png",
    "cases/cc": "cc.png",
    "cases/export": "ZG170-export/ZG170-copy.bin.bz2 ZG170-export/ZG170.nc",
    "cases/geometry": "peak.png",
    "cases/nanjing": "reflectivity.png velocity.png transect.png nanjing-cappi-3km.png",
    "cases/network": "network.png",
    "cases/polarimetry": "classification.png",
    "cases/rhi": "rhi.png",
    "cases/wind": "vad.png",
    "cases/xad": "xad-ppi.png",
    "guide/draw": "ppi.png legacy.png velocity-black.png map.png section.png pseudo-rhi.png",
    "guide/save_data": "volume.bin.bz2 volume.ar2v cfradial.nc sweeps.nc",
    "guide/CR": "nanjing-cr.png CR-map.png",
    "guide/CAPPI_product": "nanjing-cappi.png CAPPI-map.png",
    "guide/interp": "network.nc",
}
LOOPBACK = {"api/viewer_launch", "api/viewer_restricted"}
PROTOCOL = {"api/readers_sc_cd", "api/readers_pa"}
FIXTURES = PROTOCOL | {"guide/api/readers/sc", "guide/api/readers/pa"}
SERVER = threading.Lock()


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def review_file(path):
    if not path.stat().st_size:
        raise ValueError(f"Empty output {path.name}")
    if path.suffix == ".png":
        from PIL import Image
        with Image.open(path) as image:
            image.verify()
    elif path.suffix == ".nc":
        from netCDF4 import Dataset
        with Dataset(path) as ds:
            if not (ds.groups or ds.variables):
                raise ValueError("NetCDF file has no data")
    elif path.suffix == ".ar2v":
        with path.open("rb") as radar:
            if not radar.read(8).startswith((b"ARCHIVE2", b"AR2V")):
                raise ValueError(f"Unexpected NEXRAD header in {path.name}")
    return {"bytes": path.stat().st_size, "sha256": sha256(path)}


def serve_example(cmd, folder, log):
    """Exercise the actual blocking examples, then close only our own server."""
    with SERVER, subprocess.Popen(cmd, cwd=folder, stdout=log, stderr=subprocess.STDOUT) as proc:
        try:
            deadline = time.monotonic() + 45
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError("Viewer exited before the HTTP check")
                if "Running on http://127.0.0.1:8787" in (folder / "run.log").read_text():
                    with urlopen("http://127.0.0.1:8787/", timeout=8) as response:
                        if response.status != 200 or b"<html" not in response.read().lower():
                            raise ValueError("The viewer did not serve its home page")
                    print("GET /   200   HTML", file=log, flush=True)
                    return
                time.sleep(0.1)
            raise TimeoutError("Viewer failed to start")
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=10)


def run_example(item, args):
    name, source, download = item
    folder = args.results / name
    folder.mkdir(parents=True, exist_ok=False)
    row = {"status": "failed", "sha256": sha256(source)}
    started = time.monotonic()
    try:
        if download is None:
            raise FileNotFoundError("Download missing or different from source")
        script = folder / source.name
        shutil.copyfile(download, script)
        code = script.read_text(encoding="utf-8")
        if name == "cases/rhi":
            from pyart.testing import MDV_RHI_FILE
            inputs = [Path(MDV_RHI_FILE)]
        elif name in FIXTURES:
            inputs = [args.records / ("pa.bin" if name.endswith("pa") else "sc_cd.bin")]
            if name == "api/readers_pa":
                inputs.append(args.records / "pa_interleaved.bin")
        else:
            # Derive required inputs from the manifest even if a local file is absent.
            names = [key for key in args.observations if key in code]
            if name == "guide/interp":
                names = [key for key in args.observations if "_ZG170_" in key]
                if len(names) != 1:
                    raise ValueError("The network guide needs exactly one ZG170 volume")
            inputs = [args.samples / key for key in names]
        row["inputs"] = {p.name: sha256(p) for p in sorted(inputs)}
        for path in inputs:
            if name not in FIXTURES and row["inputs"][path.name] != args.observations[path.name]:
                raise ValueError(f"Wrong observation checksum for {path.name}")
            shutil.copyfile(path, folder / path.name)
        cmd = [sys.executable, "-I", "-u"]
        if args.trace:
            cmd.extend([str(Path(__file__).with_name("trace_example.py")), str(args.trace)])
        cmd.append(script.name)
        if name in PROTOCOL:
            cmd.append("--pyart")
        with (folder / "run.log").open("w") as log:
            if name in LOOPBACK:
                serve_example(cmd, folder, log)
            else:
                subprocess.run(cmd, cwd=folder, stdout=log, stderr=subprocess.STDOUT, timeout=200, check=True)
                if name == "api/readers_pa" and not args.trace:
                    subprocess.run([*cmd[:-1], "pa_interleaved.bin"], cwd=folder, stdout=log,
                                   stderr=subprocess.STDOUT, timeout=200, check=True)
        row["outputs"] = {p: review_file(folder / p) for p in OUTPUTS.get(name, "").split()}
        if name in FIXTURES:
            row["status"] = "fixture"
        else:
            row["status"] = "passed"
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        row["error"] = str(exc)
    row["seconds"] = round(time.monotonic() - started, 3)
    print(name, row["status"], row.get("error", ""), flush=True)
    return name, row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("samples", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--trace", type=Path, help="Optional second pass with the installed API inventory CSV")
    parser.add_argument("--guides", type=Path, help="Also run the inline examples from check_site.py --extract")
    args = parser.parse_args()
    if args.trace:
        args.trace = args.trace.resolve()
    import pycwr
    if not sys.flags.isolated or pycwr.__version__ != "1.1.0" or not Path(pycwr.__file__).is_relative_to(sys.prefix):
        raise SystemExit("Use python -I with PyCWR 1.1.0.")
    os.environ.update(MPLBACKEND="Agg", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    args.results.mkdir(parents=True, exist_ok=False)
    with Path(__file__).with_name("observations.csv").open(encoding="utf-8") as manifest:
        args.observations = {r["filename"]: r["sha256"] for r in csv.DictReader(manifest)}
    downloads = {(p.name, sha256(p)): p for p in (args.build / "_downloads").rglob("*.py")}
    examples = SOURCE / "examples"
    archive = examples / "protocol-fixtures.zip"
    built, = (args.build / "_downloads").rglob(archive.name)
    if sha256(built) != sha256(archive):
        raise ValueError("The protocol test download differs from its source")
    args.records = args.results / "records"
    args.records.mkdir()
    with ZipFile(built) as records:
        for name in ("pa.bin", "sc_cd.bin", "pa_interleaved.bin"):
            (args.records / name).write_bytes(records.read(name))
    items = {p.relative_to(examples).with_suffix("").as_posix(): p for p in examples.rglob("*.py")}
    items["observation"] = SOURCE / "_static" / "examples" / "observation.py"
    tasks = [(name, path, downloads.get((path.name, sha256(path)))) for name, path in sorted(items.items())]
    if args.guides:
        guides = sorted(args.guides.rglob("*.py"))
        if not guides:
            raise SystemExit("No extracted guide examples")
        for path in guides:
            name = path.relative_to(args.guides).with_suffix("").as_posix()
            tasks.append(("guide/" + name, path, path))
    with ThreadPoolExecutor(args.jobs) as workers:
        results = dict(workers.map(lambda task: run_example(task, args), tasks))
    (args.results / "summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    failed = [k for k, v in results.items() if v["status"] == "failed"]
    print(len(results), "examples,", len(failed), "failures,", sum(v["status"] == "fixture" for v in results.values()), "fixtures")
    if failed:
        raise SystemExit(", ".join(failed))


if __name__ == "__main__":
    main()
