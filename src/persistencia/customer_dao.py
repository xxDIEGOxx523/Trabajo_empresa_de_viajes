"""DAO de cuentas de cliente y administración."""
from .base_dao import BaseDAO


class CustomerDAO(BaseDAO):
    TABLE = "CUSTOMERS"
    COLUMNS = ('id', 'full_name', 'email', 'phone', 'password_hash', 'created_at', 'is_active', 'role')

    def buscar_por_correo(self, email):
        return self.consultar_uno(
            "SELECT * FROM CUSTOMERS WHERE LOWER(email)=LOWER(?) AND is_active=1", (email,)
        )

    def crear_usuario(self, full_name, email, phone, password_hash, role="customer"):
        return self.ejecutar(
            "INSERT INTO CUSTOMERS (full_name,email,phone,password_hash,role,is_active) "
            "VALUES (?,?,?,?,?,1)",
            (full_name, email, phone, password_hash, role),
        )[0]
