"""Loads idempotent sample data for Sprint 3.

Ejecutar desde la raíz: python semilla.py. Funciona con SQLite y MySQL.
Cuentas: admin@viajesaventura.cl / Admin1234! y clientes / Demo1234!
"""
from datetime import datetime

from src.persistencia.conexion import open_connection, get_database_backend
from src.persistencia.crear_db import create_database_and_tables
from src.persistencia.dao_factory import DAOFactory
from src.servicios.seguridad import hash_password

DEMO_PASSWORD = "Demo1234!"
ADMIN_EMAIL = "admin@viajesaventura.cl"
ADMIN_PASSWORD = "Admin1234!"

CUSTOMERS = [(1, 'Camila Rojas', 'camila.rojas@example.com', '+56911110001'), (2, 'Matías González', 'matias.gonzalez@example.com', '+56911110002'), (3, 'Valentina Muñoz', 'valentina.munoz@example.com', '+56911110003'), (4, 'Benjamín Soto', 'benjamin.soto@example.com', '+56911110004'), (5, 'Isidora Fernández', 'isidora.fernandez@example.com', '+56911110005'), (6, 'Tomás Contreras', 'tomas.contreras@example.com', '+56911110006'), (7, 'Catalina Silva', 'catalina.silva@example.com', '+56911110007'), (8, 'Vicente Morales', 'vicente.morales@example.com', '+56911110008'), (9, 'Florencia Herrera', 'florencia.herrera@example.com', '+56911110009'), (10, 'Lucas Torres', 'lucas.torres@example.com', '+56911110010')]

DESTINATIONS = [(1, 'Valle de la Luna', 'Chile', 'San Pedro de Atacama', 'Paisajes desérticos y atardeceres', 85000), (2, 'Torres del Paine', 'Chile', 'Puerto Natales', 'Parque nacional y senderos panorámicos', 160000), (3, 'Reloj de Flores', 'Chile', 'Viña del Mar', 'Sector costero y atractivos urbanos', 35000), (4, 'Lago Villarrica', 'Chile', 'Pucón', 'Actividades al aire libre junto al lago', 70000), (5, 'Parque Nacional Chiloé', 'Chile', 'Castro', 'Bosques, costa y cultura chilota', 65000), (6, 'Faro Monumental', 'Chile', 'La Serena', 'Recorrido por el borde costero', 30000), (7, 'Rano Kau', 'Chile', 'Rapa Nui', 'Paisaje volcánico y patrimonio cultural', 190000), (8, 'Lago Llanquihue', 'Chile', 'Puerto Varas', 'Vistas al lago y volcanes', 75000), (9, 'Embalse El Yeso', 'Chile', 'San José de Maipo', 'Paisaje cordillerano', 55000), (10, 'Observatorio Mamalluca', 'Chile', 'Vicuña', 'Experiencia de observación astronómica', 60000)]

PACKAGES = [(1, 'Desierto y estrellas', 'Experiencia por el desierto de Atacama', '2027-01-10', '2027-01-14', 145000, 12, 'available'), (2, 'Patagonia natural', 'Paisajes y naturaleza de la Patagonia', '2027-02-05', '2027-02-10', 260000, 10, 'available'), (3, 'Costa central', 'Recorrido por atractivos de la costa central', '2027-01-20', '2027-01-23', 110000, 15, 'available'), (4, 'Aventura en Pucón', 'Descanso y actividades junto al lago', '2027-03-02', '2027-03-06', 130000, 12, 'available'), (5, 'Ruta de Chiloé', 'Cultura y naturaleza del archipiélago', '2027-02-15', '2027-02-19', 125000, 10, 'available'), (6, 'Escapada serenense', 'Recorrido costero por La Serena', '2027-01-08', '2027-01-11', 80000, 15, 'available'), (7, 'Rapa Nui cultural', 'Visita a paisajes y sitios culturales', '2027-04-10', '2027-04-15', 320000, 8, 'available'), (8, 'Lagos del sur', 'Paisajes de Puerto Varas y alrededores', '2027-03-12', '2027-03-16', 150000, 12, 'available'), (9, 'Cordillera cercana', 'Salida panorámica a la cordillera', '2027-02-22', '2027-02-24', 95000, 14, 'available'), (10, 'Cielos del Elqui', 'Turismo de naturaleza y astronomía', '2027-03-20', '2027-03-23', 115000, 12, 'available')]

PACKAGE_DESTINATIONS = [(1, 1, 1), (1, 10, 2), (2, 2, 1), (2, 5, 2), (3, 3, 1), (3, 6, 2), (4, 4, 1), (4, 9, 2), (5, 5, 1), (5, 8, 2), (6, 6, 1), (6, 3, 2), (7, 7, 1), (7, 1, 2), (8, 8, 1), (8, 4, 2), (9, 9, 1), (9, 2, 2), (10, 10, 1), (10, 1, 2)]

RESERVATIONS = [(1, 1, 1, 2, 290000, 'confirmed'), (2, 2, 2, 3, 780000, 'confirmed'), (3, 3, 3, 2, 220000, 'confirmed'), (4, 4, 4, 4, 520000, 'confirmed'), (5, 5, 5, 2, 250000, 'confirmed'), (6, 6, 6, 3, 240000, 'confirmed'), (7, 7, 7, 2, 640000, 'confirmed'), (8, 8, 8, 2, 300000, 'confirmed'), (9, 9, 9, 4, 380000, 'confirmed'), (10, 10, 10, 2, 230000, 'confirmed')]


PASSENGER_NAMES = {
    1: ["Ana Rojas", "Pedro Rojas"],
    2: ["Matías González", "Laura González", "Sofía González"],
    3: ["Valentina Muñoz", "Diego Muñoz"],
    4: ["Benjamín Soto", "Isidora Soto", "Martín Soto", "Elena Soto"],
    5: ["Isidora Fernández", "Tomás Fernández"],
    6: ["Tomás Contreras", "Camila Contreras", "Emilia Contreras"],
    7: ["Catalina Silva", "Jorge Silva"],
    8: ["Vicente Morales", "Antonia Morales"],
    9: ["Florencia Herrera", "Lucas Herrera", "Mía Herrera", "Nicolás Herrera"],
    10: ["Lucas Torres", "Martina Torres"],
}


def load_seed(factory=None):
    create_database_and_tables()
    factory = factory or DAOFactory()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    accounts = [
        (customer_id, full_name, email, phone, hash_password(DEMO_PASSWORD), now, 1, "customer")
        for customer_id, full_name, email, phone in CUSTOMERS
    ]
    accounts.append((99, "Administrador Viajes Aventura", ADMIN_EMAIL, "+56900000000",
                    hash_password(ADMIN_PASSWORD), now, 1, "admin"))
    destinations = [(*row_data, 1) for row_data in DESTINATIONS]
    departures = [
        (package_id, package_id, start_date, end_date, capacity, 0, "available")
        for package_id, _name, _description, start_date, end_date, _cost, capacity, _status in PACKAGES
    ]
    reservations = [
        (reservation_id, customer_id, package_id, now, people, total_price, status, package_id)
        for reservation_id, customer_id, package_id, people, total_price, status in RESERVATIONS
    ]
    passengers = [
        (passenger_id, reservation_id, passenger_name, None)
        for passenger_id, (reservation_id, passenger_name) in enumerate(
            [(reservation_id, name) for reservation_id, names in PASSENGER_NAMES.items() for name in names], 1
        )
    ]
    stages = []
    stage_history = []
    stage_id = 1
    templates = [
        ("Preparación del viaje", "Documentación y coordinación previa", "completed"),
        ("Salida programada", "Inicio y registro del recorrido", "in_progress"),
        ("Cierre del recorrido", "Llegada y cierre del servicio", "pending"),
    ]
    for departure_id in range(1, 11):
        for stage_name, description, status in templates:
            stages.append((stage_id, departure_id, stage_name, description, status, now, 99))
            stage_history.append((stage_id, stage_id, status, description, now, 99))
            stage_id += 1

    inserts = {
        "CUSTOMERS": factory.get_customer_dao().insert_many(accounts),
        "DESTINATIONS": factory.get_destination_dao().insert_many(destinations),
        "PACKAGES": factory.get_package_dao().insert_many(PACKAGES),
        "PACKAGE_DESTINATIONS": factory.get_package_destination_dao().insert_many(PACKAGE_DESTINATIONS),
        "DEPARTURES": factory.get_departure_dao().insert_many(departures),
        "RESERVATIONS": factory.get_reservation_dao().insert_many(reservations),
        "RESERVATION_PASSENGERS": factory.get_passenger_dao().insert_many(passengers),
        "TRIP_STAGES": factory.get_trip_stage_dao().insert_many(stages),
        "TRIP_STAGE_HISTORY": factory.get_trip_stage_dao().insert_stage_history_batch(stage_history),
    }

    # Links reservations from previous database versions to their new departures and recalculates occupied seats.
    connection = open_connection()
    try:
        for departure_id in range(1, 11):
            connection.execute(
                "UPDATE RESERVATIONS SET departure_id=? WHERE package_id=? AND departure_id IS NULL",
                (departure_id, departure_id),
            )
            connection.execute(
                "UPDATE DEPARTURES SET reserved_count=(SELECT COALESCE(SUM(number_of_people),0) "
                "FROM RESERVATIONS WHERE departure_id=?) WHERE id=?",
                (departure_id, departure_id),
            )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

    tables = ["CUSTOMERS", "DESTINATIONS", "PACKAGES", "PACKAGE_DESTINATIONS", "DEPARTURES",
              "RESERVATIONS", "RESERVATION_PASSENGERS", "TRIP_STAGES", "TRIP_STAGE_HISTORY"]
    totalizer = {
        table: getattr(factory, {
            "CUSTOMERS": "get_customer_dao", "DESTINATIONS": "get_destination_dao",
            "PACKAGES": "get_package_dao", "PACKAGE_DESTINATIONS": "get_package_destination_dao",
            "DEPARTURES": "get_departure_dao", "RESERVATIONS": "get_reservation_dao",
            "RESERVATION_PASSENGERS": "get_passenger_dao", "TRIP_STAGES": "get_trip_stage_dao",
            "TRIP_STAGE_HISTORY": "get_trip_stage_dao",
        }[table])().count()
        for table in tables
    }
    totalizer["TRIP_STAGE_HISTORY"] = factory.get_trip_stage_dao().count_history()
    return {"inserted": inserts, "totals": totalizer}


def print_summary(summary):
    print(f"Seed completed successfully on {get_database_backend().upper()}.")
    print("Total records per table:")
    for table, count in summary["totals"].items():
        print(f"- {table}: {count}")
    print(f"Administrator: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
    print(f"Demo customers: {CUSTOMERS[0][2]} a {CUSTOMERS[-1][2]} / {DEMO_PASSWORD}")
    print("Passwords are stored as PBKDF2-SHA256 hashes. Use them only for local testing.")


def main():
    try:
        summary = load_seed()
    except Exception as error:
        print(f"Seed could not be loaded: {error}")
        raise SystemExit(1) from error
    print_summary(summary)


if __name__ == "__main__":
    main()
