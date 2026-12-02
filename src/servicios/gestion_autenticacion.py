"""Registro, inicio de sesión y permisos de los usuarios."""
from .seguridad import generar_hash, verificar_password


class GestionAutenticacion:
    def __init__(self, customer_dao):
        self.customer_dao = customer_dao

    def registrar_cliente(self, full_name, email, phone, password):
        full_name = (full_name or "").strip()
        email = (email or "").strip().lower()
        phone = (phone or "").strip()
        if len(full_name) < 3:
            raise ValueError("Ingrese un nombre de al menos 3 caracteres.")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Ingrese un correo electrónico válido.")
        if self.customer_dao.buscar_por_correo(email):
            raise ValueError("Ya existe una cuenta registrada con ese correo.")
        password_hash = generar_hash(password)
        user_id = self.customer_dao.crear_usuario(full_name, email, phone, password_hash, "customer")
        return self.customer_dao.consultar_uno(
            "SELECT id,full_name,email,phone,role FROM CUSTOMERS WHERE id=?", (user_id,)
        )

    def iniciar_sesion(self, email, password):
        usuario = self.customer_dao.buscar_por_correo((email or "").strip().lower())
        if not usuario or not verificar_password(password or "", usuario["password_hash"]):
            raise ValueError("Correo o contraseña incorrectos.")
        return {k: usuario[k] for k in ("id", "full_name", "email", "phone", "role")}
