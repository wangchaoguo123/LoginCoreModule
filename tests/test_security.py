import pytest
from logincore.security import (
    hash_password, verify_password,
    create_access_token, decode_access_token,
    create_refresh_token, verify_refresh_token
)
from logincore.config import get_settings
import time
import jwt


def test_password_hashing():
    """测试密码加密"""
    password = "Test@123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong", hashed) is False


def test_jwt_tokens():
    """测试 JWT token 创建和验证"""
    user_id = 1
    access_token = create_access_token(user_id)
    
    decoded = decode_access_token(access_token)
    assert decoded["user_id"] == user_id
    
    refresh_token = create_refresh_token(user_id)
    assert verify_refresh_token(refresh_token) is True


def test_expired_token():
    """测试过期 token"""
    user_id = 1
    settings = get_settings()
    
    expire = time.time() - 1  # 已过期
    payload = {
        "user_id": user_id,
        "exp": expire,
        "type": "access"
    }
    
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
    
    with pytest.raises(ValueError) as exc_info:
        decode_access_token(token)
    assert "expired" in str(exc_info.value).lower()


def test_invalid_token_type():
    """测试错误的 token 类型"""
    user_id = 1
    settings = get_settings()
    
    payload = {
        "user_id": user_id,
        "exp": time.time() + 300,
        "type": "wrong_type"
    }
    
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
    
    with pytest.raises(ValueError) as exc_info:
        decode_access_token(token)
    assert "Invalid token type" in str(exc_info.value)


def test_password_strength():
    """测试密码强度验证"""
    from logincore.schemas import UserCreate, PasswordReset
    
    with pytest.raises(ValueError, match=r".*大写字母.*"):
        UserCreate(username="test", email="test@example.com", password="lowercase123")
    
    with pytest.raises(ValueError, match=r".*小写字母.*"):
        UserCreate(username="test", email="test@example.com", password="LOWERCASE123")
    
    with pytest.raises(ValueError, match=r".*数字.*"):
        UserCreate(username="test", email="test@example.com", password="NoDigits!")
    
    with pytest.raises(ValueError, match=r".*特殊字符.*"):
        UserCreate(username="test", email="test@example.com", password="NoSpecials!")
    
    with pytest.raises(ValueError, match=r".*至少8位.*"):
        UserCreate(username="test", email="test@example.com", password="Short7!")
    
    valid = UserCreate(username="test", email="test@example.com", password="Test@123!")
    assert valid.username == "test"