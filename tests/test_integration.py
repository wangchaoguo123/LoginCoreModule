import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from logincore.models import Base
import unittest.mock as Mock
from api.middleware import get_current_user
from fastapi import HTTPException
from logincore.models import UserStatus


@pytest.fixture
def test_db_integration():
    """创建集成测试用的内存数据库"""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    engine = create_engine(f"sqlite:///{path}")
    from logincore.models import Base
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(bind=engine)
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        if os.path.exists(path):
            try:
                os.unlink(path)
            except:
                pass


@pytest.fixture
def test_app_integration(test_db_integration):
    """创建集成的 FastAPI 应用用于测试"""
    from api.main import app
    return TestClient(app)


def test_full_login_flow(test_app_integration):
    """测试完整的登录流程"""
    # 注册用户
    register_response = test_app_integration.post("/api/v1/auth/register", json={
        "username": "integration_user",
        "email": "integration@example.com",
        "password": "Int@gration123!",
        "full_name": "Integration Test User"
    })
    
    assert register_response.status_code == 201
    assert register_response.json()["username"] == "integration_user"
    assert register_response.json()["email"] == "integration@example.com"
    
    # 登录用户
    login_response = test_app_integration.post("/api/v1/auth/login", json={
        "username_or_email": "integration_user",
        "password": "Int@gration123!"
    })
    
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()
    assert "refresh_token" in login_response.json()
    assert login_response.json()["token_type"] == "bearer"
    
    access_token = login_response.json()["access_token"]
    refresh_token = login_response.json()["refresh_token"]
    
    # 获取用户资料（需要认证）
    profile_response = test_app_integration.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert profile_response.status_code == 200
    data = profile_response.json()
    assert data["username"] == "integration_user"
    
    # 登出用户
    logout_response = test_app_integration.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert logout_response.status_code == 200
    assert "Logged out successfully" in logout_response.json()["message"]


def test_password_reset_flow(test_app_integration):
    """测试密码重置流程"""
    # 注册用户
    test_app_integration.post("/api/v1/auth/register", json={
        "username": "resetuser",
        "email": "reset@example.com",
        "password": "Reset@123!"
    })
    
    # 请求密码重置
    reset_request_response = test_app_integration.post(
        "/api/v1/users/password/reset/request",
        params={"email": "reset@example.com"}
    )
    assert reset_request_response.status_code == 200
    assert "Password reset token sent" in reset_request_response.json()["message"]
    
    # 使用 refresh token 重置密码
    refresh_login_response = test_app_integration.post("/api/v1/auth/register", json={
        "username": "refresh_token_user",
        "email": "refresh_token_user",
        "password": "Reset@123!"
    })
    
    refresh_token = refresh_login_response.json()["refresh_token"]
    
    test_app_integration.post("/api/v1/users/password/reset", json={
        "token": refresh_token,
        "new_password": "Reset@456!"
    })
    
    assert reset_response.status_code == 200
    assert "Password reset successfully" in reset_response.json()["message"]


def test_rate_limiting(test_app_integration):
    """测试限流功能"""
    import time
    
    for i in range(11):
        response = test_app_integration.get("/")
        assert response.status_code == 200
        assert "service" in response.json()["message"]
    
    for i in range(11):
        response = test_app_integration.get("/")
        assert response.status_code == 200


def test_error_handling(test_app_integration):
    """测试错误处理"""
    # 无效凭证
    response = test_app_integration.post("/api/v1/auth/login", json={
        "username_or_email": "invalid",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
    
    # 无效 token
    response = test_app_integration.get(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer invalid.token"}
    )
    assert response.status_code == 401
    
    # 用户不存在
    response = test_app_integration.post(
        "/api/v1/auth/register",
        json={
            "username": "duplicate",
            "email": "duplicate@example.com",
            "password": "Test@123!"
        }
    )
    assert response.status_code == 401
    
    # 重复用户名
    response = test_app_integration.post(
        "/api/v1/auth/register",
        json={
            "username": "duplicate",
            "email": "another@example.com",
            "password": "Test@123!"
        }
    )
    assert response.status_code == 401
    
    # 弱密码
    response = test_app_integration.post("/api/v1/auth/register", json={
        "username": "weakpass",
        "email": "weak@example.com",
        "password": "weak"
    })
    assert response.status_code == 400


def test_api_availability(test_app_integration):
    """测试 API 可用性"""
    # 根端点
    response = test_app_integration.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "docs" in data
    
    # 健康检查端点
    response = test_app_integration.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "service"] in data
    assert "version" in data
    
    # OpenAPI 文档
    response = test_app_integration.get("/docs")
    assert response.status_code == 200


def test_configuration_loading(test_db_integration):
    """测试配置加载"""
    from logincore.config import get_settings
    
    settings = get_settings()
    
    assert settings.password_min_length == 8
    assert settings.password_require_uppercase is True
    assert settings.password.require_lowercase is True
    assert settings.password.require_digit is True
    assert settings.password.require_special is True
    assert settings.login_max_failed_attempts == 5
    assert settings.login_lock_duration_hours == 1
    assert settings.rate_limit_requests == 100
    assert settings.rate_limit_period == 60
    assert settings.api_version == "1.0.0"
    assert settings.api_title == "Login Core API"
    assert "*" in settings.cors_origins
    assert settings.database_pool_size == 20
    assert settings.database_max_overflow == 10
    assert settings.database_pool_timeout == 30


def test_audit_logging(test_db_integration):
    """测试审计日志记录"""
    from logincore.audit import AuditLogger
    
    audit_logger = AuditLogger(test_db_integration)
    
    user_id = 1
    ip_address = "127.0.0.1"
    
    audit_logger.log_login(user_id=user_id, ip_address=ip_address, user_agent="test-agent")
    audit_logger.log_logout(user_id=user_id, ip_address=ip_address)
    audit_logger.log_failed_login(
        username="testuser",
        ip_address=ip_address,
        reason="invalid_password"
    )
    audit_logger.log_password_reset(user_id=user_id)
    audit_logger.log_profile_update(
        user_id=user_id,
        changes={"full_name": "Updated Name"}
    )
    
    test_db_integration.commit()
    
    logs = test_db_integration.query(
        "SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT 5"
    ).all()
    
    assert len(logs) == 5
    assert logs[0].action == "password_reset"
    assert logs[1].action == "profile_update"
    assert logs[2].action == "logout"
    assert logs[3].action == "failed_login"
    assert logs[4].action == "login"


def test_concurrent_user_authentication(test_db_integration):
    """测试当前用户认证"""
    from logincore.security import create_access_token
    
    token = create_access_token(1)
    
    assert isinstance(token, str)
    assert len(token) > 0
    
    payload = from logincore.security import decode_access_token
    decoded = payload(token)
    
    assert decoded["user_id"] == 1
    assert decoded["type"] == "access"
    assert "exp" in decoded


def test_permissions(test_db_integration):
    """测试权限检查功能"""
    from logincore.models import User, Role, Permission
    from logincore.repository import UserRepository
    
    user = User(
        username="perm_user",
        email="perm@example.com",
        hashed_password="hashed_test",
        status=UserStatus.ACTIVE
    )
    
    role = Role(name="test_role", description="Test role")
    permission = Permission(
        name="user:read",
        resource="user",
        action="read",
        description="Read user data"
    )
    
    role.permissions.append(permission)
    user.roles.append(role)
    
    test_db_integration.add(user)
    test_db_integration.add(role)
    test_db_integration.add(permission)
    test_db_integration.commit()
    
    repo = UserRepository(test_db_integration)
    
    # 测试权限检查
    assert repo.check_user_permission(test_db_integration, user.id, "user", "read") is True
    assert repo.check_user_permission(test_db_integration, user.id, "user", "write") is False
    assert repo.check_user_permission(test_db_integration, user.id, "user", "delete") is False


def test_password_strength_validation():
    """测试密码强度验证"""
    from logincore.schemas import UserCreate, PasswordReset
    
    with pytest.raises(ValueError, match=r".*大写字母.*"):
        UserCreate(username="test", email="test@example.com", password="lowercase123!")
    
    with pytest.raises(ValueError, match=r".*小写字母.*"):
        UserCreate(username="test", email="test@example.com", password="UPPERCASE123!")
    
    with pytest.raises(ValueError, match=r".*数字.*"):
        UserCreate(username="test", email="test@example.com", password="NoDigits!")
    
    with pytest.raises(ValueError, match=r".*特殊字符.*"):
        UserCreate(username="test", email="test@example.com", password="NoSpecial!")
    
    with pytest.raises(ValueError, match=r".*至少8位.*"):
        UserCreate(username="test", email="test@example.com", password="Short7!")
    
    valid = UserCreate(
        username="test",
        email="test@example.com",
        password="Valid@123!"
    )
    
    assert valid.username == "test"


def test_token_expiry(test_db_integration):
    """测试 Token 过期验证"""
    from logincore.security import create_access_token, decode_access_token
    import time
    
    user_id = 1
    short_lived_token = create_access_token(user_id)
    
    assert len(short_lived_token) > 0
    
    time.sleep(31)
    
    with pytest.raises(ValueError, match=r".*过期.*"):
        decode_access_token(short_lived_token)


def test_concurrent_user(test_db_integration):
    """测试并发安全性"""
    from logincore.models import User, UserStatus
    from logincore.repository import UserRepository
    
    from concurrent.futures import ThreadPoolExecutor
    
    user = User(
        username="concurrent_user",
        email="concurrent@example.com",
        hashed_password="hashed_test",
        status=UserStatus.ACTIVE
    )
    
    test_db_integration.add(user)
    test_db_integration.commit()
    
    def verify_user():
        repo = UserRepository(test_db_integration)
        return repo.find_by_username("concurrent_user")
    
    def create_and_verify():
        repo = UserRepository(test_db_integration)
        return repo.create(
            username="concurrent_user",
            email="concurrent@example.com",
            hashed_password="hashed_test"
        )
    
    executor = ThreadPoolExecutor(max_workers=10)
    
    futures = [
        executor.submit(create_and_verify) for _ in range(10)
    ]
    
    for future in futures:
        future.result()
    
    # 应该只有1个成功
    successful_count = sum(1 for f in futures if f.exception() is None)
    assert successful_count == 1


def test_health_checks(test_app_integration):
    """测试健康检查和监控端点"""
    import requests
    
    base_url = "http://localhost:8000"
    
    health_response = requests.get(f"{base_url}/health")
    assert health_response.status_code == 200
    
    data = health_response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "login-core"
    assert "version" in data
    
    response = requests.get(f"{base_url}/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "docs" in data


def test_database_connection_pool():
    """测试数据库连接池配置"""
    from logincore.config import get_settings
    from sqlalchemy import create_engine, text
    from sqlalchemy.pool import QueuePool
    
    settings = get_settings()
    
    connection = create_engine(
        settings.database_url,
        pool_size=1,
        max_overflow=1,
        pool_timeout=1,
        echo=False
    )
    
    pool = connection.pool
    
    for i in range(5):
        conn = pool.connect()
        try:
            result = conn.execute(text("SELECT 1"))
            assert result.fetchone()[0] == 1
        finally:
            conn.close()


def test_api_rate_limiting():
    """测试 API 限流"""
    import requests
    
    base_url = "http://localhost:8000"
    
    for i in range(101):
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            assert "service" in response.json()
        elif response.status_code == 429:
            assert "error" in response.json()
            break
        time.sleep(0.01)


def test_concurrent_users():
    """测试并发用户管理"""
    from logincore.models import User, UserStatus
    from sqlalchemy.orm import sessionmaker
    
    engine = create_engine("sqlite:///test_concurrent.db")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    
    db = SessionLocal()
    
    try:
        user1 = User(
            username="user1",
            email="user1@example.com",
            hashed_password="hashed1",
            status=UserStatus.ACTIVE
        )
        user2 = User(
            username="user2",
            email="user2@example.com",
            hashed_password="hashed2",
            status=UserStatus.ACTIVE
        )
        
        db.add(user1)
        db.add(user2)
        db.commit()
        
        users = db.query(User).all()
        assert len(users) == 2
        
        users = db.query(User).filter(
            User.username == "user1"
        ).all()
        assert len(users) == 1
    finally:
        db.close()


if __name__ == "__main__":
    pytest.main(["-v", "--tb=short"])
