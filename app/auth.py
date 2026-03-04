import os
import hashlib
import hmac
import logging
from .db import get_conn

log = logging.getLogger("auth")

def hash_password(password: str, salt: bytes) -> bytes:
    # PBKDF2 is a standard safe choice and built-in
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 150_000)

def create_user(username: str, password: str) -> bool:
    salt = os.urandom(16)
    pw_hash = hash_password(password, salt)
    try:
        with get_conn() as conn:
            conn.execute(
                "INSERT INTO users(username, password_hash, salt) VALUES(?,?,?)",
                (username, pw_hash, salt)
            )
            conn.commit()
        log.info(f"Created user: {username}")
        return True
    except Exception as e:
        log.warning(f"Create user failed for {username}: {e}")
        return False

def verify_user(username: str, password: str):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, password_hash, salt FROM users WHERE username=?",
            (username,)
        ).fetchone()

    if not row:
        log.info(f"Login failed (no user): {username}")
        return None

    expected = row["password_hash"]
    salt = row["salt"]
    candidate = hash_password(password, salt)

    if hmac.compare_digest(expected, candidate):
        log.info(f"Login OK: {username}")
        return row["id"]
    else:
        log.info(f"Login failed (bad pw): {username}")
        return None