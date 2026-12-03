
from .base_dao import BaseDAO


class ReservationPassengerDAO(BaseDAO):
    TABLE = "RESERVATION_PASSENGERS"
    COLUMNS = ('id', 'reservation_id', 'full_name', 'age')

    def get_reservation_passengers(self, reservation_id):
        return self.query(
            "SELECT id,full_name,age FROM RESERVATION_PASSENGERS WHERE reservation_id=? ORDER BY id",
            (reservation_id,),
        )
