# Arquitectura por capas - Viajes Aventura

La organización sigue el patrón de EcoTech Solutions: `main.py` y `semilla.py` en la raíz; dentro de `src`, las capas `dominio`, `persistencia`, `servicios` y `ux`.

## Capas y responsabilidades

| Capa | Responsabilidad | Componentes principales |
|---|---|---|
| Dominio | Entidades y validaciones de negocio. | `Customer`, `Destination`, `Package`, `Reservation`. |
| Persistencia | Conexiones, esquemas SQL, DAOs y transacciones. | `conexion.py`, `crear_db.py`, `DAOFactory`, `*_dao.py`. |
| Servicios | Casos de uso y reglas de negocio. | `GestionAutenticacion`, `GestionDestinos`, `GestionPaquetes`, `GestionReservas`, `seguridad.py`. |
| UX | Menús, captura de entradas y mensajes en español. | `TerminalInterface` en `src/ux/interfaz.py`. |

## Flujo principal

`main.py` -> `semilla.py` / `crear_db.py` -> `DAOFactory` -> servicios -> interfaz de terminal.

La interfaz no contiene SQL. Los servicios aplican validaciones y permisos; los DAO concentran las consultas. La conexión centralizada permite seleccionar un único motor por ejecución.

## Modelo de persistencia

- `CUSTOMERS`: cuentas de acceso, con rol `admin` o `customer`.
- `DESTINATIONS`: lugares turísticos disponibles.
- `PACKAGES`: definición y precio por pasajero de la oferta.
- `PACKAGE_DESTINATIONS`: destinos que componen cada paquete y su orden.
- `DEPARTURES`: salidas concretas con fechas y capacidad.
- `RESERVATIONS`: cliente, paquete, salida, cantidad, precio y estado.
- `RESERVATION_PASSENGERS`: personas incluidas en cada reserva.
- `TRIP_STAGES`: estado actual de cada etapa de una salida.
- `TRIP_STAGE_HISTORY`: registro histórico de estado, fecha y responsable.

## Seguridad y disponibilidad

Las contraseñas se derivan con PBKDF2-HMAC-SHA256. `GestionAutenticacion` entrega un usuario sin el hash; `seguridad.py` centraliza comprobación de rol. Para reservar, el servicio abre una transacción, verifica la capacidad y el estado de la salida, inserta la reserva y pasajeros, actualiza `reserved_count` y confirma todo junto. En SQLite se usa `BEGIN IMMEDIATE`; en MySQL se utiliza `SELECT ... FOR UPDATE`.

Las etapas de viaje registran tanto el estado actual como cada cambio en `TRIP_STAGE_HISTORY`, con timestamp y usuario responsable.

## Motores de base de datos

- `DB_BACKEND=sqlite`: biblioteca estándar `sqlite3` y `src/persistencia/viajes_aventura_sqlite.sql`.
- `DB_BACKEND=mysql`: `mysql-connector-python` y `viajes_aventura_mysql.sql`.
- Los DAO usan `?` como marcador interno; el adaptador MySQL lo convierte a `%s`.
- No hay sincronización simultánea: se usa un motor por ejecución.
