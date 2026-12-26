#!/usr/bin/env python3
"""Show current public offer rows by project id, without calculating totals."""

import argparse
import sys
from pathlib import Path

from current_prices import get_offers


def main(argv=None):
    parser = argparse.ArgumentParser(description="Проверить цены конкретного проекта по идентификатору.")
    parser.add_argument("--id", required=True, help="идентификатор проекта, например proekt-kontur")
    parser.add_argument("--data-dir", help="локальная папка данных или файл offers.json")
    parser.add_argument("--offline", action="store_true", help="использовать только локальный срез")
    args = parser.parse_args(argv)
    script_dir = Path(__file__).resolve().parent
    skill_dir = script_dir.parent
    skills_dir = skill_dir.parent
    checkout_root = skills_dir.parent
    if args.data_dir:
        root = Path(args.data_dir).expanduser().resolve()
        candidates = [root, root / "prices", root / "data/prices"]
    else:
        candidates = [skill_dir / "data/prices", checkout_root / "prices"]
    local_file = None
    for candidate in candidates:
        candidate_file = candidate / "offers.json" if candidate.is_dir() else candidate
        if candidate_file.is_file():
            local_file = candidate_file
            break
    if local_file is None:
        parser.error("укажите папку с локальной копией offers.json через --data-dir")
    rows, note = get_offers(local_file, offline=args.offline or bool(args.data_dir))
    matches = [row for row in rows if str(row.get("id")) == args.id]
    print(note)
    if not matches:
        print("Подтверждённых комплектаций для этого идентификатора нет.")
        return 0
    for row in matches:
        if row.get("price_rub") is None:
            price = "индивидуальный расчёт (публичная сумма не подтверждена)"
        else:
            prefix = {"from": "от ", "approx": "около ", "listed": ""}.get(row.get("price_type"), "")
            price = prefix + format(row["price_rub"], ",").replace(",", " ") + " ₽"
        print("{project} | id={id} | площадь {area} м² | {package} | {price} | цена проверена {date} | источник {url}".format(
            project=row.get("project", ""), id=row.get("id", ""), area=row.get("inside_m2", "не указана"),
            package=row.get("package", ""), price=price, date=row.get("checked_at", "неизвестно"),
            url=row.get("price_source", "")))
        print("  Состав пакета:", row.get("included_details") or "уточнить")
        print("  Доплаты и условия:", row.get("limitations") or "уточнить")
        if row.get("project_source") and row["project_source"] != row.get("price_source"):
            print("  Карточка проекта:", row["project_source"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
