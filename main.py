"""Main entry point for the Viajes Aventura system."""
from semilla import load_seed, print_summary
from src.persistencia.conexion import get_database_backend
from src.persistencia.dao_factory import DAOFactory
from src.servicios.gestion_autenticacion import AuthenticationService
from src.servicios.gestion_destinos import DestinationService
from src.servicios.gestion_paquetes import PackageService
from src.servicios.gestion_reservas import ReservationService
from src.ux.interfaz import TerminalInterface


def main():
    try:
        print(f"Preparando base de datos ({get_database_backend().upper()})...")
        summary = load_seed()
        print_summary(summary)
        factory = DAOFactory()
        app = TerminalInterface(
            AuthenticationService(factory.get_customer_dao()),
            DestinationService(factory.get_destination_dao()),
            PackageService(
                factory.get_package_dao(), factory.get_destination_dao(),
                factory.get_package_destination_dao(), factory.get_departure_dao(),
            ),
            ReservationService(
                factory.get_reservation_dao(), factory.get_departure_dao(),
                factory.get_passenger_dao(), factory.get_trip_stage_dao(),
            ),
            factory.get_departure_dao(), factory.get_trip_stage_dao(),
        )
        app.iniciar()
    except Exception as error:
        print("No fue posible iniciar Viajes Aventura.")
        print("Revise .env, DB_BACKEND, el servicio de base de datos y requirements.txt.")
        print(f"Detalle técnico: {error}")


if __name__ == "__main__":
    main()
