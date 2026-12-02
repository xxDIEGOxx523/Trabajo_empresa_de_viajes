"""DAO de paquetes turísticos."""
from .base_dao import BaseDAO


class PackageDAO(BaseDAO):
    TABLE = "PACKAGES"
    COLUMNS = ('id', 'name', 'description', 'start_date', 'end_date', 'total_cost', 'max_capacity', 'status')

    def crear(self, name, description, start_date, end_date, total_cost, max_capacity):
        return self.ejecutar(
            "INSERT INTO PACKAGES (name,description,start_date,end_date,total_cost,max_capacity,status) "
            "VALUES (?,?,?,?,?,?, 'available')",
            (name, description, start_date, end_date, total_cost, max_capacity),
        )[0]


    def crear_completo(self, name, description, departure_date, return_date, total_cost, capacity, destination_ids):
        from .conexion import abrir_conexion, obtener_motor
        conexion = abrir_conexion()
        try:
            if obtener_motor() == "sqlite":
                conexion.execute("BEGIN")
            else:
                conexion.begin()
            cursor = conexion.execute(
                "INSERT INTO PACKAGES (name,description,start_date,end_date,total_cost,max_capacity,status) "
                "VALUES (?,?,?,?,?,?, 'available')",
                (name, description, departure_date, return_date, total_cost, capacity),
            )
            package_id = cursor.lastrowid
            relaciones = [(package_id, destination_id, order)
                          for order, destination_id in enumerate(destination_ids, 1)]
            conexion.executemany(
                "INSERT INTO PACKAGE_DESTINATIONS (package_id,destination_id,display_order) VALUES (?,?,?)",
                relaciones,
            )
            cursor = conexion.execute(
                "INSERT INTO DEPARTURES (package_id,departure_date,return_date,capacity,reserved_count,status) "
                "VALUES (?,?,?, ?,0,'available')",
                (package_id, departure_date, return_date, capacity),
            )
            departure_id = cursor.lastrowid
            conexion.commit()
            return {"package_id": package_id, "departure_id": departure_id}
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def listar_oferta(self):
        return self.consultar(
            "SELECT p.id AS package_id,p.name,p.description,p.total_cost,p.status, "
            "d.id AS departure_id,d.departure_date,d.return_date,d.capacity,d.reserved_count, "
            "(d.capacity-d.reserved_count) AS available_cupos "
            "FROM PACKAGES p JOIN DEPARTURES d ON d.package_id=p.id "
            "WHERE p.status='available' AND d.status='available' "
            "ORDER BY d.departure_date,p.name"
        )

    def agregar_destinos(self, package_id, destination_ids):
        registros = [(package_id, destination_id, order) for order, destination_id in enumerate(destination_ids, 1)]
        if registros:
            return self.ejecutar_lote_relaciones(registros)
        return 0

    def ejecutar_lote_relaciones(self, registros):
        from .conexion import abrir_conexion
        conexion = abrir_conexion()
        try:
            cursor = conexion.executemany(
                "INSERT INTO PACKAGE_DESTINATIONS (package_id,destination_id,display_order) VALUES (?,?,?)",
                registros,
            )
            conexion.commit()
            return cursor.rowcount
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()
