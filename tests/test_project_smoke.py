import tempfile
import unittest
from pathlib import Path

from scripts.project_smoke import call, running


class ProjectTests(unittest.TestCase):
    def test_invalid_bodies_are_refused_and_nothing_is_stored(self):
        with tempfile.TemporaryDirectory() as folder, running(str(Path(folder) / "items.db")) as url:
            for body in ({}, [], "text", {"sku": "", "quantity": 1}, {"sku": "A", "quantity": True},
                         {"sku": "A", "quantity": "1"}, {"sku": 1, "quantity": 1}):
                with self.subTest(body=body):
                    self.assertEqual(call(url, body)[0], 422)
            self.assertEqual(call(url), (200, []))

    def test_quantity_limit_is_the_largest_sqlite_integer(self):
        with tempfile.TemporaryDirectory() as folder, running(str(Path(folder) / "items.db")) as url:
            self.assertEqual(call(url, {"sku": "A", "quantity": 2 ** 63})[0], 422)
            self.assertEqual(call(url, {"sku": "A", "quantity": 2 ** 63 - 1})[0], 201)

    def test_unknown_path_is_not_found(self):
        with tempfile.TemporaryDirectory() as folder, running(str(Path(folder) / "items.db")) as url:
            self.assertEqual(call(url + "/unknown")[0], 404)
            self.assertEqual(call(url + "/unknown", {"sku": "A", "quantity": 1})[0], 404)


if __name__ == "__main__":
    unittest.main()
