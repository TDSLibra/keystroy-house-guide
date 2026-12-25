"""Publish the two verified ZIPs together. Never replace or delete an old asset."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

REPO = "TDSLibra/keystroy-house-guide"
FILES = ("find-keystroy-houses.zip", "compare-house-offers.zip")


def command(*args):
    return subprocess.check_output(args, text=True, timeout=100).strip()


def api(path):
    return json.loads(command("gh", "api", f"repos/{REPO}/{path}"))


def matches(release, expected, *, draft=False):
    assets = release.get("assets", [])
    return (len(assets) == len(FILES) and release["draft"] is draft and not release.get("prerelease")
            and {a["name"]: a.get("digest") for a in assets if a["state"] == "uploaded"} == expected)


def publish():
    sha = command("git", "rev-parse", "HEAD")
    if not re.fullmatch(r"[a-f0-9]{40}", sha) or api("commits/main")["sha"] != sha:
        raise RuntimeError("Branch has advanced. Skip publication and check again on next run.")
    verified = json.loads(Path("prices/status.json").read_bytes())["sha256"]
    expected = {}
    for name in FILES:
        path = Path(name)
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != verified[name]:
            raise RuntimeError("Unexpected ZIP contents")
        expected[name] = "sha256:" + verified[name]
    if command("git", "status", "--porcelain", "--", *FILES, "prices/status.json"):
        raise RuntimeError("Files differ from the committed snapshot")
    releases = api("releases?per_page=5")
    if any(not r["draft"] and not r["prerelease"] for r in releases):
        latest = api("releases/latest")
        if matches(latest, expected):
            print("Both current ZIPs are already available")
            return
        if not latest["tag_name"].startswith("skills-"):
            raise RuntimeError("Unexpected release series")
    tag = "skills-" + sha[:16]
    if not any(r["tag_name"] == tag for r in releases):
        command("gh", "release", "create", tag, *FILES, "--repo", REPO, "--target", sha,
            "--draft", "--title", "Навыки Кейстрой · " + sha[:8],
            "--notes", "Поиск домов и сравнение смет. Инструкции, источники и дата цен входят в архивы. "
            "Перед запуском проверьте содержимое. https://tdslibra.github.io/keystroy-house-guide/")
    drafts = [r for r in api("releases?per_page=5") if r["tag_name"] == tag]
    if (len(drafts) != 1 or drafts[0].get("target_commitish") != sha
            or not matches(drafts[0], expected, draft=True)):
        raise RuntimeError("Incomplete or unexpected draft. Inspect without overwriting it.")
    release_id = int(drafts[0]["id"])
    if api("commits/main")["sha"] != sha:
        raise RuntimeError("Newer commit arrived during upload. Leaving this draft unpublished.")
    command("gh", "api", "--method", "PATCH", f"repos/{REPO}/releases/{release_id}",
            "-F", "draft=false", "-f", "make_latest=true", "--silent")
    latest = api("releases/latest")
    if (latest["tag_name"] != tag or latest["id"] != release_id or not matches(latest, expected)
            or api("commits/main")["sha"] != sha):
        raise RuntimeError("Release read-back failed")
    print("Both release digests confirmed")


if __name__ == "__main__":
    publish()
