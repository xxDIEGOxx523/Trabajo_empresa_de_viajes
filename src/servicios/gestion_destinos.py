"""Casos de uso administrativos para destinos."""
from .seguridad import exigir_rol, exigir_autenticado


class GestionDestinos:
    def __init__(self, destination_dao):
        self.destination_dao = destination_dao

    def listar_destinos(self, usuario=None):
        exigir_autenticado(usuario)
        return self.destination_dao.activos()

    def crear_destino(self, usuario, name, country, city, description, base_cost):
        exigir_rol(usuario, "admin")
        if not all(str(v).strip() for v in (name, country, city)):
            raise ValueError("Nombre, país y ciudad son obligatorios.")
        try:
            base_cost = float(base_cost)
        except (TypeError, ValueError):
            raise ValueError("El costo debe ser un número válido.")
        if base_cost < 0:
            raise ValueError("El costo no puede ser negativo.")
        return self.destination_dao.crear(name.strip(), country.strip(), city.strip(), (description or "").strip(), base_cost)

    def actualizar_destino(self, usuario, destination_id, name, country, city, description, base_cost):
        exigir_rol(usuario, "admin")
        if not self.destination_dao.buscar(destination_id):
            raise ValueError("No existe un destino activo con ese identificador.")
        if not all(str(v).strip() for v in (name, country, city)):
            raise ValueError("Nombre, país y ciudad son obligatorios.")
        if float(base_cost) < 0:
            raise ValueError("El costo no puede ser negativo.")
        self.destination_dao.actualizar(destination_id, name.strip(), country.strip(), city.strip(), description, float(base_cost))

    def eliminar_destino(self, usuario, destination_id):
        exigir_rol(usuario, "admin")
        if not self.destination_dao.buscar(destination_id):
            raise ValueError("No existe un destino activo con ese identificador.")
        self.destination_dao.desactivar(destination_id)
