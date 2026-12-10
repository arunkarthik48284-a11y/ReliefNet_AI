# JWT helpers and RBAC stubs
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt

from core.config import settings

def create_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except Exception:
        return None

# RBAC dependency stub
def require_role(role: str):
    def dependency(token_data: Optional[dict] = None):
        return token_data
    return dependency
