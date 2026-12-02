"""DAO del estado actual y del historial auditable de etapas."""
from .base_dao import BaseDAO


class TripStageDAO(BaseDAO):
    TABLE = "TRIP_STAGES"
    COLUMNS = ('id', 'departure_id', 'stage_name', 'description', 'status', 'updated_at', 'updated_by')

    def etapas_de_salida(self, departure_id):
        return self.consultar(
            "SELECT s.*,u.full_name AS responsible_name FROM TRIP_STAGES s "
            "JOIN CUSTOMERS u ON u.id=s.updated_by WHERE s.departure_id=? ORDER BY s.id",
            (departure_id,),
        )

    def agregar_etapa(self, departure_id, stage_name, description, status, user_id):
        from .conexion import abrir_conexion, obtener_motor
        conexion = abrir_conexion()
        try:
            if obtener_motor() == "sqlite":
                conexion.execute("BEGIN")
            else:
                conexion.begin()
            cursor = conexion.execute(
                "INSERT INTO TRIP_STAGES (departure_id,stage_name,description,status,updated_at,updated_by) "
                "VALUES (?,?,?,?,CURRENT_TIMESTAMP,?)",
                (departure_id, stage_name, description, status, user_id),
            )
            stage_id = cursor.lastrowid
            conexion.execute(
                "INSERT INTO TRIP_STAGE_HISTORY (trip_stage_id,status,description,changed_at,changed_by) "
                "VALUES (?,?,?,CURRENT_TIMESTAMP,?)", (stage_id, status, description, user_id)
            )
            conexion.commit()
            return stage_id
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def actualizar_etapa(self, stage_id, status, description, user_id):
        from .conexion import abrir_conexion, obtener_motor
        conexion = abrir_conexion()
        try:
            if obtener_motor() == "sqlite":
                conexion.execute("BEGIN")
            else:
                conexion.begin()
            cursor = conexion.execute(
                "UPDATE TRIP_STAGES SET status=?,description=?,updated_at=CURRENT_TIMESTAMP,updated_by=? WHERE id=?",
                (status, description, user_id, stage_id),
            )
            if cursor.rowcount:
                conexion.execute(
                    "INSERT INTO TRIP_STAGE_HISTORY (trip_stage_id,status,description,changed_at,changed_by) "
                    "VALUES (?,?,?,CURRENT_TIMESTAMP,?)", (stage_id, status, description, user_id)
                )
            conexion.commit()
            return cursor.rowcount
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def ejecutar_lote_historial(self, registros):
        if not registros:
            return 0
        from .conexion import abrir_conexion, obtener_motor
        conexion = abrir_conexion()
        prefix = "INSERT OR IGNORE" if obtener_motor() == "sqlite" else "INSERT IGNORE"
        try:
            cursor = conexion.executemany(
                f"{prefix} INTO TRIP_STAGE_HISTORY (id,trip_stage_id,status,description,changed_at,changed_by) "
                "VALUES (?,?,?,?,?,?)", registros
            )
            conexion.commit()
            return cursor.rowcount
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def contar_historial(self):
        return self.consultar_uno("SELECT COUNT(*) AS total FROM TRIP_STAGE_HISTORY")["total"]

    def registrar_historial(self, stage_id, status, description, user_id):
        self.ejecutar(
            "INSERT INTO TRIP_STAGE_HISTORY (trip_stage_id,status,description,changed_at,changed_by) "
            "VALUES (?,?,?,CURRENT_TIMESTAMP,?)", (stage_id, status, description, user_id)
        )

    def historial_etapa(self, stage_id):
        return self.consultar(
            "SELECT h.status,h.description,h.changed_at,u.full_name AS responsible_name "
            "FROM TRIP_STAGE_HISTORY h JOIN CUSTOMERS u ON u.id=h.changed_by "
            "WHERE h.trip_stage_id=? ORDER BY h.id", (stage_id,)
        )
