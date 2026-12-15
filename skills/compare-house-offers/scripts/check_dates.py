"""Check a move-in forecast with three parallel prerequisites. No network or files."""
import argparse
import datetime as dt
import json


def calendar_date(value):
    try:
        date = dt.date.fromisoformat(value)
        if date.isoformat() != value:
            raise ValueError()
        return date
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Ожидается дата ГГГГ-ММ-ДД") from exc


def forecast(target=None, home=None, power=None, water=None, days=None):
    if days is not None and days < 0:
        raise ValueError("Длительность не может быть отрицательной")
    works = dict(home=home, power=power, water=water)
    values = dict(target=target, **works, days=days)
    missing = [k for k, v in values.items() if v is None]
    known = {k: v for k, v in works.items() if v is not None}
    latest = max(known.values(), default=None)
    span = dt.timedelta(days=days if days is not None else 0)
    bound = latest + span if latest else None
    cutoff = target - span if target and days is not None else None
    late = [k for k, v in known.items() if target and v + span > target]
    complete = all(works.values()) and days is not None
    return {
        "missing": missing,
        "latest_known": [k for k, v in known.items() if v == latest],
        "prerequisite_deadline": cutoff,
        "blocking_target": late,
        "not_before": bound,
        "forecast": bound if complete else None,
        "margin_days": (target - bound).days if target and complete else None,
        "status": "late" if late else "incomplete" if missing else "on_schedule",
    }


def main():
    parser = argparse.ArgumentParser(description="Проверка готовности дома к переезду")
    for key, label in (("target", "Желаемый день заезда"), ("home", "Дом готов к пуску"),
                       ("power", "Подано электричество"), ("water", "Готовы вода и канализация")):
        parser.add_argument("--" + key, type=calendar_date, help=label)
    parser.add_argument("--days", type=int, help="Календарных дней после последней готовности")
    try:
        print(json.dumps(forecast(**vars(parser.parse_args())), default=str, indent=2))
    except (OverflowError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
