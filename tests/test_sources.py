"""验证实际 SQLite 导入和观察次序。"""

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from sources import import_sources, records


class SourceTests(unittest.TestCase):
    directory = Path(__file__).resolve().parents[1] / "examples"

    def test_both_sources_reach_disk_and_reopen(self):
        with tempfile.TemporaryDirectory() as temporary:
            file = Path(temporary) / "fixtures.sqlite"
            database = sqlite3.connect(file)
            import_sources(self.directory, database)
            database.close()
            database = sqlite3.connect(file)
            try:
                self.assertEqual(database.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(dict(database.execute("SELECT stream,count(*) FROM observations GROUP BY stream")),
                                 {"shift": 18, "comparison": 10})
            finally:
                database.close()

    def test_inventory_and_first_observation_are_lossless(self):
        database = sqlite3.connect(":memory:")
        try:
            import_sources(self.directory, database)
            inventory = dict(database.execute("SELECT name,value FROM inventory"))
            self.assertEqual({key: json.loads(value) for key, value in inventory.items()},
                             json.loads((self.directory / "inventory.json").read_text("utf-8")))
            first = database.execute("SELECT body FROM observations WHERE stream='shift' AND sequence=1").fetchone()[0]
            self.assertEqual(json.loads(first), next(records(self.directory / "shift.jsonl")))
        finally:
            database.close()

    def test_clock_regression_is_reported(self):
        with tempfile.TemporaryDirectory() as temporary:
            file = Path(temporary) / "unexpected.jsonl"
            file.write_text('{"at":3,"kind":"read"}\n{"at":2,"kind":"write"}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unexpected.jsonl:2"):
                list(records(file))
