# Viajes Aventura

**Sistema de gestión para una agencia de viajes**  
**Asignatura:** TI3021 - Programación Orientada a Objeto Seguro

## 1. Objetivo del sistema

Centralizar la gestión de destinos, paquetes turísticos, salidas programadas, reservas y seguimiento de viajes. El Sprint 3 integra el recorrido de administrador y cliente con autenticación, permisos, validación de cupos y persistencia.

## 2. Funcionalidades implementadas

### Administrador

- Iniciar sesión con rol de administrador.
- Registrar, modificar, consultar y desactivar destinos.
- Crear paquetes asociados a uno o más destinos.
- Programar una salida con fecha, fecha de regreso y capacidad.
- Consultar reservas y pasajeros, aplicando filtros por paquete, período y estado.
- Registrar y actualizar etapas del viaje en estado `pending`, `in_progress` o `completed`.
- Cada cambio de etapa guarda fecha, estado, observación y responsable en un historial auditable.

### Cliente

- Registrarse e iniciar sesión.
- Consultar paquetes y salidas disponibles junto con sus cupos.
- Reservar una salida para uno o más pasajeros identificados por nombre.
- El sistema comprueba cupos dentro de una transacción antes de confirmar la reserva.
- Consultar exclusivamente sus propias reservas, pasajeros y avance del viaje.

### Seguridad y persistencia

- Las contraseñas se almacenan mediante PBKDF2-HMAC-SHA256 con sal aleatoria.
- El menú oculta el ingreso de las contraseñas mediante `getpass`.
- Los servicios comprueban la sesión y el rol antes de ejecutar acciones protegidas.
- SQLite inicia la reserva con `BEGIN IMMEDIATE`; MySQL bloquea la fila de la salida mediante `SELECT ... FOR UPDATE`.
- Los registros se mantienen después de cerrar y abrir nuevamente la aplicación.
- Se puede seleccionar SQLite o MySQL desde `.env`; los servicios y DAO se reutilizan.

## 3. Organización del proyecto

La estructura conserva el patrón de EcoTech Solutions: `main.py` y `semilla.py` en la raíz, con capas `dominio`, `persistencia`, `servicios` y `ux` dentro de `src`.

```text
viajes-aventura/
├── main.py
├── semilla.py
├── requirements.txt
├── .env.example
├── README.md
├── ARQUITECTURA_POR_CAPAS.md
├── viajes_aventura_mysql.sql
├── docs/
│   ├── requirements.md
│   ├── sprint3_checklist.md
│   ├── pruebas_sprint3.md
│   ├── auditoria_ia_sprint3.md
│   ├── informe_tecnico_base.md
│   ├── plan.md
│   ├── git-workflow.md
│   ├── diagrama_bd_viajes_aventura.puml
│   ├── uml_casos_de_uso.puml
│   ├── uml_clases.puml
│   └── bpmn/ (3 diagramas editables .drawio)
├── src/
│   ├── dominio/
│   ├── persistencia/   # conexiones, esquemas y DAO
│   ├── servicios/      # autenticación, seguridad y casos de uso
│   └── ux/             # interfaz de terminal
├── data/               # base SQLite local, no versionar
└── tests/
```

## 4. Requisitos previos

- Python 3.10 o superior.
- Para SQLite no se necesita instalar un servidor.
- Para MySQL se necesita un servidor activo y un usuario con permisos para crear la base de datos.

Instalar dependencias en PowerShell desde la carpeta raíz:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 5. Configurar la base de datos

Copiar `.env.example` como `.env`. El archivo `.env` contiene datos locales y no debe subirse al repositorio.

### SQLite

```env
DB_BACKEND=sqlite
DB_PATH=./data/viajes_aventura.db
```

### MySQL

```env
DB_BACKEND=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=tu_clave
DB_NAME=viajes_aventura
```

El sistema crea el esquema y, en MySQL, la base de datos seleccionada si el usuario cuenta con permisos. Los esquemas están separados por motor: `src/persistencia/viajes_aventura_sqlite.sql` y `viajes_aventura_mysql.sql`.

La conexión MySQL declara explícitamente `utf8mb4` con la intercalación `utf8mb4_unicode_ci` para mantener compatibilidad entre MySQL y MariaDB. Esto evita que el conector solicite automáticamente `utf8mb4_0900_ai_ci`, intercalación predeterminada de MySQL 8 que no está disponible en algunas versiones de MariaDB.

Si aparece un error de intercalación, comprueba qué motor y versión estás usando desde Workbench o el cliente SQL:

```sql
SELECT VERSION(), @@version_comment;
SHOW COLLATION LIKE 'utf8mb4_unicode_ci';
```

El segundo comando debe devolver `utf8mb4_unicode_ci`. Si el error menciona `utf8mb4_0900_ai_ci`, revisa que estés ejecutando esta versión actualizada de `src/persistencia/conexion.py` y que no estés importando otro archivo de conexión.

Para instalaciones anteriores se agregan las columnas `CUSTOMERS.role` y `RESERVATIONS.departure_id` cuando faltan, además de crear las nuevas tablas del Sprint 3. Antes de actualizar una base de datos que contenga información importante, realizar una copia de seguridad.

## 6. Semilla de demostración

Ejecutar:

```powershell
python semilla.py
```

La semilla funciona con ambos motores y es idempotente. Incluye:

| Tabla | Registros de demostración |
|---|---:|
| `CUSTOMERS` | 10 clientes + 1 administrador |
| `DESTINATIONS` | 10 |
| `PACKAGES` | 10 |
| `PACKAGE_DESTINATIONS` | 20 relaciones |
| `DEPARTURES` | 10 salidas programadas |
| `RESERVATIONS` | 10 |
| `RESERVATION_PASSENGERS` | 26 pasajeros |
| `TRIP_STAGES` | 30 etapas |
| `TRIP_STAGE_HISTORY` | 30 entradas iniciales de auditoría |

Credenciales solo para pruebas locales:

- Administrador: `admin@viajesaventura.cl` / `Admin1234!`
- Clientes de demostración: `camila.rojas@example.com` hasta `lucas.torres@example.com` / `Demo1234!`

No reutilizar estas credenciales en producción.

## 7. Ejecutar el sistema

```powershell
python main.py
```

El programa prepara el esquema, carga datos de demostración sin duplicarlos y presenta el menú de registro/inicio de sesión. Para cerrar la sesión se vuelve al menú inicial; para finalizar se escoge `0`.

## 8. Ejecutar pruebas automatizadas

```powershell
python -m unittest discover -v
```

Las pruebas incluidas verifican la semilla idempotente, autenticación de administrador y cliente, permisos, creación de paquete/salida, reserva, cupos, pasajeros y auditoría del avance del viaje. La suite automatizada incluida utiliza SQLite.

Para comprobar también MySQL, configurar `.env` con `DB_BACKEND=mysql`, iniciar el servidor y ejecutar `python semilla.py`, `python -m unittest discover -v` y `python main.py`. El equipo debe adjuntar evidencia de una ejecución real en MySQL; la base de datos MySQL no se pudo ejecutar en este entorno de preparación.

## 9. Evidencias y proceso de equipo

- Registrar en Jira el responsable, revisor, estado y evidencia de cada tarea.
- Trabajar en ramas por tarea y abrir Pull Requests hacia `main`.
- No subir cambios directamente a `main`.
- Conservar evidencia de revisión y aprobación de Pull Requests.
- Los tres diagramas BPMN, UML, el modelo físico de BD y el informe deben mantenerse sincronizados con el código.
- Conservar la sugerencia de IA, la decisión del equipo y el resultado de la prueba en `docs/auditoria_ia_sprint3.md`.

## 10. Entrega técnica

La entrega final debe incluir portada, integrantes, enlaces al repositorio y Jira, commit final, dependencias, instrucciones de instalación y ejecución, modelos actualizados, casos de prueba con resultados y correcciones justificadas. Consultar `docs/sprint3_checklist.md` y `docs/pruebas_sprint3.md` antes de la defensa.

## 11. Reglas de negocio aún por acordar

La interfaz solicita al administrador el costo total del paquete por pasajero. La guía previa del proyecto menciona cálculo a partir de costos de destinos, pero la fórmula completa (transporte, alojamiento, margen u otros recargos) no está definida en el material disponible. El equipo debe acordarla, documentarla y ajustar el cálculo antes de presentar esa funcionalidad como automatizada.
