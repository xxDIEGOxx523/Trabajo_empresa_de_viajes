"""Creación de paquetes turísticos y salidas programadas."""
from datetime import date
from .seguridad import exigir_rol, exigir_autenticado


class GestionPaquetes:
    def __init__(self, package_dao, destination_dao, package_destination_dao, departure_dao):
        self.package_dao = package_dao
        self.destination_dao = destination_dao
        self.package_destination_dao = package_destination_dao
        self.departure_dao = departure_dao

    def listar_oferta(self, usuario):
        exigir_autenticado(usuario)
        return self.departure_dao.listar_disponibles()

    def crear_paquete(self, usuario, name, description, destination_ids, departure_date,
                      return_date, total_cost, capacity):
        exigir_rol(usuario, "admin")
        name = (name or "").strip()
        if len(name) < 3:
            raise ValueError("El nombre del paquete debe tener al menos 3 caracteres.")
        ids = []
        for raw_id in destination_ids:
            try:
                destination_id = int(raw_id)
            except (TypeError, ValueError):
                raise ValueError("Todos los identificadores de destinos deben ser números enteros.")
            if destination_id not in ids:
                ids.append(destination_id)
        if not ids:
            raise ValueError("Seleccione al menos un destino para el paquete.")
        for destination_id in ids:
            if not self.destination_dao.buscar(destination_id):
                raise ValueError(f"El destino {destination_id} no existe o está inactivo.")
        try:
            start = date.fromisoformat(str(departure_date))
            end = date.fromisoformat(str(return_date))
            total_cost = float(total_cost)
            capacity = int(capacity)
        except (TypeError, ValueError):
            raise ValueError("Revise las fechas, el costo y la capacidad ingresados.")
        if end < start:
            raise ValueError("La fecha de regreso no puede ser anterior a la salida.")
        if start < date.today():
            raise ValueError("La salida debe programarse para hoy o una fecha futura.")
        if total_cost <= 0:
            raise ValueError("El costo por pasajero debe ser mayor que cero.")
        if capacity <= 0:
            raise ValueError("La capacidad debe ser mayor que cero.")
        return self.package_dao.crear_completo(
            name, description, start.isoformat(), end.isoformat(), total_cost, capacity, ids
        )
