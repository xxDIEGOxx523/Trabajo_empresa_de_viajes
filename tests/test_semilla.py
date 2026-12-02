"""Pruebas de persistencia e idempotencia de la semilla."""
import os
import tempfile
import unittest
from pathlib import Path


class SeedSQLiteTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.old_backend = os.environ.get("DB_BACKEND")
        self.old_path = os.environ.get("DB_PATH")
        os.environ["DB_BACKEND"] = "sqlite"
        os.environ["DB_PATH"] = str(Path(self.temp_dir.name) / "test.db")

    def tearDown(self):
        if self.old_backend is None:
            os.environ.pop("DB_BACKEND", None)
        else:
            os.environ["DB_BACKEND"] = self.old_backend
        if self.old_path is None:
            os.environ.pop("DB_PATH", None)
        else:
            os.environ["DB_PATH"] = self.old_path
        self.temp_dir.cleanup()

    def test_seed_is_idempotent(self):
        from semilla import cargar_semilla
        first = cargar_semilla()
        second = cargar_semilla()
        expected = {
            "CUSTOMERS": 11, "DESTINATIONS": 10, "PACKAGES": 10,
            "PACKAGE_DESTINATIONS": 20, "DEPARTURES": 10,
            "RESERVATIONS": 10, "RESERVATION_PASSENGERS": 26,
            "TRIP_STAGES": 30, "TRIP_STAGE_HISTORY": 30,
        }
        self.assertEqual(first["totales"], expected)
        self.assertEqual(second["totales"], expected)


if __name__ == "__main__":
    unittest.main()
