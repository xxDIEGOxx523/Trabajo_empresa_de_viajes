# Checklist de cierre - Sprint 3

Esta lista traduce la Clase 5 / Semana 3 a pasos demostrables. Marcar un punto solo cuando exista código funcional y una evidencia que se pueda mostrar.

## 1. Preparar el entorno

- [ ] Clonar o descargar la versión final del repositorio.
- [ ] Crear y activar el entorno virtual.
- [ ] Instalar `requirements.txt`.
- [ ] Configurar `.env` para el motor que se demostrará.
- [ ] Ejecutar `python semilla.py` y guardar la salida con los totales.
- [ ] Ejecutar también en MySQL y guardar evidencia de la conexión real.

## 2. Demostración funcional obligatoria

- [ ] Iniciar el sistema con `python main.py`.
- [ ] Entrar como administrador (`admin@viajesaventura.cl`, `Admin1234!`).
- [ ] Registrar un destino de prueba.
- [ ] Crear un paquete con al menos dos destinos y una salida futura con capacidad definida.
- [ ] Consultar las salidas publicadas y mostrar los cupos.
- [ ] Cerrar sesión e ingresar como cliente (`camila.rojas@example.com`, `Demo1234!`) o registrar un cliente nuevo.
- [ ] Reservar para dos pasajeros e ingresar ambos nombres.
- [ ] Mostrar que la reserva quedó confirmada y que los cupos bajaron.
- [ ] Consultar el historial del cliente y mostrar sus pasajeros.
- [ ] Volver al administrador y registrar una etapa del viaje.
- [ ] Cambiar el estado de esa etapa (por ejemplo, `pending` a `in_progress`).
- [ ] Volver al cliente y consultar el historial; mostrar etapa, fecha y responsable.
- [ ] Cerrar y reiniciar el programa; verificar que reserva, pasajeros, cupos y avance siguen disponibles.

## 3. Pruebas de error y permisos

- [ ] Intentar reservar una salida con cupos insuficientes y mostrar el rechazo.
- [ ] Intentar iniciar sesión con contraseña incorrecta.
- [ ] Intentar entrar a una función de administrador usando un cliente y comprobar el bloqueo.
- [ ] Probar una fecha inválida, un costo no numérico y una capacidad no válida.
- [ ] Comprobar que el menú continúa después de una entrada incorrecta.
- [ ] Ejecutar `python -m unittest discover -v` y guardar el resultado.
- [ ] Repetir el flujo con MySQL; la prueba automatizada local actual cubre SQLite.

## 4. Evidencias del equipo

- [ ] En Jira, completar las tareas del Sprint 3 con responsable, revisor, estado y evidencia.
- [ ] Mostrar ramas de trabajo y Pull Requests con revisión de otro integrante.
- [ ] No integrar cambios mediante push directo a `main`.
- [ ] Actualizar los tres BPMN, casos de uso UML, diagrama de clases UML y modelo físico de BD para que coincidan con el código.
- [ ] Conservar evidencia de un caso correcto, un caso inválido, el resultado y la corrección aplicada.
- [ ] Si utilizaron IA como auditor, conservar sugerencia, decisión del equipo y resultado de la prueba.

## 5. Entrega e informe técnico

- [ ] Portada con asignatura, proyecto e integrantes.
- [ ] Problema, objetivo, alcance, RF/RNF priorizados y criterios de aceptación.
- [ ] Tres diagramas BPMN, UML de casos de uso, UML de clases y modelo físico de BD.
- [ ] Arquitectura por capas y justificación de SQLite/MySQL, autenticación, permisos y validaciones.
- [ ] Roles, backlog, sprints, tareas Jira, ramas y Pull Requests.
- [ ] Pruebas de cupos, permisos e historial, correcciones y uso justificado de IA.
- [ ] Enlaces reales al repositorio y Jira, commit final y README ejecutable.
- [ ] Cada integrante prepara una regla, componente, prueba, resultado y corrección para su defensa individual.

## 6. Datos que deben reemplazar antes de entregar

- [ ] Sustituir las credenciales demo por la cuenta de demostración elegida para la presentación; no incluir contraseñas privadas.
- [ ] Agregar integrantes, roles, URL real del repositorio, URL real de Jira y hash del commit final.
- [ ] Adjuntar capturas reales de ejecución en SQLite y MySQL.
- [ ] Acordar y documentar la fórmula de costo del paquete si la rúbrica exige cálculo automático.
