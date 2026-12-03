
from .conexion import open_connection, get_database_backend
from .interfaces_dao import IBaseDAO


def rows_to_dicts(cursor, rows):
    columns = [column[0] for column in (cursor.description or [])]
    result = []
    for row_data in rows:
        if hasattr(row_data, "keys"):
            result.append(dict(row_data))
        else:
            result.append(dict(zip(columns, row_data)))
    return result


class BaseDAO(IBaseDAO):
    TABLE = ""
    COLUMNS = ()

    def insert_many(self, records):
        if not records:
            return 0
        prefix = "INSERT OR IGNORE" if get_database_backend() == "sqlite" else "INSERT IGNORE"
        columns = ", ".join(self.COLUMNS)
        placeholders = ", ".join("?" for _ in self.COLUMNS)
        sql = f"{prefix} INTO {self.TABLE} ({columns}) VALUES ({placeholders})"
        connection = open_connection()
        try:
            cursor = connection.executemany(sql, records)
            connection.commit()
            return cursor.rowcount
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_all(self):
        return self.query(f"SELECT * FROM {self.TABLE} ORDER BY 1")

    def query(self, sql, params=()):
        connection = open_connection()
        try:
            cursor = connection.execute(sql, params)
            return rows_to_dicts(cursor, cursor.fetchall())
        finally:
            connection.close()

    def query_one(self, sql, params=()):
        connection = open_connection()
        try:
            cursor = connection.execute(sql, params)
            row_data = cursor.fetchone()
            if row_data is None:
                return None
            return rows_to_dicts(cursor, [row_data])[0]
        finally:
            connection.close()

    def execute_query(self, sql, params=()):
        connection = open_connection()
        try:
            cursor = connection.execute(sql, params)
            connection.commit()
            return cursor.lastrowid, cursor.rowcount
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def count(self):
        connection = open_connection()
        try:
            return connection.execute(f"SELECT COUNT(*) FROM {self.TABLE}").fetchone()[0]
        finally:
            connection.close()
