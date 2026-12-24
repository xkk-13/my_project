from datetime import datetime, timedelta, timezone
import jwt
from app.config import settings


def create_jwt_token(user_id:int) -> str:
    """创建JWT token"""
    expire = datetime.now(timezone.utc) + timedelta(hours=settings.JWT_EXPIRE_HOURS)
    payload = {
        'exp': expire,
        'sub':str(user_id)
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_jwt_token(token:str) -> dict:
    """"解析JWT token"""
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
