
from .base_dao import BaseDAO


class PackageDAO(BaseDAO):
    TABLE = "PACKAGES"
    COLUMNS = ('id', 'name', 'description', 'start_date', 'end_date', 'total_cost', 'max_capacity', 'status')

    def create(self, name, description, start_date, end_date, total_cost, max_capacity):
        return self.execute_query(
            "INSERT INTO PACKAGES (name,description,start_date,end_date,total_cost,max_capacity,status) "
            "VALUES (?,?,?,?,?,?, 'available')",
            (name, description, start_date, end_date, total_cost, max_capacity),
        )[0]


    def create_complete(self, name, description, departure_date, return_date, total_cost, capacity, destination_ids):
        from .conexion import open_connection, get_database_backend
        connection = open_connection()
        try:
            if get_database_backend() == "sqlite":
                connection.execute("BEGIN")
            else:
                connection.begin()
            cursor = connection.execute(
                "INSERT INTO PACKAGES (name,description,start_date,end_date,total_cost,max_capacity,status) "
                "VALUES (?,?,?,?,?,?, 'available')",
                (name, description, departure_date, return_date, total_cost, capacity),
            )
            package_id = cursor.lastrowid
            links = [(package_id, destination_id, order)
                          for order, destination_id in enumerate(destination_ids, 1)]
            connection.executemany(
                "INSERT INTO PACKAGE_DESTINATIONS (package_id,destination_id,display_order) VALUES (?,?,?)",
                links,
            )
            cursor = connection.execute(
                "INSERT INTO DEPARTURES (package_id,departure_date,return_date,capacity,reserved_count,status) "
                "VALUES (?,?,?, ?,0,'available')",
                (package_id, departure_date, return_date, capacity),
            )
            departure_id = cursor.lastrowid
            connection.commit()
            return {"package_id": package_id, "departure_id": departure_id}
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_offers(self):
        return self.query(
            "SELECT p.id AS package_id,p.name,p.description,p.total_cost,p.status, "
            "d.id AS departure_id,d.departure_date,d.return_date,d.capacity,d.reserved_count, "
            "(d.capacity-d.reserved_count) AS available_cupos "
            "FROM PACKAGES p JOIN DEPARTURES d ON d.package_id=p.id "
            "WHERE p.status='available' AND d.status='available' "
            "ORDER BY d.departure_date,p.name"
        )

    def add_destinations(self, package_id, destination_ids):
        records = [(package_id, destination_id, order) for order, destination_id in enumerate(destination_ids, 1)]
        if records:
            return self.insert_destination_links_batch(records)
        return 0

    def insert_destination_links_batch(self, records):
        from .conexion import open_connection
        connection = open_connection()
        try:
            cursor = connection.executemany(
                "INSERT INTO PACKAGE_DESTINATIONS (package_id,destination_id,display_order) VALUES (?,?,?)",
                records,
            )
            connection.commit()
            return cursor.rowcount
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
