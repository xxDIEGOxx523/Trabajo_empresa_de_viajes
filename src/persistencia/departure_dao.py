
from .base_dao import BaseDAO


class DepartureDAO(BaseDAO):
    TABLE = "DEPARTURES"
    COLUMNS = ('id', 'package_id', 'departure_date', 'return_date', 'capacity', 'reserved_count', 'status')

    def create(self, package_id, departure_date, return_date, capacity):
        return self.execute_query(
            "INSERT INTO DEPARTURES (package_id,departure_date,return_date,capacity,reserved_count,status) "
            "VALUES (?,?,?,?,0,'available')",
            (package_id, departure_date, return_date, capacity),
        )[0]

    def get_all(self):
        return self.query(
            "SELECT d.id AS departure_id,d.package_id,p.name,p.description,p.total_cost, "
            "d.departure_date,d.return_date,d.capacity,d.reserved_count, "
            "(d.capacity-d.reserved_count) AS available_cupos,d.status "
            "FROM DEPARTURES d JOIN PACKAGES p ON p.id=d.package_id ORDER BY d.departure_date"
        )

    def get_available(self):
        return self.query(
            "SELECT d.id AS departure_id,d.package_id,p.name,p.description,p.total_cost, "
            "d.departure_date,d.return_date,d.capacity,d.reserved_count, "
            "(d.capacity-d.reserved_count) AS available_cupos "
            "FROM DEPARTURES d JOIN PACKAGES p ON p.id=d.package_id "
            "WHERE d.status='available' AND p.status='available' "
            "AND d.departure_date>=CURRENT_DATE AND d.capacity>d.reserved_count "
            "ORDER BY d.departure_date"
        )
