"""Hash y verificación de contraseñas con PBKDF2-HMAC-SHA256."""
import hashlib
import hmac
import secrets

ITERACIONES = 310_000


def generar_hash(password: str) -> str:
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERACIONES)
    return f"pbkdf2_sha256${ITERACIONES}${salt.hex()}${digest.hex()}"


def verificar_password(password: str, password_hash: str) -> bool:
    try:
        algoritmo, iteraciones, salt_hex, digest_hex = password_hash.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iteraciones)
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError, AttributeError):
        return False


def exigir_rol(usuario, rol):
    if not usuario:
        raise PermissionError("Debe iniciar sesión para realizar esta acción.")
    if usuario.get("role") != rol:
        raise PermissionError("No tiene permisos para realizar esta acción.")


def exigir_autenticado(usuario):
    if not usuario or usuario.get("role") not in {"admin", "customer"}:
        raise PermissionError("Debe iniciar sesión para realizar esta acción.")
