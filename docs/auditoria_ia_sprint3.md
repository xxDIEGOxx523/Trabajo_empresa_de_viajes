# Auditoría de una regla con IA - Sprint 3

## Regla revisada

Una reserva no puede superar los cupos disponibles de una salida programada. La capacidad se comprueba sobre la salida concreta, no solamente sobre el paquete.

## Pregunta utilizada para la revisión

> Revisa el caso límite: una salida tiene capacidad 12 y ya tiene 2 pasajeros reservados. Un cliente intenta reservar para 11 pasajeros. ¿Cuál debe ser el resultado esperado y qué condición debe proteger el servicio para evitar sobreventa?

## Sugerencia de la IA

La salida dispone de 10 cupos (`12 - 2`), por lo que la reserva de 11 pasajeros debe rechazarse. La comprobación de cupos y la escritura de la reserva deben formar parte de una sola transacción. En MySQL se debe bloquear la fila de la salida mientras se valida; en SQLite se debe iniciar una transacción de escritura antes de consultar los cupos.

## Decisión del equipo

Sugerencia aceptada porque coincide con la regla de disponibilidad del proyecto y evita que dos solicitudes confirmen más pasajeros que la capacidad registrada.

## Implementación revisada

- `GestionReservas.reservar()` comprueba estado y cupos antes de insertar.
- SQLite utiliza `BEGIN IMMEDIATE`.
- MySQL utiliza `SELECT ... FOR UPDATE` dentro de una transacción.
- Reserva, pasajeros y actualización de `reserved_count` se confirman o revierten como una única operación.

## Comprobación con datos ficticios

- Capacidad de salida: 12.
- Pasajeros reservados antes de la prueba: 2.
- Cupos disponibles: 10.
- Solicitud inválida: 11 pasajeros.
- Resultado esperado: error por cupos insuficientes y ninguna reserva nueva.
- Prueba automatizada: `test_capacity_and_role_permissions` en `tests/test_sprint3.py`.
- Resultado observado en SQLite: prueba aprobada; la operación se rechaza.

## Límite de esta evidencia

La prueba automatizada incluida se ejecutó con SQLite. La misma regla está implementada para MySQL, pero se debe repetir el caso con un servidor MySQL real y adjuntar la salida/captura correspondiente antes de afirmar que ambos motores quedaron verificados.
