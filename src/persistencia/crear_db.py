"""Creación del esquema y migraciones compatibles con SQLite/MySQL."""
from pathlib import Path

from .conexion import (
    PROJECT_ROOT, abrir_conexion, abrir_conexion_servidor,
    es_nombre_bd_valido, obtener_configuracion, obtener_motor,
)

PERSISTENCE_DIR = Path(__file__).resolve().parent


def _crear_base_mysql():
    config = obtener_configuracion()
    nombre = config["database"]
    if not es_nombre_bd_valido(nombre):
        raise ValueError("DB_NAME solo puede contener letras, números y guion bajo.")
    conexion = abrir_conexion_servidor()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{nombre}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        conexion.commit()
    finally:
        cursor.close()
        conexion.close()


def _existe_tabla(conexion, tabla):
    if obtener_motor() == "sqlite":
        fila = conexion.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tabla,)
        ).fetchone()
        return fila is not None
    cursor = conexion.execute("SHOW TABLES LIKE ?", (tabla,))
    return cursor.fetchone() is not None


def _columnas_tabla(conexion, tabla):
    if obtener_motor() == "sqlite":
        return {fila["name"] for fila in conexion.execute(f"PRAGMA table_info({tabla})").fetchall()}
    cursor = conexion.execute(f"SHOW COLUMNS FROM {tabla}")
    filas = cursor.fetchall()
    return {fila[0] for fila in filas}


def _migrar_columnas_anteriores(conexion):
    """Agrega columnas nuevas a instalaciones creadas con el esquema anterior."""
    backend = obtener_motor()
    migraciones = {
        "CUSTOMERS": ("role", "TEXT NOT NULL DEFAULT 'customer'" if backend == "sqlite" else "VARCHAR(20) NOT NULL DEFAULT 'customer'"),
        "RESERVATIONS": ("departure_id", "INTEGER" if backend == "sqlite" else "INT NULL"),
    }
    for tabla, (columna, tipo) in migraciones.items():
        if _existe_tabla(conexion, tabla) and columna not in _columnas_tabla(conexion, tabla):
            conexion.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {tipo}")


def crear_base_y_tablas():
    motor = obtener_motor()
    if motor == "mysql":
        _crear_base_mysql()
        schema_path = PROJECT_ROOT / "viajes_aventura_mysql.sql"
    else:
        schema_path = PERSISTENCE_DIR / "viajes_aventura_sqlite.sql"

    if not schema_path.is_file():
        raise FileNotFoundError(f"No se encontró el esquema: {schema_path}")

    conexion = abrir_conexion()
    try:
        _migrar_columnas_anteriores(conexion)
        script = schema_path.read_text(encoding="utf-8")
        for sentencia in (parte.strip() for parte in script.split(";") if parte.strip()):
            conexion.execute(sentencia)
        if motor == "sqlite":
            conexion.execute("CREATE INDEX IF NOT EXISTS idx_reservations_departure ON RESERVATIONS(departure_id)")
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()
