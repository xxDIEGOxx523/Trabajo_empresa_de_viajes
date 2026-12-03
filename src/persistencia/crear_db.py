
from pathlib import Path

from .conexion import (
    PROJECT_ROOT, open_connection, open_server_connection,
    is_valid_database_name, get_database_config, get_database_backend,
)

PERSISTENCE_DIR = Path(__file__).resolve().parent


def _crear_base_mysql():
    config = get_database_config()
    name = config["database"]
    if not is_valid_database_name(name):
        raise ValueError("DB_NAME solo puede contener letras, números y guion bajo.")
    connection = open_server_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{name}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()


def _table_exists(connection, table):
    if get_database_backend() == "sqlite":
        row_data = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        return row_data is not None
    cursor = connection.execute("SHOW TABLES LIKE ?", (table,))
    return cursor.fetchone() is not None


def _get_table_columns(connection, table):
    if get_database_backend() == "sqlite":
        return {row_data["name"] for row_data in connection.execute(f"PRAGMA table_info({table})").fetchall()}
    cursor = connection.execute(f"SHOW COLUMNS FROM {table}")
    rows = cursor.fetchall()
    return {row_data[0] for row_data in rows}


def _migrate_legacy_columns(connection):
    """Adds new columns to installations created with the previous schema."""
    backend = get_database_backend()
    migrations = {
        "CUSTOMERS": ("role", "TEXT NOT NULL DEFAULT 'customer'" if backend == "sqlite" else "VARCHAR(20) NOT NULL DEFAULT 'customer'"),
        "RESERVATIONS": ("departure_id", "INTEGER" if backend == "sqlite" else "INT NULL"),
    }
    for table, (column, data_type) in migrations.items():
        if _table_exists(connection, table) and column not in _get_table_columns(connection, table):
            connection.execute(f"ALTER TABLE {table} ADD COLUMN {column} {data_type}")


def create_database_and_tables():
    backend = get_database_backend()
    if backend == "mysql":
        _crear_base_mysql()
        schema_path = PROJECT_ROOT / "viajes_aventura_mysql.sql"
    else:
        schema_path = PERSISTENCE_DIR / "viajes_aventura_sqlite.sql"

    if not schema_path.is_file():
        raise FileNotFoundError(f"No se encontró el esquema: {schema_path}")

    connection = open_connection()
    try:
        _migrate_legacy_columns(connection)
        script = schema_path.read_text(encoding="utf-8")
        for statement in (part.strip() for part in script.split(";") if part.strip()):
            connection.execute(statement)
        if backend == "sqlite":
            connection.execute("CREATE INDEX IF NOT EXISTS idx_reservations_departure ON RESERVATIONS(departure_id)")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
