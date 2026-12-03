
from .seguridad import hash_password, verify_password


class AuthenticationService:
    def __init__(self, customer_dao):
        self.customer_dao = customer_dao

    def register_customer(self, full_name, email, phone, password):
        full_name = (full_name or "").strip()
        email = (email or "").strip().lower()
        phone = (phone or "").strip()
        if len(full_name) < 3:
            raise ValueError("Ingrese un nombre de al menos 3 caracteres.")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Ingrese un correo electrónico válido.")
        if self.customer_dao.find_by_email(email):
            raise ValueError("Ya existe una cuenta registrada con ese correo.")
        password_hash = hash_password(password)
        user_id = self.customer_dao.create_user(full_name, email, phone, password_hash, "customer")
        return self.customer_dao.query_one(
            "SELECT id,full_name,email,phone,role FROM CUSTOMERS WHERE id=?", (user_id,)
        )

    def login(self, email, password):
        user = self.customer_dao.find_by_email((email or "").strip().lower())
        if not user or not verify_password(password or "", user["password_hash"]):
            raise ValueError("Correo o contraseña incorrectos.")
        return {k: user[k] for k in ("id", "full_name", "email", "phone", "role")}
