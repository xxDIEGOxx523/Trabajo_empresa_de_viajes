"""Reservas, control transaccional de cupos e historial de viaje."""
from datetime import date
from .seguridad import exigir_rol
from src.persistencia.conexion import abrir_conexion, obtener_motor
from src.persistencia.base_dao import filas_a_diccionarios


class GestionReservas:
    def __init__(self, reservation_dao, departure_dao, passenger_dao, trip_stage_dao):
        self.reservation_dao = reservation_dao
        self.departure_dao = departure_dao
        self.passenger_dao = passenger_dao
        self.trip_stage_dao = trip_stage_dao

    def reservar(self, usuario, departure_id, passenger_names):
        exigir_rol(usuario, "customer")
        try:
            departure_id = int(departure_id)
        except (TypeError, ValueError):
            raise ValueError("Seleccione una salida válida.")
        nombres_originales = list(passenger_names)
        if not nombres_originales or any(not str(nombre).strip() for nombre in nombres_originales):
            raise ValueError("Debe registrar un nombre para cada pasajero.")
        nombres = [str(nombre).strip() for nombre in nombres_originales]
        if any(len(nombre) < 3 for nombre in nombres):
            raise ValueError("Cada pasajero debe tener un nombre de al menos 3 caracteres.")

        conexion = abrir_conexion()
        try:
            if obtener_motor() == "sqlite":
                conexion.execute("BEGIN IMMEDIATE")
                sql_lock = ""
            else:
                conexion.begin()
                sql_lock = " FOR UPDATE"
            cursor = conexion.execute(
                "SELECT d.id,d.package_id,d.departure_date,d.capacity,d.reserved_count,d.status, "
                "p.name AS package_name,p.total_cost,p.status AS package_status "
                "FROM DEPARTURES d JOIN PACKAGES p ON p.id=d.package_id WHERE d.id=?" + sql_lock,
                (departure_id,),
            )
            fila = cursor.fetchone()
            if fila is None:
                raise ValueError("La salida seleccionada no existe.")
            datos = filas_a_diccionarios(cursor, [fila])[0]
            if datos["status"] != "available" or datos["package_status"] != "available":
                raise ValueError("La salida o el paquete ya no está disponible.")
            if date.fromisoformat(str(datos["departure_date"])[:10]) < date.today():
                raise ValueError("No se puede reservar una salida que ya comenzó.")
            disponibles = int(datos["capacity"]) - int(datos["reserved_count"])
            if len(nombres) > disponibles:
                raise ValueError(f"Cupos insuficientes. Disponibles: {disponibles}.")

            total = float(datos["total_cost"]) * len(nombres)
            cursor = conexion.execute(
                "INSERT INTO RESERVATIONS (customer_id,package_id,departure_id,number_of_people,total_price,status) "
                "VALUES (?,?,?,?,?,'confirmed')",
                (usuario["id"], datos["package_id"], departure_id, len(nombres), total),
            )
            reservation_id = cursor.lastrowid
            pasajeros = [(reservation_id, nombre, None) for nombre in nombres]
            conexion.executemany(
                "INSERT INTO RESERVATION_PASSENGERS (reservation_id,full_name,age) VALUES (?,?,?)",
                pasajeros,
            )
            conexion.execute(
                "UPDATE DEPARTURES SET reserved_count=reserved_count+? WHERE id=?",
                (len(nombres), departure_id),
            )
            conexion.commit()
            return {"reservation_id": reservation_id, "total_price": total,
                    "number_of_people": len(nombres), "package_name": datos["package_name"]}
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def historial_cliente(self, usuario):
        exigir_rol(usuario, "customer")
        reservas = self.reservation_dao.historial_cliente(usuario["id"])
        for reserva in reservas:
            reserva["passengers"] = self.passenger_dao.pasajeros_de_reserva(reserva["reservation_id"])
            reserva["stages"] = (
                self.trip_stage_dao.etapas_de_salida(reserva["departure_id"])
                if reserva.get("departure_id") else []
            )
            for etapa in reserva["stages"]:
                etapa["history"] = self.trip_stage_dao.historial_etapa(etapa["id"])
        return reservas

    def listar_reservas_admin(self, usuario, package_id=None, date_from=None, date_to=None, status=None):
        exigir_rol(usuario, "admin")
        if date_from:
            date.fromisoformat(date_from)
        if date_to:
            date.fromisoformat(date_to)
        if date_from and date_to and date_to < date_from:
            raise ValueError("El período final no puede ser anterior al inicial.")
        if status and status not in {"confirmed", "cancelled", "completed"}:
            raise ValueError("Estado de reserva no válido.")
        reservas = self.reservation_dao.informe_administrativo(package_id, date_from, date_to, status)
        for reserva in reservas:
            reserva["passengers"] = self.passenger_dao.pasajeros_de_reserva(reserva["reservation_id"])
        return reservas

    def listar_salidas_admin(self, usuario):
        exigir_rol(usuario, "admin")
        return self.departure_dao.listar_todas()

    def registrar_etapa(self, usuario, departure_id, stage_name, description, status):
        exigir_rol(usuario, "admin")
        if status not in {"pending", "in_progress", "completed"}:
            raise ValueError("El estado debe ser pending, in_progress o completed.")
        if len((stage_name or "").strip()) < 3:
            raise ValueError("El nombre de la etapa debe tener al menos 3 caracteres.")
        if not self.departure_dao.consultar_uno("SELECT id FROM DEPARTURES WHERE id=?", (departure_id,)):
            raise ValueError("No existe esa salida programada.")
        return self.trip_stage_dao.agregar_etapa(
            int(departure_id), stage_name.strip(), (description or "").strip(), status, usuario["id"]
        )

    def actualizar_etapa(self, usuario, stage_id, status, description):
        exigir_rol(usuario, "admin")
        if status not in {"pending", "in_progress", "completed"}:
            raise ValueError("Estado de etapa no válido.")
        actualizado = self.trip_stage_dao.actualizar_etapa(int(stage_id), status, description, usuario["id"])
        if not actualizado:
            raise ValueError("No existe la etapa indicada.")
