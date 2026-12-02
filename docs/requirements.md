# Requerimientos de Viajes Aventura

## 1. Requerimientos funcionales del Sprint 3

| ID | Requerimiento | Prioridad | Criterio de aceptación |
|---|---|---|---|
| RF-01 | Gestionar destinos. | Alta | El administrador registra, modifica, consulta y desactiva destinos. |
| RF-02 | Preparar paquetes turísticos. | Alta | El administrador crea paquetes y asocia uno o más destinos en un orden. |
| RF-03 | Programar salidas. | Alta | Cada salida tiene fechas, capacidad y estado propios. |
| RF-04 | Consultar oferta. | Alta | El cliente ve las salidas disponibles y sus cupos restantes. |
| RF-05 | Registrar clientes. | Alta | Una persona crea una cuenta con correo único y contraseña protegida. |
| RF-06 | Autenticar usuarios. | Alta | El acceso diferencia los roles administrador y cliente. |
| RF-07 | Controlar permisos. | Alta | Los servicios validan sesión y rol antes de permitir acciones protegidas. |
| RF-08 | Reservar pasajeros. | Alta | El cliente registra una reserva asociada a una salida concreta y sus pasajeros. |
| RF-09 | Validar disponibilidad. | Alta | La reserva se rechaza cuando los cupos son insuficientes; la operación confirma reserva y descuento de cupos en una transacción. |
| RF-10 | Consultar historial propio. | Alta | El cliente solo consulta sus reservas, pasajeros y avance de sus viajes. |
| RF-11 | Gestionar avance del viaje. | Alta | El administrador registra etapas `pending`, `in_progress` o `completed`. |
| RF-12 | Auditar cambios de etapas. | Alta | Cada actualización conserva estado, observación, fecha y responsable. |
| RF-13 | Consultar pasajeros y reservas. | Alta | El administrador filtra reservas por paquete, período y estado, y revisa pasajeros. |
| RF-14 | Persistir información. | Alta | Reservas, pasajeros, cupos y etapas siguen disponibles después del reinicio. |

## 2. Requerimientos no funcionales

| ID | Requerimiento | Criterio de aceptación |
|---|---|---|
| RNF-01 | Seguridad de contraseñas. | Se utiliza PBKDF2-HMAC-SHA256 con sal aleatoria; nunca se guarda texto plano. |
| RNF-02 | Validación de entradas. | Fechas, costos, capacidad, cantidad y estados se validan antes de guardar. |
| RNF-03 | Manejo de errores. | Los mensajes son comprensibles y la interfaz vuelve al menú después de una entrada inválida. |
| RNF-04 | Integridad y concurrencia. | La reserva valida y actualiza cupos dentro de una transacción; MySQL bloquea la salida seleccionada. |
| RNF-05 | Arquitectura por capas. | Dominio, persistencia, servicios y UX mantienen responsabilidades separadas. |
| RNF-06 | Portabilidad. | SQLite y MySQL comparten DAO y servicios; solo cambia la conexión y el esquema. |
| RNF-07 | Persistencia histórica. | Las reservas y los cambios de avance se conservan en tablas relacionales. |
| RNF-08 | Convenciones. | Código y SQL en inglés; mensajes de interfaz en español. |

## 3. Reglas de negocio implementadas

- Solo un usuario autenticado con rol `admin` puede gestionar destinos, paquetes, reservas de todos los clientes y etapas del viaje.
- Solo un usuario con rol `customer` puede crear reservas y consultar su propio historial.
- La salida programada contiene capacidad y cantidad de cupos reservados.
- El número de pasajeros debe ser mayor que cero y no puede superar los cupos restantes.
- El administrador puede consultar todas las salidas para registrar seguimiento, aunque una salida ya no admita nuevas reservas.
- El importe de una reserva es el costo por pasajero del paquete multiplicado por el número de pasajeros.
- Las etapas del viaje pertenecen a una salida programada; los cambios se conservan en `TRIP_STAGE_HISTORY`.
- Los destinos se desactivan lógicamente para no romper paquetes ni información histórica.

## 4. Regla pendiente de definición del equipo

El administrador ingresa el precio por pasajero del paquete. La fórmula que calcule automáticamente ese precio usando costos de destinos, transporte, alojamiento, margen u otros cargos no se puede definir sin un acuerdo de negocio. El equipo debe documentar su fórmula, si se exige automatización en la evaluación.
