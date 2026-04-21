import uuid
import os
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from app.config import settings
from app.infrastructure.cache.redis_client import redis_pool
import hashlib

_private_key: str | None = None
_public_key: str | None = None


def _load_keys():
    global _private_key, _public_key
    if _private_key is not None:
        return

    # Prefer env vars (production on Render/Railway)
    if settings.jwt_private_key:
        _private_key = settings.jwt_private_key.replace("\\n", "\n")
        _public_key = settings.jwt_public_key.replace("\\n", "\n")
        return

    # Fall back to file paths (local Docker dev)
    if os.path.exists(settings.jwt_private_key_path):
        with open(settings.jwt_private_key_path, "r") as f:
            _private_key = f.read()
        with open(settings.jwt_public_key_path, "r") as f:
            _public_key = f.read()
        return

    # Auto-generate for development
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    _private_key = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.TraditionalOpenSSL,
        serialization.NoEncryption(),
    ).decode()
    _public_key = key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()


def create_access_token(user_id: str, email: str) -> str:
    _load_keys()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "email": email,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_access_token_expire_minutes),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, _private_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: str) -> str:
    _load_keys()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=settings.jwt_refresh_token_expire_days),
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, _private_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> dict | None:
    _load_keys()
    try:
        return jwt.decode(token, _public_key, algorithms=[settings.jwt_algorithm])
    except JWTError:
        return None


async def is_token_denied(token: str) -> bool:
    token_hash = hashlib.sha256(token.encode()).hexdigest()[:32]
    return await redis_pool.exists(f"denied:{token_hash}") > 0


async def deny_token(token: str, ttl: int | None = None) -> None:
    token_hash = hashlib.sha256(token.encode()).hexdigest()[:32]
    if ttl is None:
        ttl = settings.jwt_refresh_token_expire_days * 86400
    await redis_pool.set(f"denied:{token_hash}", "1", ex=ttl)
