"""DAO de acceso a destinos turísticos."""
from .base_dao import BaseDAO


class DestinationDAO(BaseDAO):
    TABLE = "DESTINATIONS"
    COLUMNS = ('id', 'name', 'country', 'city', 'description', 'base_cost', 'is_active')

    def crear(self, name, country, city, description, base_cost):
        return self.ejecutar(
            "INSERT INTO DESTINATIONS (name,country,city,description,base_cost,is_active) "
            "VALUES (?,?,?,?,?,1)", (name, country, city, description, base_cost)
        )[0]

    def actualizar(self, destination_id, name, country, city, description, base_cost):
        return self.ejecutar(
            "UPDATE DESTINATIONS SET name=?,country=?,city=?,description=?,base_cost=? WHERE id=?",
            (name, country, city, description, base_cost, destination_id),
        )[1]

    def desactivar(self, destination_id):
        return self.ejecutar("UPDATE DESTINATIONS SET is_active=0 WHERE id=?", (destination_id,))[1]

    def activos(self):
        return self.consultar("SELECT * FROM DESTINATIONS WHERE is_active=1 ORDER BY name")

    def buscar(self, destination_id):
        return self.consultar_uno("SELECT * FROM DESTINATIONS WHERE id=? AND is_active=1", (destination_id,))
