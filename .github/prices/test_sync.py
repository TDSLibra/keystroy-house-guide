"""Regression tests use a private, disposable copy of a real public response."""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from source import CONCEPT, WARM, FINISH, INDIVIDUAL, load_source, validate
from render import DUB, COMPARE, FIND, money
from sync import ROOT, apply, check_skills, plan

sys.path.insert(0, str(ROOT/"skills"/COMPARE/"scripts"))
from current_prices import get_offers, PUBLIC_URL


class Sync(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = load_source(sys.argv[1])
        cls.now = datetime.now(timezone.utc)
        cls.offers = load_source(ROOT/"prices/offers.json")
        cls.day, cls.live = validate(cls.raw, cls.offers, cls.now)
        cls.ids = {r["slug"]: r["project_id"] for r in cls.raw["items"]}

    def setUp(self):
        self.data = load_source(sys.argv[1])

    def packs(self, slug):
        return self.data["details"]["projects"][self.ids[slug]]["packages"]

    def item(self, slug):
        return next(x for x in self.data["items"] if x["slug"] == slug)

    def rejected(self):
        with self.assertRaises((ValueError, KeyError)):
            validate(self.data, self.offers, self.now)

    def test_bad_rows(self):
        pack = self.packs(DUB)[1]
        for field, value in (("price", 0), ("price", 1.5), ("price", None), ("price", True),
                             ("name", "Коробка"), ("currency", "USD"), ("price", 700000000)):
            with self.subTest(field=field, value=value), patch.dict(pack, {field:value}):
                self.rejected()
        self.packs(DUB).pop()
        self.rejected()

    def test_identity(self):
        for field, value in (("area_m2", 196.5), ("canonical_url", "https://keystroy.ru/proekty/proekt/"),
                             ("publication_status", "draft"), ("project_number", "0")):
            with patch.dict(self.item("proekt-kontur"), {field:value}):
                self.rejected()
        self.data["items"].append(self.item(CONCEPT))
        self.rejected()
        self.data["items"] = [r for r in self.data["items"] if r["slug"] != CONCEPT]
        self.rejected()

    def test_conflicts(self):
        with patch.dict(self.item(CONCEPT)["price"], {"package_label":WARM}):
            self.rejected()
        with patch.dict(self.item(DUB)["price"], {"amount":1}):
            self.rejected()
        with self.assertRaises(ValueError):
            validate(self.data, self.offers, self.now+timedelta(days=2))
        self.packs(CONCEPT).append({"name":WARM, "price":1000000, "currency":"RUB"})
        self.rejected()

    def test_scope_and_crosscheck(self):
        details = self.data["details"]["projects"][self.ids[DUB]]
        with patch.dict(details, {"gasPackages": None}):
            self.rejected()
        warm = details["gasPackages"]["packages"]["warm"]
        with patch.dict(warm, {"price": warm["price"]+1}):
            self.rejected()
        with patch.dict(warm, {"cards": []}):
            self.rejected()
        self.packs("proekt-komfort")[0]["period"] = "changed"
        self.rejected()

    def test_change_and_repeat(self):
        # Alter three independent package types in memory. Never write fixtures to the checkout.
        price = self.packs(DUB)[1]["price"] + 12345
        self.packs(DUB)[1]["price"] = price
        self.data["details"]["projects"][self.ids[DUB]]["gasPackages"]["packages"]["warm"]["price"] = price
        self.packs(CONCEPT)[0]["price"] += 123
        self.item(CONCEPT)["price"]["amount"] += 123
        self.packs("proekt-optimum")[1]["price"] += 321
        self.packs("proekt-optimum").reverse()
        files, values, _ = plan(ROOT, self.data, self.now)
        self.assertEqual(values["proekt-ekivaara",WARM], self.live["proekt-ekivaara",WARM])
        self.assertEqual(values["proekt-optimum",FINISH], self.live["proekt-optimum",FINISH]+321)
        self.assertEqual(values[DUB,WARM], price)
        self.assertEqual(values[CONCEPT,FINISH], self.live[CONCEPT,FINISH]+123)
        self.assertIsNone(values[INDIVIDUAL])
        self.assertFalse(any(p.startswith("history/") for p in files))
        self.assertEqual(json.loads(files["data/dub-657-warm.json"])["price"]["rub"], price)
        self.assertIn(money((price+50)//101), files["guides/gazobeton/index.html"].decode())
        self.assertIn(money((price+63)//126), files["guides/gazobeton.md"].decode())
        self.assertEqual(files["index.html"].decode().count('data-price="от '+money(price)+' ₽"'), 2)
        check_skills(files,values)
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)/"release"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", ".github", "__pycache__"))
            apply(root, files)
            second, _, changes = plan(root, self.data, self.now)
            self.assertEqual(changes,0)
            self.assertFalse(apply(root, second))
            tomorrow = self.now+timedelta(days=1)
            self.data["generated_at"] = self.data["details"]["generatedAt"] = tomorrow.isoformat()
            self.assertFalse(apply(root, plan(root,self.data,tomorrow)[0]))
            later = self.now+timedelta(days=31)
            self.data["generated_at"] = self.data["details"]["generatedAt"] = later.isoformat()
            self.assertIn("prices/status.json", apply(root, plan(root,self.data,later)[0]))

    def test_skill_readback(self):
        path = ROOT/"prices/offers.json"
        current = [dict(x) for x in self.offers]
        current[0]["price_rub"] += 1
        with patch("current_prices.build_opener") as client:
            response = client.return_value.open.return_value.__enter__.return_value
            response.geturl.return_value = PUBLIC_URL
            response.read.return_value = json.dumps(current).encode()
            self.assertEqual(get_offers(path)[0],current)
            client.return_value.open.assert_called_once_with(PUBLIC_URL,timeout=8)
            for bad in [current[1:], [dict(current[0], price_rub=True), *current[1:]],
                        [dict(current[0], checked_at="2000-01-01"), *current[1:]],
                        [dict(current[0], project_source="bad"), *current[1:]]]:
                response.read.return_value = json.dumps(bad).encode()
                result, note = get_offers(path)
                self.assertEqual(result,self.offers)
                self.assertIn("Внимание",note)
            client.reset_mock()
            self.assertEqual(get_offers(path,offline=True)[0],self.offers)
            client.assert_not_called()


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
