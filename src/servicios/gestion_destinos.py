
from .seguridad import require_role, require_authenticated


class DestinationService:
    def __init__(self, destination_dao):
        self.destination_dao = destination_dao

    def list_destinations(self, user=None):
        require_authenticated(user)
        return self.destination_dao.get_active()

    def create_destination(self, user, name, country, city, description, base_cost):
        require_role(user, "admin")
        if not all(str(v).strip() for v in (name, country, city)):
            raise ValueError("Nombre, país y ciudad son obligatorios.")
        try:
            base_cost = float(base_cost)
        except (TypeError, ValueError):
            raise ValueError("El costo debe ser un número válido.")
        if base_cost < 0:
            raise ValueError("El costo no puede ser negativo.")
        return self.destination_dao.create(name.strip(), country.strip(), city.strip(), (description or "").strip(), base_cost)

    def update_destination(self, user, destination_id, name, country, city, description, base_cost):
        require_role(user, "admin")
        if not self.destination_dao.find_by_id(destination_id):
            raise ValueError("No existe un destino activo con ese identificador.")
        if not all(str(v).strip() for v in (name, country, city)):
            raise ValueError("Nombre, país y ciudad son obligatorios.")
        if float(base_cost) < 0:
            raise ValueError("El costo no puede ser negativo.")
        self.destination_dao.update(destination_id, name.strip(), country.strip(), city.strip(), description, float(base_cost))

    def delete_destination(self, user, destination_id):
        require_role(user, "admin")
        if not self.destination_dao.find_by_id(destination_id):
            raise ValueError("No existe un destino activo con ese identificador.")
        self.destination_dao.deactivate(destination_id)
