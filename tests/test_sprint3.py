"""Integrated Sprint 3 workflow tests (SQLite)."""
import os
import tempfile
import unittest
from pathlib import Path


class Sprint3FlowTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.old_backend = os.environ.get("DB_BACKEND")
        self.old_path = os.environ.get("DB_PATH")
        os.environ["DB_BACKEND"] = "sqlite"
        os.environ["DB_PATH"] = str(Path(self.temp_dir.name) / "flow.db")
        from semilla import load_seed
        load_seed()
        from src.persistencia.dao_factory import DAOFactory
        from src.servicios.gestion_autenticacion import AuthenticationService
        from src.servicios.gestion_reservas import ReservationService
        from src.servicios.gestion_paquetes import PackageService
        self.factory = DAOFactory()
        self.auth = AuthenticationService(self.factory.get_customer_dao())
        self.packages = PackageService(
            self.factory.get_package_dao(), self.factory.get_destination_dao(),
            self.factory.get_package_destination_dao(), self.factory.get_departure_dao(),
        )
        self.reservations = ReservationService(
            self.factory.get_reservation_dao(), self.factory.get_departure_dao(),
            self.factory.get_passenger_dao(), self.factory.get_trip_stage_dao(),
        )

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

    def test_admin_and_customer_authentication(self):
        admin = self.auth.login("admin@viajesaventura.cl", "Admin1234!")
        customer = self.auth.login("camila.rojas@example.com", "Demo1234!")
        self.assertEqual(admin["role"], "admin")
        self.assertEqual(customer["role"], "customer")
        with self.assertRaises(ValueError):
            self.auth.login("camila.rojas@example.com", "incorrecta")

    def test_booking_identifies_passengers_and_persists(self):
        customer = self.auth.login("camila.rojas@example.com", "Demo1234!")
        result = self.reservations.create_reservation(customer, 1, ["Pasajero Uno", "Pasajero Dos"])
        self.assertEqual(result["number_of_people"], 2)
        # The read is performed with a new DAO, simulating application shutdown and restart.
        from src.persistencia.dao_factory import DAOFactory
        reopened = DAOFactory()
        history = self.reservations.get_customer_history(customer)
        new_booking = [row for row in history if row["reservation_id"] == result["reservation_id"]][0]
        self.assertEqual(len(new_booking["passengers"]), 2)
        other_customer = self.auth.login("matias.gonzalez@example.com", "Demo1234!")
        other_history = self.reservations.get_customer_history(other_customer)
        self.assertFalse(any(row["reservation_id"] == result["reservation_id"] for row in other_history))
        self.assertEqual(reopened.get_reservation_dao().count(), 11)

    def test_capacity_and_role_permissions(self):
        customer = self.auth.login("camila.rojas@example.com", "Demo1234!")
        admin = self.auth.login("admin@viajesaventura.cl", "Admin1234!")
        # Departure 1 already has 2 of 12 seats occupied; a request for 11 passengers must be rejected.
        with self.assertRaisesRegex(ValueError, "Cupos insuficientes"):
            self.reservations.create_reservation(customer, 1, [f"Pasajero {i}" for i in range(11)])
        with self.assertRaises(PermissionError):
            self.reservations.create_reservation(admin, 1, ["No permitido"])
        with self.assertRaises(PermissionError):
            self.reservations.get_admin_reservations(customer)


    def test_admin_creates_package_departure_and_reports_reservations(self):
        from datetime import date, timedelta
        admin = self.auth.login("admin@viajesaventura.cl", "Admin1234!")
        departure = date.today() + timedelta(days=60)
        returned = departure + timedelta(days=4)
        created = self.packages.create_package(
            admin, "Ruta de prueba", "Paquete para validar Sprint 3", [1, 2],
            departure.isoformat(), returned.isoformat(), 185000, 8,
        )
        self.assertGreater(created["package_id"], 0)
        self.assertGreater(created["departure_id"], 0)
        offers = self.packages.get_offers(admin)
        self.assertTrue(any(row["departure_id"] == created["departure_id"] for row in offers))
        report = self.reservations.get_admin_reservations(
            admin, package_id=1, date_from="2027-01-10", date_to="2027-01-14", status="confirmed"
        )
        self.assertEqual(len(report), 1)
        self.assertEqual(len(report[0]["passengers"]), 2)
        with self.assertRaises(PermissionError):
            self.packages.get_offers(None)

    def test_trip_stage_keeps_status_time_and_responsible_history(self):
        admin = self.auth.login("admin@viajesaventura.cl", "Admin1234!")
        stages = self.factory.get_trip_stage_dao().get_departure_stages(1)
        stage_id = stages[0]["id"]
        self.reservations.update_stage(admin, stage_id, "in_progress", "Comenzó la actividad")
        refreshed = self.factory.get_trip_stage_dao().get_stage_history(stage_id)
        self.assertEqual(len(refreshed), 2)
        self.assertEqual(refreshed[-1]["status"], "in_progress")
        self.assertEqual(refreshed[-1]["responsible_name"], admin["full_name"])


if __name__ == "__main__":
    unittest.main()
