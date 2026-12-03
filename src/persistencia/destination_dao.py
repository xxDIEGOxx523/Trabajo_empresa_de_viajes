
from .base_dao import BaseDAO


class DestinationDAO(BaseDAO):
    TABLE = "DESTINATIONS"
    COLUMNS = ('id', 'name', 'country', 'city', 'description', 'base_cost', 'is_active')

    def create(self, name, country, city, description, base_cost):
        return self.execute_query(
            "INSERT INTO DESTINATIONS (name,country,city,description,base_cost,is_active) "
            "VALUES (?,?,?,?,?,1)", (name, country, city, description, base_cost)
        )[0]

    def update(self, destination_id, name, country, city, description, base_cost):
        return self.execute_query(
            "UPDATE DESTINATIONS SET name=?,country=?,city=?,description=?,base_cost=? WHERE id=?",
            (name, country, city, description, base_cost, destination_id),
        )[1]

    def deactivate(self, destination_id):
        return self.execute_query("UPDATE DESTINATIONS SET is_active=0 WHERE id=?", (destination_id,))[1]

    def get_active(self):
        return self.query("SELECT * FROM DESTINATIONS WHERE is_active=1 ORDER BY name")

    def find_by_id(self, destination_id):
        return self.query_one("SELECT * FROM DESTINATIONS WHERE id=? AND is_active=1", (destination_id,))
