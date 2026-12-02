"""DAO de reservas e informes administrativos."""
from .base_dao import BaseDAO


class ReservationDAO(BaseDAO):
    TABLE = "RESERVATIONS"
    COLUMNS = ('id', 'customer_id', 'package_id', 'reservation_date', 'number_of_people', 'total_price', 'status', 'departure_id')

    def historial_cliente(self, customer_id):
        return self.consultar(
            "SELECT r.id AS reservation_id,r.reservation_date,r.number_of_people,r.total_price,r.status, "
            "p.id AS package_id,p.name AS package_name,d.id AS departure_id, "
            "d.departure_date,d.return_date,d.status AS departure_status "
            "FROM RESERVATIONS r JOIN PACKAGES p ON p.id=r.package_id "
            "LEFT JOIN DEPARTURES d ON d.id=r.departure_id "
            "WHERE r.customer_id=? ORDER BY r.reservation_date DESC,r.id DESC",
            (customer_id,),
        )

    def informe_administrativo(self, package_id=None, date_from=None, date_to=None, status=None):
        sql = (
            "SELECT r.id AS reservation_id,r.reservation_date,r.number_of_people,r.total_price,r.status, "
            "c.full_name AS customer_name,c.email,p.name AS package_name,d.id AS departure_id, "
            "d.departure_date,d.return_date "
            "FROM RESERVATIONS r JOIN CUSTOMERS c ON c.id=r.customer_id "
            "JOIN PACKAGES p ON p.id=r.package_id LEFT JOIN DEPARTURES d ON d.id=r.departure_id WHERE 1=1"
        )
        params = []
        if package_id:
            sql += " AND r.package_id=?"
            params.append(package_id)
        if date_from:
            sql += " AND d.departure_date>=?"
            params.append(date_from)
        if date_to:
            sql += " AND d.departure_date<=?"
            params.append(date_to)
        if status:
            sql += " AND r.status=?"
            params.append(status)
        sql += " ORDER BY d.departure_date,r.id"
        return self.consultar(sql, tuple(params))
