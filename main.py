"""Punto de entrada principal del sistema Viajes Aventura."""
from semilla import cargar_semilla, imprimir_resumen
from src.persistencia.conexion import obtener_motor
from src.persistencia.dao_factory import DAOFactory
from src.servicios.gestion_autenticacion import GestionAutenticacion
from src.servicios.gestion_destinos import GestionDestinos
from src.servicios.gestion_paquetes import GestionPaquetes
from src.servicios.gestion_reservas import GestionReservas
from src.ux.interfaz import TerminalInterface


def main():
    try:
        print(f"Preparando base de datos ({obtener_motor().upper()})...")
        resumen = cargar_semilla()
        imprimir_resumen(resumen)
        factory = DAOFactory()
        app = TerminalInterface(
            GestionAutenticacion(factory.get_customer_dao()),
            GestionDestinos(factory.get_destination_dao()),
            GestionPaquetes(
                factory.get_package_dao(), factory.get_destination_dao(),
                factory.get_package_destination_dao(), factory.get_departure_dao(),
            ),
            GestionReservas(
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
