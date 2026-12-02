"""Fábrica central de los DAO de Viajes Aventura."""
from .customer_dao import CustomerDAO
from .destination_dao import DestinationDAO
from .package_dao import PackageDAO
from .package_destination_dao import PackageDestinationDAO
from .reservation_dao import ReservationDAO
from .departure_dao import DepartureDAO
from .reservation_passenger_dao import ReservationPassengerDAO
from .trip_stage_dao import TripStageDAO


class DAOFactory:
    def __init__(self):
        self._customer_dao = CustomerDAO()
        self._destination_dao = DestinationDAO()
        self._package_dao = PackageDAO()
        self._package_destination_dao = PackageDestinationDAO()
        self._reservation_dao = ReservationDAO()
        self._departure_dao = DepartureDAO()
        self._passenger_dao = ReservationPassengerDAO()
        self._trip_stage_dao = TripStageDAO()

    def get_customer_dao(self): return self._customer_dao
    def get_destination_dao(self): return self._destination_dao
    def get_package_dao(self): return self._package_dao
    def get_package_destination_dao(self): return self._package_destination_dao
    def get_reservation_dao(self): return self._reservation_dao
    def get_departure_dao(self): return self._departure_dao
    def get_passenger_dao(self): return self._passenger_dao
    def get_trip_stage_dao(self): return self._trip_stage_dao
