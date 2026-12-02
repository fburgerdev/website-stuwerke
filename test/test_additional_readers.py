import datetime as dt
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import readers
import update


class CoverageTests(unittest.TestCase):
    def test_siegen_combines_component_labels_and_uses_student_price(self):
        page = """<section><div class='col-xs-4 gruppenname'>HAUPTGERICHT</div>
            <article><div class='col-xs-12 visible-xs-block'><span>Schnitzel<sup>S,A1</sup>
            Paprikarahmsoße<sup>v,A7</sup></span></div>
            <span>&euro;&nbsp;3,50&nbsp;/&nbsp;5,40</span>
            <img class='iconLarge' title='Schweinefleisch'><img class='iconLarge' title='vegetarisch'>
            </article></section>"""
        meal, = readers.siegen_meals(page)
        self.assertEqual(meal["name"], "Schnitzel Paprikarahmsoße")
        self.assertEqual(meal["prices"]["students"], 3.5)
        self.assertEqual(update.classify(meal), "m")

    def test_munich_weighted_main_with_low_base_price(self):
        dish = {"name": "Pulled Chicken Burger", "dish_type": "Fleisch", "prices": {
            "students": {"base_price": 1.0, "price_per_unit": 0.9, "unit": "100g"}}}
        menu = json.dumps({"days": [{"date": "2026-11-30", "dishes": [dish]}]})
        with patch.object(readers, "get", side_effect=[
                '[{"canteen_id":"maximus","name":"Maximus"}]', menu, "{}", "{}"]):
            canteen, = readers.muenchen(dt.date(2026, 11, 30))
        record = update.day_record(canteen["days"][0])
        self.assertEqual(record["m"], 1)
        self.assertEqual(record["p"]["m"], [])
