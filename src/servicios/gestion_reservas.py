
from datetime import date
from .seguridad import require_role
from src.persistencia.conexion import open_connection, get_database_backend
from src.persistencia.base_dao import rows_to_dicts


class ReservationService:
    def __init__(self, reservation_dao, departure_dao, passenger_dao, trip_stage_dao):
        self.reservation_dao = reservation_dao
        self.departure_dao = departure_dao
        self.passenger_dao = passenger_dao
        self.trip_stage_dao = trip_stage_dao

    def create_reservation(self, user, departure_id, passenger_names):
        require_role(user, "customer")
        try:
            departure_id = int(departure_id)
        except (TypeError, ValueError):
            raise ValueError("Seleccione una salida válida.")
        original_names = list(passenger_names)
        if not original_names or any(not str(name).strip() for name in original_names):
            raise ValueError("Debe registrar un nombre para cada pasajero.")
        names = [str(name).strip() for name in original_names]
        if any(len(name) < 3 for name in names):
            raise ValueError("Cada pasajero debe tener un nombre de al menos 3 caracteres.")

        connection = open_connection()
        try:
            if get_database_backend() == "sqlite":
                connection.execute("BEGIN IMMEDIATE")
                sql_lock = ""
            else:
                connection.begin()
                sql_lock = " FOR UPDATE"
            cursor = connection.execute(
                "SELECT d.id,d.package_id,d.departure_date,d.capacity,d.reserved_count,d.status, "
                "p.name AS package_name,p.total_cost,p.status AS package_status "
                "FROM DEPARTURES d JOIN PACKAGES p ON p.id=d.package_id WHERE d.id=?" + sql_lock,
                (departure_id,),
            )
            row_data = cursor.fetchone()
            if row_data is None:
                raise ValueError("La salida seleccionada no existe.")
            data = rows_to_dicts(cursor, [row_data])[0]
            if data["status"] != "available" or data["package_status"] != "available":
                raise ValueError("La salida o el paquete ya no está disponible.")
            if date.fromisoformat(str(data["departure_date"])[:10]) < date.today():
                raise ValueError("No se puede reservar una salida que ya comenzó.")
            available = int(data["capacity"]) - int(data["reserved_count"])
            if len(names) > available:
                raise ValueError(f"Cupos insuficientes. Disponibles: {available}.")

            total = float(data["total_cost"]) * len(names)
            cursor = connection.execute(
                "INSERT INTO RESERVATIONS (customer_id,package_id,departure_id,number_of_people,total_price,status) "
                "VALUES (?,?,?,?,?,'confirmed')",
                (user["id"], data["package_id"], departure_id, len(names), total),
            )
            reservation_id = cursor.lastrowid
            passengers = [(reservation_id, name, None) for name in names]
            connection.executemany(
                "INSERT INTO RESERVATION_PASSENGERS (reservation_id,full_name,age) VALUES (?,?,?)",
                passengers,
            )
            connection.execute(
                "UPDATE DEPARTURES SET reserved_count=reserved_count+? WHERE id=?",
                (len(names), departure_id),
            )
            connection.commit()
            return {"reservation_id": reservation_id, "total_price": total,
                    "number_of_people": len(names), "package_name": data["package_name"]}
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get_customer_history(self, user):
        require_role(user, "customer")
        reservations = self.reservation_dao.get_customer_history(user["id"])
        for reservation in reservations:
            reservation["passengers"] = self.passenger_dao.get_reservation_passengers(reservation["reservation_id"])
            reservation["stages"] = (
                self.trip_stage_dao.get_departure_stages(reservation["departure_id"])
                if reservation.get("departure_id") else []
            )
            for stage in reservation["stages"]:
                stage["history"] = self.trip_stage_dao.get_stage_history(stage["id"])
        return reservations

    def get_admin_reservations(self, user, package_id=None, date_from=None, date_to=None, status=None):
        require_role(user, "admin")
        if date_from:
            date.fromisoformat(date_from)
        if date_to:
            date.fromisoformat(date_to)
        if date_from and date_to and date_to < date_from:
            raise ValueError("El período final no puede ser anterior al inicial.")
        if status and status not in {"confirmed", "cancelled", "completed"}:
            raise ValueError("Estado de reserva no válido.")
        reservations = self.reservation_dao.get_admin_report(package_id, date_from, date_to, status)
        for reservation in reservations:
            reservation["passengers"] = self.passenger_dao.get_reservation_passengers(reservation["reservation_id"])
        return reservations

    def get_admin_departures(self, user):
        require_role(user, "admin")
        return self.departure_dao.get_all()

    def create_stage(self, user, departure_id, stage_name, description, status):
        require_role(user, "admin")
        if status not in {"pending", "in_progress", "completed"}:
            raise ValueError("El estado debe ser pending, in_progress o completed.")
        if len((stage_name or "").strip()) < 3:
            raise ValueError("El nombre de la etapa debe tener al menos 3 caracteres.")
        if not self.departure_dao.query_one("SELECT id FROM DEPARTURES WHERE id=?", (departure_id,)):
            raise ValueError("No existe esa salida programada.")
        return self.trip_stage_dao.add_stage(
            int(departure_id), stage_name.strip(), (description or "").strip(), status, user["id"]
        )

    def update_stage(self, user, stage_id, status, description):
        require_role(user, "admin")
        if status not in {"pending", "in_progress", "completed"}:
            raise ValueError("Estado de etapa no válido.")
        actualizado = self.trip_stage_dao.update_stage(int(stage_id), status, description, user["id"])
        if not actualizado:
            raise ValueError("No existe la etapa indicada.")
