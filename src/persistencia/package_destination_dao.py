
from .base_dao import BaseDAO


class PackageDestinationDAO(BaseDAO):
    TABLE = "PACKAGE_DESTINATIONS"
    COLUMNS = ('package_id', 'destination_id', 'display_order')

    def get_package_destinations(self, package_id):
        return self.query(
            "SELECT d.* FROM DESTINATIONS d JOIN PACKAGE_DESTINATIONS pd "
            "ON d.id=pd.destination_id WHERE pd.package_id=? ORDER BY pd.display_order",
            (package_id,),
        )
