"""DAO para pasajeros asociados a una reserva."""
from .base_dao import BaseDAO


class ReservationPassengerDAO(BaseDAO):
    TABLE = "RESERVATION_PASSENGERS"
    COLUMNS = ('id', 'reservation_id', 'full_name', 'age')

    def pasajeros_de_reserva(self, reservation_id):
        return self.consultar(
            "SELECT id,full_name,age FROM RESERVATION_PASSENGERS WHERE reservation_id=? ORDER BY id",
            (reservation_id,),
        )
