#!/usr/bin/env python3
"""Read-only lookup across the public KeyStroy house-guide JSON data."""

import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path


FILES = {
    "houses": ("completed-houses/houses.json", "houses"),
    "projects": ("catalog/projects.json", "projects"),
    "packages": ("prices/offers.json", None),
    "services": ("services/service-sources.json", "services"),
}
KINDS = ("houses", "projects", "packages", "services")


def locate_data(explicit, script_path):
    if explicit:
        return Path(explicit).expanduser().resolve()
    skill_dir = script_path.resolve().parents[1]
    checkout_root = skill_dir.parents[1]
    for candidate in (skill_dir / "data", checkout_root):
        if all((candidate / relative).is_file() for relative, _ in FILES.values()):
            return candidate
    return skill_dir / "data"


def read_records(data_dir, fresh_prices=None):
    result = {}
    for kind, (relative, key) in FILES.items():
        path = data_dir / relative
        try:
            with path.open(encoding="utf-8") as source:
                payload = json.load(source)
        except FileNotFoundError as exc:
            raise ValueError(f"Не найден файл данных: {path}") from exc
        except json.JSONDecodeError as exc:
            raise ValueError(f"Некорректный JSON: {path}: {exc}") from exc
        records = payload if key is None else payload.get(key, [])
        if kind == "packages" and fresh_prices is not None:
            records = fresh_prices
        if not isinstance(records, list):
            raise ValueError(f"Ожидался список записей {key or ''} в {path}")
        if kind == "services":
            records = [
                {**item, "region": item.get("region") or payload.get("region"),
                 "checked_on": item.get("checked_on") or payload.get("checked_on")}
                for item in records
            ]
        result[kind] = records
    return result


def text(value):
    if value is None or value == "":
        return ""
    if isinstance(value, (str, int, float)):
        return str(value)
    return ""


def normal(value):
    return text(value).casefold().replace("ё", "е").replace("№", "№ ").replace("№  ", "№ ")


def matches(record, query, technology, place):
    fields = [normal(value) for value in record.values()]
    for ref in [record.get("service_page", {}), *record.get("supporting_evidence", [])]:
        fields.extend(normal(value) for value in ref.values())
    searchable = " ".join(fields)
    # The linked model is not evidence of the construction technology of a completed house.
    tech = normal(record.get("technology"))
    locality = normal(record.get("locality") or record.get("market") or record.get("region"))
    return (all(token in searchable for token in normal(query).split())
            and (not technology or normal(technology) in tech)
            and (not place or normal(place) in locality))


def number_or_none(value):
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def in_range(value, minimum, maximum):
    if minimum is None and maximum is None:
        return True
    parsed = number_or_none(value)
    if parsed is None:
        return False
    return (minimum is None or parsed >= minimum) and (maximum is None or parsed <= maximum)


def link_project_data(records):
    projects = records["projects"]
    offers = records["packages"]
    projects_by_url = {item.get("canonical_url"): item for item in projects if item.get("canonical_url")}
    offers_by_url = {}
    for offer in offers:
        url = offer.get("project_source")
        if url:
            offers_by_url.setdefault(url, []).append(offer)
    return projects_by_url, offers_by_url


def candidates(records, kinds, query, technology, place, area_min, area_max, price_min, price_max):
    projects_by_url, offers_by_url = link_project_data(records)
    found = []
    # Project numbers may repeat, including across technologies. A number must
    # never match an incidental digit sequence in a price, date or URL.
    term = normal(query).strip()
    number = term.lstrip("№").strip()
    by_id = {url for url, card in projects_by_url.items() if term and normal(card.get("id")) == term}
    by_number = number.isdecimal() and not by_id
    by_name = {url for url, card in projects_by_url.items()
               if term and normal(card.get("name")).partition("№")[0].strip() == term}
    for kind in kinds:
        for item in records[kind]:
            url = item.get("project_url") if kind == "houses" else item.get("canonical_url")
            if kind == "packages":
                url = item.get("project_source")
            project = projects_by_url.get(url)
            search_term = query
            if by_id:
                if url not in by_id:
                    continue
                search_term = ""
            elif by_number:
                if not project or normal(project.get("name")).partition("№")[2].strip() != number:
                    continue
                search_term = ""
            elif by_name and kind in ("projects", "packages"):
                if url not in by_name:
                    continue
                search_term = ""

            # Area belongs to the project and is joined only by the canonical URL.
            area = (
                item.get("inside_m2") if kind == "packages"
                else project.get("warm_area_m2") if project
                else item.get("warm_area_m2")
            )
            if (area_min is not None or area_max is not None) and not in_range(area, area_min, area_max):
                continue
            # Price filters apply only to a published package, never to a house or project.
            package_price = item.get("price_rub") if kind == "packages" and item.get("price_type") != "unconfirmed" else None
            if (price_min is not None or price_max is not None) and not in_range(package_price, price_min, price_max):
                continue

            search_record = dict(item)
            if project:
                search_record["project_name"] = project.get("name")
            if not matches(search_record, search_term, technology, place):
                continue
            found.append((kind, item, project, area, offers_by_url.get(url, [])))
    return found


def show_value(value):
    return "не указано" if value is None or value == "" else str(value)


def price_label(row):
    if (row.get("price_type") == "unconfirmed" and row.get("id") == "proekt-konczept"
            and normal(row.get("package")) == "теплый контур"):
        return "индивидуальный расчёт"
    kind = {"from": "от ", "approx": "около ", "listed": ""}.get(row.get("price_type"))
    if kind is None or not row.get("price_rub"):
        return "не указана"
    return kind + f"{row['price_rub']:,}".replace(",", " ") + " ₽"


def render(kind, item, project, area, offers):
    status = {"archived": "архив, заказ не подтверждён", "unconfirmed": "параметры не подтверждены", "published": "опубликован, условия уточняйте"}
    if kind == "houses":
        title = item.get("name")
        details = ["тип=построенный объект", f"место={show_value(item.get('locality'))}",
                   f"технология={show_value(item.get('technology'))}", f"этап={show_value(item.get('stage'))}",
                   f"связанный проект={show_value(project.get('name') if project else None)}",
                   f"статус проекта={status.get(project.get('status'), 'уточнить') if project else 'связи нет'}", f"площадь проекта, м²={show_value(area)}", f"дата={show_value(item.get('checked_on'))}",
                   f"карточка={show_value(item.get('source_url'))}", f"проект={show_value(item.get('project_url'))}",
                   "фактическая цена объекта и доступность для показа в реестре не подтверждены"]
    elif kind == "projects":
        title = item.get("name")
        related = [o for o in offers if o.get("project_source") == item.get("canonical_url")]
        details = ["тип=проект", f"статус={status.get(item.get('status'), 'уточнить')}", f"технология={show_value(item.get('technology'))}",
                   f"тёплая площадь, м²={show_value(item.get('warm_area_m2'))}",
                   f"дата={show_value(item.get('checked_at'))}", f"проект={show_value(item.get('canonical_url'))}"]
        for row in related:
            details.append(f"{row['package']} — {price_label(row)} · {row['checked_at']} · {row['price_source']}")
        # Only summarize terms shared by all packages of this exact project.
        if related and all(r.get("technology") == "модульный" and
                           r.get("foundation") == r.get("assembly") == "included" and
                           r.get("delivery") == r.get("external_networks") == "extra"
                           for r in related):
            details.append("Фундамент и монтаж модулей входят в цену каждого пакета. "
                           "Доставка и наружные сети рассчитываются отдельно.")
            if all("подготовка площадки" in normal(r.get("limitations")) for r in related):
                details.append("Подготовка площадки рассчитывается отдельно.")
        if not related:
            details.append("пакеты с подтверждённой ценой в реестре отсутствуют")
        else:
            details.append("подробный состав и исключения смотрите в результатах --kind packages")
    elif kind == "packages":
        title = item.get("project")
        unconfirmed = item.get("price_type") == "unconfirmed" or item.get("price_rub") is None
        details = ["тип=пакет с неподтверждённой ценой" if unconfirmed else "тип=опубликованный пакет",
                   f"комплектация={show_value(item.get('package'))}",
                   f"технология={show_value(item.get('technology'))}", f"регион={show_value(item.get('market'))}",
                   f"площадь, м²={show_value(item.get('inside_m2'))} ({show_value(item.get('inside_definition'))})",
                   f"цена={price_label(item)}", f"состав={show_value(item.get('included_details'))}",
                   f"дата={show_value(item.get('checked_at'))}", f"источник цены={show_value(item.get('price_source'))}",
                   f"источник проекта={show_value(item.get('project_source'))}",
                   f"границы={show_value(item.get('limitations'))}"]
    else:
        title = item.get("service")
        page = item.get("service_page") or {}
        details = ["тип=услуга", f"регион={show_value(item.get('region'))}",
                   f"дата={show_value(item.get('checked_on'))}", f"ограничения={show_value(item.get('limits'))}"]
        for fact in [page, *item.get("supporting_evidence", [])]:
            details.append(f"{show_value(fact.get('claim'))} · {show_value(fact.get('url'))}")
    return f"- {show_value(title)} [{item.get('id', 'id не указан')}]\n  " + "\n  ".join(details)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Поиск по каталогу домов, проектов, пакетов и услуг с обновлением цен.")
    parser.add_argument("--kind", choices=(*KINDS, "all"), default="all", help="тип данных; all ищет во всех наборах")
    parser.add_argument("--q", default="", help="слова в названии, регионе, технологии или описании")
    parser.add_argument("--technology", help="технология, например газобетон или модульный")
    parser.add_argument("--place", help="место или регион")
    parser.add_argument("--area-min", type=float, help="минимальная внутренняя/тёплая площадь, м²")
    parser.add_argument("--area-max", type=float, help="максимальная внутренняя/тёплая площадь, м²")
    parser.add_argument("--price-min", type=float, help="минимальная цена опубликованного пакета, руб.")
    parser.add_argument("--price-max", type=float, help="максимальная цена опубликованного пакета, руб.")
    parser.add_argument("--limit", type=int, default=20, help="максимум результатов, 0 — без ограничения")
    parser.add_argument("--data-dir", help="путь к каталогу с четырьмя исходными подпапками JSON")
    parser.add_argument("--offline", action="store_true", help="не запрашивать публичный источник цен")
    args = parser.parse_args(argv)
    for low, high in ((args.area_min, args.area_max), (args.price_min, args.price_max)):
        if any(x is not None and (not math.isfinite(x) or x < 0) for x in (low, high)):
            parser.error("Границы должны быть конечными и неотрицательными")
        if low is not None and high is not None and low > high:
            parser.error("Нижняя граница больше верхней")
    if args.kind not in ("all", "packages") and (args.price_min is not None or args.price_max is not None):
        parser.error("Фильтр цены доступен для пакетов. Укажите --kind packages")
    if args.limit < 0:
        parser.error("--limit должен быть неотрицательным")
    try:
        data_dir = locate_data(args.data_dir, Path(__file__))
        fresh_prices = None
        source_note = "Локальный каталог"
        if args.kind in ("projects", "packages", "all") and not args.data_dir:
            module_path = Path(__file__).resolve().with_name("current_prices.py")
            if not module_path.is_file():
                module_path = Path(__file__).resolve().parents[2] / "compare-house-offers" / "scripts" / "current_prices.py"
            spec = importlib.util.spec_from_file_location("keystroy_current_prices", module_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            local_path = data_dir / "prices/offers.json"
            fresh_prices, source_note = module.get_offers(local_path, offline=args.offline)
        records = read_records(data_dir, fresh_prices)
        kinds = KINDS if args.kind == "all" else (args.kind,)
        found = candidates(records, kinds, args.q, args.technology, args.place,
                           args.area_min, args.area_max, args.price_min, args.price_max)
    except ValueError as exc:
        print(f"Ошибка данных: {exc}", file=sys.stderr)
        return 2
    total = len(found)
    shown = found if args.limit == 0 else found[:args.limit]
    print(f"Кейстрой · СПб и Ленобласть · Найдено {total} · Показано {len(shown)} · {source_note}.")
    if not shown:
        print("Совпадений нет. Это не подтверждает отсутствие объекта или услуги вне текущего набора данных.")
    else:
        for record in shown:
            print(render(*record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
