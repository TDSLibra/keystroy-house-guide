"""Read only price fields from the published catalog. Never commit the raw response."""
import hashlib
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collections import defaultdict

URL = "https://keystroy.ru/wp-json/keystroy/v1/manager-catalog"
MSK = timezone(timedelta(hours=3))
BOX, WARM, WHITE, FINISH = "Коробка", "Тёплый контур", "White Box", "С чистовой отделкой"
CONCEPT = "proekt-konczept"
MODULAR = {"proekt-balans", "proekt-komfort", "proekt-optimum"}
INDIVIDUAL = (CONCEPT, WARM)
KEYS = {(CONCEPT, FINISH): "listed", INDIVIDUAL: "unconfirmed"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def terms_digest(item, details):
    """Exclude changing prices and unrelated marketing copy from the reviewed scope."""
    gas = details["gasPackages"]
    profile = {
        "post": item["project_id"], "floors": item["floors"],
        "areas": {key: (details["fields"].get(key) or {}).get("value")
                  for key in ("area", "livingArea", "areaWithOutdoor")},
        "packages": {row["name"]: row["period"] for row in details["packages"]},
    }
    if gas:
        profile["roof"] = gas["model"]["roof"]
        profile["work"] = {key: row["cards"] for key, row in gas["packages"].items()}
    else:
        # Manual projects have no separate work cards in this feed.
        profile["description"] = details["description"]
    data = json.dumps(profile, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def validate(snapshot, offers, now):
    require(snapshot["catalog_schema_version"] == "keystroy.manager-source.v1"
            and snapshot["schema_version"] == "keystroy.project.v1"
            and snapshot["details"]["schema"] == "keystroy.project-details.v1", "Unexpected schema")
    stamp = datetime.fromisoformat(snapshot["generated_at"].replace("Z", "+00:00"))
    require(-300 <= (now - stamp).total_seconds() <= 3600, "Stale or future response")
    require(snapshot["details"]["generatedAt"] == snapshot["generated_at"], "Mixed snapshots")
    expected = defaultdict(dict)
    for row in offers:
        slug, package = row["id"], row["package"]
        require(package not in expected[slug], f"Duplicate local offer {slug}")
        expected[slug][package] = row
    require(len(expected) == 135 and len(offers) == 401 and "proekt" not in expected,
            "Unexpected local catalog coverage")
    baseline = load_source(Path(__file__).with_name("reviewed-terms.json"))
    require(set(baseline) == set(expected), "Review catalog coverage before publishing")
    values, ids = {}, set()
    for item in snapshot["items"]:
        slug = item["slug"]
        if slug not in expected:
            continue
        pid = item["project_id"]
        require(pid == f"wp:{item['post_id']}" and pid not in ids, f"Bad identifier {slug}")
        ids.add(pid)
        page = "https://keystroy.ru/proekty/" + slug + "/"
        details = snapshot["details"]["projects"][pid]
        base = item["price"]
        require(item["canonical_url"] == details["sourceUrl"] == page
                and item["record_type"] == "project" and item["source_type"] == "proekty"
                and item["publication_status"] == "publish" and details["status"] == "verified"
                and base["currency"] == "RUB" and base["kind"] == "from", f"Card changed {slug}")
        if slug == CONCEPT:
            labels = {FINISH: FINISH}
            require(base.get("package_label") == FINISH and item["area_m2"] == 103
                    and "тёплый контур рассчитывается индивидуально" in details["description"].casefold(),
                    "Concept package changed")
        elif slug in MODULAR:
            labels = {"smart": WARM, "comfort": FINISH}
        else:
            labels = {BOX: BOX, WARM: WARM, WHITE: WHITE}
        gas = BOX in labels
        category = "projects.gas-concrete" if gas else "projects.modular"
        require(item["primary_category_path"] == category, f"Technology changed {slug}")
        packages = details["packages"]
        require(len(packages) == len(labels) and {x["name"] for x in packages} == set(labels),
                f"Incomplete or ambiguous packages {slug}")
        amounts = {}
        for pack in packages:
            amount = pack["price"]
            require(pack["currency"] == "RUB" and type(amount) is int and 1000000 <= amount < 1000000000,
                    f"Unexpected amount or currency {slug}")
            amounts[labels[pack["name"]]] = amount
        ordered = [amounts[name] for name in labels.values()]
        require(ordered == sorted(set(ordered)) and base["amount"] == ordered[0], f"Price conflict {slug}")
        if gas:
            data = details["gasPackages"]
            require(data and data["schema"] == "keystroy.manager-gas-packages.v1"
                    and data["model"]["postId"] == item["post_id"]
                    and data["model"]["area"] == item["area_m2"]
                    and data["model"]["masterPrice"] == base["amount"], f"Missing gas model {slug}")
            for name, package in (("box", BOX), ("warm", WARM), ("white", WHITE)):
                block = data["packages"][name]
                require(block["name"] == package and block["price"] == amounts[package],
                        f"Price differs in the work specification {slug}")
        require(terms_digest(item, details) == baseline[slug], f"Review package scope for {slug}")
        if slug == CONCEPT:
            amounts[WARM] = None
        require(set(amounts) == set(expected[slug]), f"Package mapping changed {slug}")
        for package, value in amounts.items():
            key = slug, package
            row = expected[slug][package]
            kind = KEYS.get(key, "listed" if package == FINISH else "from")
            require(key not in values and row["project_source"] == page
                    and row["inside_m2"] == item["area_m2"] and row["price_type"] == kind
                    and row["technology"] == ("газобетон" if gas else "модульный")
                    and row["project"].partition("№")[2].strip() == str(item["project_number"]),
                    f"Identity or terms changed {slug}")
            previous = row["price_rub"]
            if key == INDIVIDUAL:
                require(previous is None and value is None, "Individual calculation must stay empty")
            else:
                require(type(previous) is int and previous * 0.5 <= value <= previous * 1.5,
                        f"Unusual price change, review {slug}")
            values[key] = value
    require(len(values) == 401 and len(ids) == 135 and values[INDIVIDUAL] is None,
            "Incomplete response. Keeping previous prices.")
    return stamp.astimezone(MSK).date(), values


def load_source(path):
    require(Path(path).stat().st_size <= 16_000_000, "Response too large")
    return json.loads(Path(path).read_text(encoding="utf-8"))


if __name__ == "__main__":
    import sys
    offers = load_source("prices/offers.json")
    day, values = validate(load_source(sys.argv[1]), offers, datetime.now(timezone.utc))
    changed = sum(row["price_rub"] != values[row["id"], row["package"]] for row in offers)
    print(f"{day}: 135 projects, 400 amounts, 1 individual calculation, {changed} changes")
