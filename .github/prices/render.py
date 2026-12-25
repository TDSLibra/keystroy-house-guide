"""Synchronize existing price fields. Keep reviewed text, links and historical evidence intact."""
import csv
import hashlib
import io
import json
import re
import zipfile

from source import BOX, WARM, WHITE, FINISH, INDIVIDUAL, CONCEPT, require

DUB = "proekt-dubrovskij"
CARDS = {
    "dub-657-box": (DUB, BOX), "dub-657-warm": (DUB, WARM), "dub-657-white": (DUB, WHITE),
    "concept-warm": INDIVIDUAL, "concept-finish": (CONCEPT, FINISH),
}
FIND, COMPARE = "find-keystroy-houses", "compare-house-offers"
DOCS = {
    "README.md": "total inside db dw dx cf kb kw kx mw mf bw bf ow of cf",
    "data/README.md": "cf", "prices/README.md": "cf", "catalog/README.md": "kb kw kx",
    "sources.md": "cf",
    "example.md": "cf dw", "guides/comparison.md": "dw dw cf", "guides/modulnyj-dom.md": "cf",
    "guides/gazobeton.md": "db dw dx dw total inside difference", "guides/visit.md": "sb sw sx ow of",
}
for name in ("comparison", "gazobeton", "modulnyj-dom", "visit", "example"):
    DOCS[f"guides/{name}/index.html"] = DOCS["example.md" if name == "example" else f"guides/{name}.md"]
# Price references are bound to projects even if several projects have the same price today.
PROJECTS = {"d": DUB, "c": CONCEPT, "k": "proekt-kontur", "s": "proekt-sfera",
            "m": "proekt-komfort", "b": "proekt-balans", "o": "proekt-optimum"}
PACKAGES = {"b": BOX, "w": WARM, "x": WHITE, "f": FINISH}
AMOUNT = re.compile(r"\b\d{1,3}(?: \d{3}){1,2}\b")
PRICE_DATE = re.compile(r"Цены сверены \d{2}\.\d{2}\.\d{4}")
ROW = re.compile(r'<tr data-tech="[^"]*".*?</tr>', re.S)


def money(amount):
    return f"{amount:,}".replace(",", " ")


def as_json(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def as_csv(rows, header):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=header, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def amount(values, ref):
    if ref in ("inside", "total", "difference"):
        warm = values[DUB, WARM]
        inside, total = (warm + 50) // 101, (warm + 63) // 126
        return {"inside": inside, "total": total, "difference": inside - total}[ref]
    return values[PROJECTS[ref[0]], PACKAGES[ref[1]]]


def replace_refs(text, refs, old, new, name):
    keys = refs.split()
    require(AMOUNT.findall(text) == [money(amount(old, k)) for k in keys],
            f"Price references changed in {name}")
    replacements = iter(money(amount(new, k)) for k in keys)
    return AMOUNT.sub(lambda _: next(replacements), text)


def render_home(text, old, new, day):
    # Extract the table first. Match each row by URL, every amount by visible package.
    rows, seen = [], set()
    def table(match):
        row = match[0]
        slug = re.search(r'<th [^>]+><a href="https://keystroy.ru/proekty/([^/]+)/"', row)[1]
        def cell(cell_match):
            key = slug, cell_match[1]
            require(key in old and key not in seen, f"Unexpected package in HTML {slug}")
            seen.add(key)
            if key == INDIVIDUAL:
                require("Индивидуальный расчёт" in cell_match[2] and "₽" not in cell_match[2],
                        "Unexpected warm price for Concept")
                return cell_match[0]
            prefix = "" if key[1] == FINISH else "от "
            require(cell_match[2] == prefix + money(old[key]) + " ₽", f"Price mismatch in HTML {slug}")
            return cell_match[0].replace(money(old[key]), money(new[key]))
        rows.append(re.sub(r"<div><span>([^<]+)</span> <b>(.*?)</b></div>", cell, row))
        return "<!--project-row-->"
    text = ROW.sub(table, text)
    require(len(rows) == 143 and seen == set(old), "Unexpected table coverage")
    text = replace_refs(text, "db dw dx cf dw db dw dx cf cf", old, new, "selectors and previews")
    for card, key in CARDS.items():
        pattern = rf'(<option value="{card}" data-date=")[^"]+(" data-price=")([^"]+)'
        matches = re.findall(pattern, text)
        label = "Индивидуальный расчёт" if key == INDIVIDUAL else (
            ("" if key[1] == FINISH else "от ") + money(new[key]) + " ₽")
        require(len(matches) == 2 and all(m[2] == label for m in matches), f"Invalid selector {card}")
        text = re.sub(pattern, lambda m: m[1]+day+m[2]+m[3], text)
    restored = iter(rows)
    return re.sub("<!--project-row-->", lambda _: next(restored), text)


def package(root, changes, skill):
    def read(path):
        return changes[path] if path in changes else (root / path).read_bytes()
    files = {"SKILL.md": read(f"skills/{skill}/SKILL.md"),
             "data/prices/offers.json": read("prices/offers.json"),
             "scripts/current_prices.py": read(f"skills/{COMPARE}/scripts/current_prices.py")}
    if skill == FIND:
        files["scripts/find_houses.py"] = read(f"skills/{FIND}/scripts/find_houses.py")
        for path in ("catalog/projects.json", "completed-houses/houses.json", "services/service-sources.json"):
            files["data/"+path] = read(path)
    else:
        for path in ("references/key-stroy.md", "scripts/check_dates.py", "scripts/compare_offers.py"):
            files[path] = read(f"skills/{skill}/{path}")
    content = io.BytesIO()
    with zipfile.ZipFile(content, "w") as archive:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo(skill + "/" + path)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(content) as archive:
        require(archive.testzip() is None and all(archive.read(skill + "/" + p) == data
                                                for p, data in files.items()), "ZIP verification failed")
    return content.getvalue()


def render(root, offers, values, verified):
    """Build the entire release in memory. All source content except prices stays local."""
    previous = {(x["id"], x["package"]): x["price_rub"] for x in offers}
    require(previous.keys() == values.keys(), "Different project/offer list")
    day, iso = verified.strftime("%d.%m.%Y"), verified.isoformat()
    result = {}
    def read(path):
        return (root/path).read_text(encoding="utf-8")
    refreshed = [dict(x, price_rub=values[x["id"], x["package"]], checked_at=iso) for x in offers]
    result["prices/offers.json"] = as_json(refreshed)
    result["prices/offers.csv"] = as_csv(refreshed, next(csv.reader(io.StringIO(read("prices/offers.csv")))))
    cards = list(csv.DictReader(io.StringIO(read("data/offers.csv"))))
    require(len(cards) == 5 and {x["id"] for x in cards} == set(CARDS), "Bad examples")
    for row in cards:
        path = "data/" + row["id"] + ".json"
        card = json.loads(read(path))
        key = CARDS[row["id"]]
        require(card["id"] == row["id"] and card["package"] == row["package"] == key[1]
                and card["price"]["rub"] == previous[key], f"Bad example {path}")
        row["as_of"] = card["as_of"] = iso
        row["price_rub"] = card["price"]["rub"] = values[key]
        result[path] = as_json(card)
    result["data/offers.csv"] = as_csv(cards, list(cards[0]))
    sitemap = read("sitemap.xml")
    for path in ["index.html", *DOCS]:
        original = read(path)
        doc = (render_home(original, previous, values, day) if path == "index.html"
               else replace_refs(original, DOCS[path], previous, values, path))
        doc, count = PRICE_DATE.subn("Цены сверены " + day, doc)
        require(count == 1, f"Missing price date in {path}")
        if path.endswith("index.html") and doc != original:
            page = path[:-len("index.html")]
            pattern = r"(<loc>https://tdslibra.github.io/keystroy-house-guide/" + re.escape(page) + r"</loc><lastmod>)[^<]+"
            sitemap, count = re.subn(pattern, lambda m: m[1]+iso, sitemap)
            require(count == 1, "Missing sitemap URL " + path)
            doc = re.sub(r'("dateModified":")[^"]+', lambda m: m[1]+iso, doc)
        result[path] = doc.encode()
    result["sitemap.xml"] = sitemap.encode()
    index = json.loads(read("knowledge.json"))
    index["prices_verified_on"] = iso
    result["knowledge.json"] = as_json(index)
    for skill in (FIND, COMPARE):
        result[skill+".zip"] = package(root, result, skill)
    result["prices/status.json"] = as_json({
        "verified_on": iso, "projects": 135, "numeric_prices": 400, "individual": 1,
        "sha256": {p: hashlib.sha256(result[p]).hexdigest()
                   for p in ("prices/offers.json", "prices/offers.csv", FIND+".zip", COMPARE+".zip")}
    })
    return result
