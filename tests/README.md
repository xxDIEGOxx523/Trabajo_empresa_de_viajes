# Pruebas

Desde la raíz del proyecto, con el entorno virtual activo:

```powershell
python -m unittest discover -v
```

La suite incluida ejecuta pruebas de integración contra una base SQLite temporal. Incluye idempotencia de semilla, login por rol, creación de paquetes y salidas, reservas, cupos, pasajeros, historial y auditoría de etapas.

Para validar MySQL, configurar primero `.env` con `DB_BACKEND=mysql`, preparar un usuario y servidor MySQL, ejecutar `python semilla.py` y repetir la demostración funcional descrita en `docs/sprint3_checklist.md`. El proyecto se preparó con adaptador y esquema MySQL, pero la suite local no constituye una prueba de conexión real a ese servidor.
