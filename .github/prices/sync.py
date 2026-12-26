"""Plan a release, check the exact files and both ZIPs, then write only the approved paths."""
import argparse
import csv
import io
import json
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, date, timezone
from pathlib import Path

from source import load_source, require, validate, CONCEPT, FINISH, MODULAR, WARM
from render import render, FIND, COMPARE

ROOT = Path(__file__).resolve().parents[2]


def plan(root, snapshot, now):
    offers = load_source(root/"prices/offers.json")
    day, values = validate(snapshot, offers, now)
    changed = sum(row["price_rub"] != values[row["id"], row["package"]] for row in offers)
    before = max(date.fromisoformat(x["checked_at"]) for x in offers)
    require(before <= day, "Refusing an older snapshot")
    due = (day-before).days >= 30
    verified = day if changed or due or not (root/"prices/status.json").exists() else before
    files = render(root, offers, values, verified)
    # Validate both representations and prove that the rendered result is stable.
    rows = json.loads(files["prices/offers.json"])
    flat = list(csv.DictReader(io.StringIO(files["prices/offers.csv"].decode())))
    require(len(flat) == len(rows) == 401, "CSV coverage")
    for row, item in zip(rows, flat):
        require(item == {k: "" if v is None else str(v) for k,v in row.items()}, "CSV/JSON mismatch")
        require(row["price_rub"] == values[row["id"], row["package"]], "Published price mismatch")
    modular = {(r["id"], r["package"]): r for r in rows if r["technology"] == "модульный"}
    require(set(modular) == {(slug, pack) for slug in MODULAR | {CONCEPT} for pack in (WARM, FINISH)},
            "Unexpected modular package set")
    for key, row in modular.items():
        require(row["foundation"] == row["assembly"] == "included"
                and row["delivery"] == row["external_networks"] == "extra"
                and row["project_source"] == f"https://keystroy.ru/proekty/{key[0]}/",
                f"Review modular package terms and source: {key}")
    return files, values, changed


def check_skills(files, values):
    with tempfile.TemporaryDirectory() as work:
        for skill in (FIND, COMPARE):
            archive = zipfile.ZipFile(io.BytesIO(files[skill+".zip"]))
            archive.extractall(work)  # Only the fixed paths constructed by package().
            cwd = Path(work)/skill
            require((cwd/"data/prices/offers.json").read_bytes() == files["prices/offers.json"],
                    "Snapshot differs in ZIP")
            def run(script, *args):
                return subprocess.check_output([sys.executable, "-B", "scripts/"+script, "--offline", *args],
                                               text=True, cwd=cwd, timeout=15)
            if skill == FIND:
                text = run("find_houses.py", "--kind", "packages", "--q", CONCEPT)
                filtered = run("find_houses.py", "--kind", "packages", "--q", CONCEPT,
                               "--price-max", str(values[CONCEPT, FINISH]-1))
                require("Найдено 0" in filtered, "Missing amount entered budget filter")
                distinct = run("find_houses.py", "--kind", "packages", "--q", "644")
                require("Найдено 3" in distinct and "proekt-kontur" in distinct, "Model number collision")
            else:
                text = run("compare_offers.py", "--id", CONCEPT)
            offers = json.loads(files["prices/offers.json"])
            for slug in sorted(MODULAR | {CONCEPT}):
                output = (run("find_houses.py", "--kind", "packages", "--q", slug) if skill == FIND
                          else run("compare_offers.py", "--id", slug))
                for row in (r for r in offers if r["id"] == slug):
                    require(all(row[k] and row[k] in output for k in
                                ("package", "project_source", "included_details", "limitations")),
                            f"Missing modular terms in {skill}: {slug} {row['package']}")
            require("индивидуальный расчёт" in text.lower()
                    and str(values[CONCEPT, FINISH]) in text.replace(" ", "").replace("\xa0", ""),
                    f"Missing or ambiguous prices in {skill}")


def apply(root, files):
    paths = []
    for path, data in files.items():
        dest = root/path
        require(not dest.is_symlink() and dest.resolve().is_relative_to(root.resolve()), "Unsafe path")
        if not dest.exists() or dest.read_bytes() != data:
            paths.append(path)
    for path in paths:
        (root/path).write_bytes(files[path])
    return paths


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("snapshot")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    snapshot = load_source(args.snapshot)
    now = datetime.now(timezone.utc)
    files, values, changed = plan(ROOT, snapshot, now)
    check_skills(files, values)
    print(f"Checked 400 numeric prices and 1 individual calculation. Changes: {changed}")
    if args.write:
        paths = apply(ROOT, files)
        require(plan(ROOT, snapshot, now)[0] == files, "Unstable release")
        print(f"Updated {len(paths)} files")
    else:
        print("Dry run, no writes")


if __name__ == "__main__":
    main()
