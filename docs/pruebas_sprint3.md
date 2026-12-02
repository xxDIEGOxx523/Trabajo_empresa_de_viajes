# Registro de pruebas - Sprint 3

## Resultado ejecutado durante la preparación

Entorno probado: Python local + SQLite con una base temporal. La base fue creada desde cero y la semilla se ejecutó dos veces.

| Caso | Acción | Resultado observado | Estado |
|---|---|---|---|
| P-01 | Ejecutar la semilla dos veces. | Se mantuvieron 11 cuentas (10 clientes y 1 administrador), 10 destinos, 10 paquetes, 20 relaciones, 10 salidas, 10 reservas, 26 pasajeros, 30 etapas y 30 entradas de historial. | Aprobado |
| P-02 | Iniciar sesión como administrador. | Se autentica `admin` y el servicio devuelve datos de usuario sin hash. | Aprobado |
| P-03 | Iniciar sesión como cliente. | Se autentica `customer` con contraseña verificada. | Aprobado |
| P-04 | Usar contraseña incorrecta. | Se rechaza el acceso. | Aprobado |
| P-05 | Reservar una salida con dos pasajeros. | Se crea reserva, pasajeros y se actualiza la cantidad reservada en una transacción. | Aprobado |
| P-06 | Reservar más pasajeros que cupos restantes. | La operación se rechaza y no confirma la reserva. | Aprobado |
| P-07 | Ejecutar reserva como administrador. | El servicio bloquea la acción por rol. | Aprobado |
| P-08 | Consultar las reservas administrativas como cliente. | El servicio bloquea la consulta. | Aprobado |
| P-09 | Modificar una etapa de viaje. | Se actualiza el estado y se agrega una entrada con fecha y responsable a `TRIP_STAGE_HISTORY`. | Aprobado |
| P-10 | Crear paquete, destinos y salida desde el servicio. | Se guardan el paquete, las relaciones y la salida; la oferta la incluye. | Aprobado por prueba unitaria del servicio |
| P-11 | Reiniciar/conectar de nuevo y leer la reserva. | La reserva y sus pasajeros se recuperan desde un DAO nuevo. | Aprobado |
| P-12 | Ejecutar `main.py` y salir desde el menú. | El programa prepara la BD, muestra el inicio y finaliza de forma normal. | Aprobado |
| P-13 | Crear un paquete con destinos y salida futura como administrador. | Se guarda paquete, orden de destinos y salida con cupos; aparece en la oferta. | Aprobado |
| P-14 | Consultar reservas como administrador filtrando paquete y estado. | Se obtiene la reserva correspondiente y los pasajeros asociados. | Aprobado |

Comando utilizado:

```powershell
python -m unittest discover -v
```

La suite local termina con `OK`. Al momento de preparar este paquete se ejecutaron pruebas automatizadas en SQLite. La conexión MySQL real no está disponible en este entorno; el equipo debe correr P-01 a P-12 con su servidor MySQL y adjuntar capturas/registro de esa ejecución. No se debe afirmar que MySQL fue probado hasta hacerlo.

## Plantilla para prueba de laboratorio del equipo

| Campo | Completar durante la demostración |
|---|---|
| Caso | P-__ |
| Entrada | |
| Resultado esperado | |
| Resultado observado | |
| Corrección aplicada (si hubo) | |
| Motor y versión | |
| Responsable / revisor | |
| Evidencia (captura, log o PR) | |
