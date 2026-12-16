import os
import hashlib
import secrets
from abc import ABC, abstractmethod
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash


# ===== GoF Singleton Pattern: Database Connection Manager =====
class MySQLConnection:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get_connection(self):
        return mysql.connector.connect(
            host=os.environ.get("MYSQL_HOST", "localhost"),
            user=os.environ.get("MYSQL_USER", "root"),
            password=os.environ.get("MYSQL_PASSWORD", "password123"),
            database=os.environ.get("MYSQL_DATABASE", "gym_portal_db"),
        )


# ===== GoF Strategy Pattern: Password Hashing Interface & Concrete Strategies =====
class PasswordHashStrategy(ABC):
    @abstractmethod
    def hash_password(self, plain_password: str) -> str:
        pass

    @abstractmethod
    def verify_password(self, plain_password: str, stored_hash: str) -> bool:
        pass


class BcryptStrategy(PasswordHashStrategy):
    """Primary salted adaptive hashing strategy (supports existing Werkzeug hashes)."""
    def hash_password(self, plain_password: str) -> str:
        return generate_password_hash(plain_password)

    def verify_password(self, plain_password: str, stored_hash: str) -> bool:
        return check_password_hash(stored_hash, plain_password)


class SHA256Strategy(PasswordHashStrategy):
    """Salted SHA-256 strategy (algorithm$salt$digest)."""
    def hash_password(self, plain_password: str) -> str:
        salt = secrets.token_hex(16)
        digest = hashlib.sha256((salt + plain_password).encode("utf-8")).hexdigest()
        return f"sha256${salt}${digest}"

    def verify_password(self, plain_password: str, stored_hash: str) -> bool:
        parts = stored_hash.split("$")
        if len(parts) != 3 or parts[0] != "sha256":
            return False
        _, salt, expected_digest = parts
        actual_digest = hashlib.sha256((salt + plain_password).encode("utf-8")).hexdigest()
        return secrets.compare_digest(actual_digest, expected_digest)


class SHA512Strategy(PasswordHashStrategy):
    """Salted SHA-512 strategy (algorithm$salt$digest)."""
    def hash_password(self, plain_password: str) -> str:
        salt = secrets.token_hex(16)
        digest = hashlib.sha512((salt + plain_password).encode("utf-8")).hexdigest()
        return f"sha512${salt}${digest}"

    def verify_password(self, plain_password: str, stored_hash: str) -> bool:
        parts = stored_hash.split("$")
        if len(parts) != 3 or parts[0] != "sha512":
            return False
        _, salt, expected_digest = parts
        actual_digest = hashlib.sha512((salt + plain_password).encode("utf-8")).hexdigest()
        return secrets.compare_digest(actual_digest, expected_digest)


# ===== Context / Authentication Service =====
class AuthService:
    def __init__(self, strategy: PasswordHashStrategy = None):
        self._strategy = strategy or BcryptStrategy()

    def set_strategy(self, strategy: PasswordHashStrategy):
        self._strategy = strategy

    def hash_password(self, plain_password: str) -> str:
        return self._strategy.hash_password(plain_password)

    def verify_password(self, plain_password: str, stored_hash: str) -> bool:
        return self._strategy.verify_password(plain_password, stored_hash)
