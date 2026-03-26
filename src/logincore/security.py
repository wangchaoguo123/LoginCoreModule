import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
from typing import Dict, Any
from logincore.config import get_settings

settings = get_settings()

def hash_password(password: str) -> str:
    """
    使用 bcrypt 加密密码
    
    Args:
        password: 明文密码
        
    Returns:
        str: 加密后的密码（包含 salt）
    """
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    """
    验证密码
    
    Args:
        password: 明文密码
        hashed_password: 加密后的密码
        
    Returns:
        bool: 密码匹配返回 True，否则返回 False
    """
    return bcrypt.checkpw(
        password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

def create_access_token(user_id: int) -> str:
    """
    创建访问令牌（Access Token）
    
    Args:
        user_id: 用户 ID
        
    Returns:
        str: JWT access token
    """
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "user_id": user_id,
        "exp": expire,
        "type": "access"
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)

def decode_access_token(token: str) -> Dict[str, Any]:
    """
    解码并验证 access token
    
    Args:
        token: JWT token 字符串
        
    Returns:
        Dict[str, Any]: token payload
        
    Raises:
        ValueError: token 无效或已过期
    """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.InvalidTokenError as e:
        raise ValueError(f"Invalid token: {str(e)}")
    
    if payload.get("type") != "access":
        raise ValueError("Invalid token type")
    return payload

def create_refresh_token(user_id: int) -> str:
    """
    创建刷新令牌（Refresh Token）
    
    Args:
        user_id: 用户 ID
        
    Returns:
        str: JWT refresh token
    """
    expire = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
    payload = {
        "user_id": user_id,
        "exp": expire,
        "type": "refresh"
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)

def verify_refresh_token(token: str) -> bool:
    """
    验证刷新令牌
    
    Args:
        token: JWT token 字符串
        
    Returns:
        bool: token 有效返回 True，否则返回 False
    """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        return payload.get("type") == "refresh"
    except jwt.PyJWTError:
        return False
