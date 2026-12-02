import contextlib
import datetime as dt
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import update


class ArchiveTest(unittest.TestCase):
    def test_daily_updater_merges_both_sources_and_survives_partial_runs(self):
        date = update.monday(dt.date.today()).isoformat()
        def meal(name, price=None, category="Hauptgerichte"):
            return dict(name=name, category=category, notes=["vegan"], prices={"students": price})

        day = dict(date=date, meals=[meal("Curry", 3), meal("curry"), meal("Pasta"), meal("Cake", 3, "Dessert")])
        custom = dict(key="bonn:1", sw="bonn", city="Bonn", pos=None, name="Mensa", days=[day])
        # A complete directory passes the updater's 100-canteen integrity check.
        mapped = {str(i): dict(sw="bonn", name=str(i), city="Bonn", pos=None) for i in range(100)}
        with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
            data = Path(tmp) / "data"
            for key, value in dict(ROOT=tmp, CANTEENS=str(data/"canteens.json"),
                                   WEEKLY=str(data/"weekly.json"), DAILY=str(data/"daily.json")).items():
                stack.enter_context(patch.object(update, key, value))
            stack.enter_context(patch.object(update, "all_canteens", return_value=[]))
            stack.enter_context(patch.object(update, "map_canteens", side_effect=lambda _: mapped.copy()))
            website = stack.enter_context(patch.object(update.readers, "run_all", return_value=([custom], {})))
            api = stack.enter_context(patch.object(update, "get", side_effect=lambda url: [day] if "/1/meals?" in url else []))
            stack.enter_context(patch.object(sys, "argv", ["update.py", "--weeks", "1", "--readers", "bonn"]))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            update.main()
            path = data / "dishes" / (date[:7] + ".json")
            original = path.read_bytes()
            rows = json.loads(original)
            self.assertEqual(len(rows), 4)
            self.assertEqual({row["canteen_id"] for row in rows}, {"1", "bonn:1"})
            self.assertTrue(all(row["classification"] == "v" and row["notes"] == ["vegan"] for row in rows))
            self.assertEqual({row["student_price"] for row in rows}, {3, None})
            update.main()
            self.assertEqual(path.read_bytes(), original)
            api.side_effect = lambda _: None
            website.return_value = ([dict(custom, days=[dict(date=date, meals=[meal("Curry", 4)])])], {})
            update.main()
            rows = json.loads(path.read_bytes())
            self.assertEqual(len(rows), 4)
            self.assertEqual([r["student_price"] for r in rows if r["name"] == "Curry"], [3, 4])
