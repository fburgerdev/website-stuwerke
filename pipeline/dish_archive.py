"""Merge observed main dishes into permanent calendar-month JSON arrays."""
import json
import os
import tempfile
from pathlib import Path


def identity(row):
    return row["date"], row["canteen_id"], row["name"].strip().lower()


class DishArchive:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.pending = {}

    def observe(self, canteen_id, date, meals, source):
        for meal, classification in meals:
            row = {
                "date": date, "canteen_id": canteen_id, "name": meal["name"].strip(),
                "classification": classification, "source": source,
                "category": meal.get("category") or "", "notes": meal.get("notes") or [],
                "student_price": (meal.get("prices") or {}).get("students"),
            }
            if meal.get("id") is not None:
                row["source_id"] = meal["id"]
            self.pending.setdefault(date[:7], {})[identity(row)] = row

    def save(self):
        for month, updates in self.pending.items():
            path = self.directory / (month + ".json")
            self.directory.mkdir(parents=True, exist_ok=True)
            rows = {}
            if path.exists():
                with path.open(encoding="utf-8") as file:
                    rows = {identity(row): row for row in json.load(file)}
            if all(rows.get(key) == row for key, row in updates.items()):
                continue
            rows.update(updates)
            file = tempfile.NamedTemporaryFile(dir=self.directory, delete=False, mode="w", encoding="utf-8", newline="\n")
            try:
                with file:
                    json.dump([rows[k] for k in sorted(rows)], file, separators=(",", ":"), ensure_ascii=False)
                    file.write("\n")
                os.replace(file.name, path)
            finally:
                Path(file.name).unlink(missing_ok=True)
        self.pending.clear()
