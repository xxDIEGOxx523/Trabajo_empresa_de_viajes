
from .base_dao import BaseDAO


class TripStageDAO(BaseDAO):
    TABLE = "TRIP_STAGES"
    COLUMNS = ('id', 'departure_id', 'stage_name', 'description', 'status', 'updated_at', 'updated_by')

    def get_departure_stages(self, departure_id):
        return self.query(
            "SELECT s.*,u.full_name AS responsible_name FROM TRIP_STAGES s "
            "JOIN CUSTOMERS u ON u.id=s.updated_by WHERE s.departure_id=? ORDER BY s.id",
            (departure_id,),
        )

    def add_stage(self, departure_id, stage_name, description, status, user_id):
        from .conexion import open_connection, get_database_backend
        connection = open_connection()
        try:
            if get_database_backend() == "sqlite":
                connection.execute("BEGIN")
            else:
                connection.begin()
            cursor = connection.execute(
                "INSERT INTO TRIP_STAGES (departure_id,stage_name,description,status,updated_at,updated_by) "
                "VALUES (?,?,?,?,CURRENT_TIMESTAMP,?)",
                (departure_id, stage_name, description, status, user_id),
            )
            stage_id = cursor.lastrowid
            connection.execute(
                "INSERT INTO TRIP_STAGE_HISTORY (trip_stage_id,status,description,changed_at,changed_by) "
                "VALUES (?,?,?,CURRENT_TIMESTAMP,?)", (stage_id, status, description, user_id)
            )
            connection.commit()
            return stage_id
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update_stage(self, stage_id, status, description, user_id):
        from .conexion import open_connection, get_database_backend
        connection = open_connection()
        try:
            if get_database_backend() == "sqlite":
                connection.execute("BEGIN")
            else:
                connection.begin()
            cursor = connection.execute(
                "UPDATE TRIP_STAGES SET status=?,description=?,updated_at=CURRENT_TIMESTAMP,updated_by=? WHERE id=?",
                (status, description, user_id, stage_id),
            )
            if cursor.rowcount:
                connection.execute(
                    "INSERT INTO TRIP_STAGE_HISTORY (trip_stage_id,status,description,changed_at,changed_by) "
                    "VALUES (?,?,?,CURRENT_TIMESTAMP,?)", (stage_id, status, description, user_id)
                )
            connection.commit()
            return cursor.rowcount
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def insert_stage_history_batch(self, records):
        if not records:
            return 0
        from .conexion import open_connection, get_database_backend
        connection = open_connection()
        prefix = "INSERT OR IGNORE" if get_database_backend() == "sqlite" else "INSERT IGNORE"
        try:
            cursor = connection.executemany(
                f"{prefix} INTO TRIP_STAGE_HISTORY (id,trip_stage_id,status,description,changed_at,changed_by) "
                "VALUES (?,?,?,?,?,?)", records
            )
            connection.commit()
            return cursor.rowcount
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def count_history(self):
        return self.query_one("SELECT COUNT(*) AS total FROM TRIP_STAGE_HISTORY")["total"]

    def record_history(self, stage_id, status, description, user_id):
        self.execute_query(
            "INSERT INTO TRIP_STAGE_HISTORY (trip_stage_id,status,description,changed_at,changed_by) "
            "VALUES (?,?,?,CURRENT_TIMESTAMP,?)", (stage_id, status, description, user_id)
        )

    def get_stage_history(self, stage_id):
        return self.query(
            "SELECT h.status,h.description,h.changed_at,u.full_name AS responsible_name "
            "FROM TRIP_STAGE_HISTORY h JOIN CUSTOMERS u ON u.id=h.changed_by "
            "WHERE h.trip_stage_id=? ORDER BY h.id", (stage_id,)
        )
