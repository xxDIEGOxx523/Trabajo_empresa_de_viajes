# Informe técnico - Viajes Aventura

> Plantilla de trabajo. Completar los campos entre corchetes con datos reales del equipo y adjuntar capturas de las ejecuciones. No dejar enlaces ficticios ni marcar como probado un motor que no se haya ejecutado.

## Portada

- Asignatura: TI3021 - Programación Orientada a Objeto Seguro
- Proyecto: Viajes Aventura
- Integrantes: [nombres completos]
- Roles del equipo: [responsable de proyecto, desarrollo, revisión, documentación u otros roles acordados]
- Docente: [nombre]
- Fecha: [fecha de entrega]

## 1. Problema y requerimientos

La agencia necesita administrar destinos, preparar paquetes con varios destinos y salidas programadas, registrar reservas de clientes y consultar el avance de sus viajes. El sistema separa los perfiles administrador y cliente, controla cupos de cada salida y conserva la información después del reinicio.

**Objetivo general:** implementar una aplicación Python orientada a objetos, organizada por capas, con persistencia en SQLite o MySQL, autenticación, permisos y seguimiento del viaje.

**Alcance del Sprint 3:** gestión de destinos, creación de paquetes y salidas, registro/login, reserva de pasajeros, consulta de historial, seguimiento de etapas e informes de reservas.

Adjuntar o incorporar aquí la tabla RF/RNF priorizada y criterios de aceptación de `requirements.md`.

## 2. Modelos de la solución

Incluir los modelos editables de la carpeta `docs/`:

- BPMN 1: registro y autenticación.
- BPMN 2: preparación de paquete y salida.
- BPMN 3: reserva y seguimiento del viaje.
- UML de casos de uso.
- UML de clases.
- Modelo físico de base de datos.

Explicar brevemente cada diagrama y comprobar que sus nombres coincidan con clases, servicios y tablas implementados.

## 3. Arquitectura y seguridad

La solución se organiza en las capas `dominio`, `persistencia`, `servicios` y `ux`. `DAOFactory` centraliza el acceso a los DAO y `.env` selecciona un solo motor por ejecución.

Las contraseñas se almacenan como hash PBKDF2-HMAC-SHA256 con sal aleatoria. Los servicios verifican sesión y rol. Las reservas se confirman dentro de una transacción que valida los cupos y guarda la reserva, sus pasajeros y la actualización de capacidad. Las etapas del viaje guardan estado actual e historial de cambios con fecha y responsable.

Describir la configuración real utilizada en el equipo:

- SQLite: [versión de Python, ruta de base local, evidencia].
- MySQL: [versión del servidor, base, evidencia de conexión y ejecución].
- Decisión del equipo: [por qué se usa SQLite/MySQL en cada fase].

## 4. Gestión del proyecto

- Roles: [integrante y rol].
- Backlog: [enlace/captura de Jira].
- Sprint 1: [objetivo y tareas].
- Sprint 2: [objetivo y tareas].
- Sprint 3: [objetivo, tareas y resultado].
- Ramas: [nombres de ramas reales].
- Pull Requests: [enlaces, revisores, aprobación y cambios solicitados].

Adjuntar evidencia de Jira y de la revisión por pares. No sustituir estas evidencias con nombres de ramas escritos manualmente.

## 5. Pruebas y uso de IA

Presentar casos válidos e inválidos de cupos, permisos e historial con entrada, resultado esperado, resultado observado y corrección. Incorporar el resultado de `python -m unittest discover -v` y evidencias de una ejecución real en cada motor.

Para el caso revisado con IA, incorporar la sugerencia, la decisión del equipo (aceptada o descartada), la justificación y el resultado comprobado. La auditoría de cupos de `auditoria_ia_sprint3.md` sirve como base; se debe agregar la evidencia real de ejecución MySQL.

## 6. Entrega técnica

- Repositorio: [URL real].
- Jira: [URL real].
- Rama principal: [nombre real].
- Commit final: [hash real].
- Dependencias e instrucciones: `README.md`.
- Evidencia de inicio y recorrido completo: [capturas o enlaces].
- Evidencia de pruebas de SQLite y MySQL: [capturas/logs].

## Conclusión

Indicar qué necesidades quedaron resueltas, qué evidencia demuestra el resultado y qué mejora quedó pendiente. Aclarar la decisión sobre la fórmula de costo del paquete, ya que el equipo debe definirla antes de afirmar que ese cálculo está automatizado.
