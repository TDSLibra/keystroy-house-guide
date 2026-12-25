#!/usr/bin/env python3
"""Read the fixed public offers feed and safely fall back to local snapshot."""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from http.client import HTTPException
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, build_opener

PUBLIC_URL = "https://tdslibra.github.io/keystroy-house-guide/prices/offers.json"
MAX_RESPONSE_BYTES = 2 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise URLError("redirects are not allowed")


def load_local(path):
    with Path(path).open(encoding="utf-8") as source:
        records = json.load(source)
    if not isinstance(records, list):
        raise ValueError("local offers must be a JSON list")
    return records


def _keyed(records, label):
    result = {}
    for row in records:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not isinstance(row.get("package"), str):
            raise ValueError(label + " contains a row without string id/package")
        key = (row["id"], row["package"])
        if key in result:
            raise ValueError(label + " contains duplicate id/package: " + repr(key))
        result[key] = row
    return result


def validate_batch(local, remote):
    if not isinstance(remote, list):
        raise ValueError("invalid price list")
    base, fresh = _keyed(local, "local data"), _keyed(remote, "public feed")
    if set(base) != set(fresh):
        raise ValueError("public feed id/package set differs from the local allowlist")
    merged = []
    today = datetime.now(timezone(timedelta(hours=3))).date()
    for key, old in base.items():
        new = fresh[key]
        if set(old) != set(new):
            raise ValueError("public feed fields differ for " + repr(key))
        for field in old:
            if field not in ("price_rub", "checked_at") and old[field] != new[field]:
                raise ValueError("public feed changed non-price field " + field + " for " + repr(key))
        checked = new.get("checked_at")
        if not isinstance(checked, str) or date.fromisoformat(checked).isoformat() != checked:
            raise ValueError("invalid checked_at for " + repr(key))
        if date.fromisoformat(checked) > today or checked < old["checked_at"]:
            raise ValueError("time mismatch")
        price = new.get("price_rub")
        if price is not None and (isinstance(price, bool) or not isinstance(price, int) or price <= 0):
            raise ValueError("invalid price_rub for " + repr(key))
        if (old.get("price_rub") is None) != (price is None):
            raise ValueError("unconfirmed null must stay on the same id/package: " + repr(key))
        # Return only allowlisted local fields; remote content is never passed through.
        merged.append({**old, "price_rub": price, "checked_at": checked})
    if sum(row["price_rub"] is None for row in merged) != 1:
        raise ValueError("expected exactly one unconfirmed null price")
    return merged


def _newest(records):
    return max(date.fromisoformat(row["checked_at"]) for row in records)


def get_offers(local_path, offline=False, timeout=8):
    local = load_local(local_path)
    _keyed(local, "local data")
    if offline:
        return local, "Локальная копия цен от " + str(_newest(local))
    try:
        opener = build_opener(NoRedirect())
        with opener.open(PUBLIC_URL, timeout=timeout) as response:
            if response.geturl() != PUBLIC_URL:
                raise ValueError("unexpected response URL")
            payload = response.read(MAX_RESPONSE_BYTES + 1)
            if len(payload) > MAX_RESPONSE_BYTES:
                raise ValueError("public response exceeds size limit")
            remote = json.loads(payload.decode("utf-8"))
        fresh = validate_batch(local, remote)
        return fresh, "Цены из опубликованного справочника от " + str(_newest(fresh))
    except (OSError, ValueError, HTTPException, RecursionError):
        return local, ("Внимание! Обновление цен не подтверждено. "
                       "Используется локальная копия от " + str(_newest(local)))
