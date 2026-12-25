import base64
import os
from cryptography.fernet import Fernet


def load_or_create_key(env_var: str = "DB_GATEWAY_KEY") -> bytes:
    key = os.environ.get(env_var)
    if key:
        return key.encode()
    # generate and keep in memory (for dev only)
    new_key = Fernet.generate_key()
    os.environ[env_var] = new_key.decode()
    return new_key


def get_fernet():
    return Fernet(load_or_create_key())


def encrypt_secret(secret: str) -> str:
    f = get_fernet()
    return f.encrypt(secret.encode()).decode()


def decrypt_secret(token: str) -> str:
    f = get_fernet()
    return f.decrypt(token.encode()).decode()
