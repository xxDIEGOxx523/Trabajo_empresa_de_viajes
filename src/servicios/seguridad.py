
import hashlib
import hmac
import secrets

ITERACIONES = 310_000


def hash_password(password: str) -> str:
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERACIONES)
    return f"pbkdf2_sha256${ITERACIONES}${salt.hex()}${digest.hex()}"


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, iterations, salt_hex, digest_hex = password_hash.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError, AttributeError):
        return False


def require_role(user, role):
    if not user:
        raise PermissionError("Debe iniciar sesión para realizar esta acción.")
    if user.get("role") != role:
        raise PermissionError("No tiene permisos para realizar esta acción.")


def require_authenticated(user):
    if not user or user.get("role") not in {"admin", "customer"}:
        raise PermissionError("Debe iniciar sesión para realizar esta acción.")
