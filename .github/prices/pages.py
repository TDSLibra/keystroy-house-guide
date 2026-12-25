"""Read back the version published by GitHub Pages, without credentials or redirects."""
import argparse
import hashlib
import subprocess
import sys
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

BASE = "https://tdslibra.github.io/keystroy-house-guide/"
ROOT = Path(__file__).resolve().parents[2]


def matches(path):
    expected = (ROOT/path).read_bytes()
    target = BASE+path.removesuffix("index.html")+"?release="+hashlib.sha256(expected).hexdigest()[:16]
    result = subprocess.run(["curl","-fsS","--compressed","--max-filesize","4000000",
                             "--proto","=https","--connect-timeout","6","--max-time","14",target],
                            stdout=subprocess.PIPE)
    return result.returncode == 0 and result.stdout == expected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args()
    status = "prices/status.json"
    if args.probe:
        return 0 if matches(status) else 1
    paths = [status, "index.html", "data/offers.csv", "knowledge.json",
             "prices/offers.json", "prices/offers.csv", "compare-house-offers.zip", "find-keystroy-houses.zip"]
    pending = paths
    with ThreadPoolExecutor(max_workers=4) as pool:
        for pause in (0, 10, 15, 20, 25, 30):
            time.sleep(pause)
            pending = [p for p, ok in zip(pending, pool.map(matches, pending)) if not ok]
            if not pending:
                print(f"GitHub Pages verified: {len(paths)} files including both skills")
                return 0
            print("Waiting for Pages:", ", ".join(pending), flush=True)
    return 1


if __name__ == "__main__":
    sys.exit(main())
