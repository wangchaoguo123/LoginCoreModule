import pytest
import tempfile
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from logincore.models import Base
from fastapi import FastAPI
from logincore.config import get_settings


@pytest.fixture
def test_db_file():
    db_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    db_file.close()
    yield db_file.name
    try:
        os.unlink(db_file.name)
    except:
        pass


@pytest.fixture
def test_app(test_db_file):
    app = FastAPI()
    
    engine = create_engine(f"sqlite:///{test_db_file}")
    Base.metadata.create_all(bind=engine)
    
    from api.routes.auth import router as auth_router
    from api.routes.users import router as users_router
    import api.routes.auth as auth_module
    import api.routes.users as users_module
    
    auth_module.engine = engine
    auth_module.SessionLocal = sessionmaker(bind=engine)
    users_module.SessionLocal = sessionmaker(bind=engine)
    
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(users_router, prefix="/api/v1")
    return app


@pytest.fixture
def client(test_app):
    return TestClient(test_app)


def test_register_user(client):
    """测试用户注册"""
    response = client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test@123",
        "full_name": "Test User"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"


def test_register_duplicate_user(client):
    """测试注册重复用户"""
    client.post("/api/v1/auth/register", json={
        "username": "duplicate",
        "email": "duplicate@example.com",
        "password": "Test@123"
    })
    
    response = client.post("/api/v1/auth/register", json={
        "username": "duplicate",
        "email": "another@example.com",
        "password": "Test@123"
    })
    assert response.status_code == 401


def test_login_success(client):
    """测试成功登录"""
    client.post("/api/v1/auth/register", json={
        "username": "loginuser",
        "email": "login@example.com",
        "password": "Login@123"
    })
    
    response = client.post("/api/v1/auth/login", json={
        "username_or_email": "loginuser",
        "password": "Login@123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_with_email(client):
    """测试使用邮箱登录"""
    client.post("/api/v1/auth/register", json={
        "username": "emailuser",
        "email": "emaillogin@example.com",
        "password": "Email@123"
    })
    
    response = client.post("/api/v1/auth/login", json={
        "username_or_email": "emaillogin@example.com",
        "password": "Email@123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid_credentials(client):
    """测试无效凭证登录"""
    response = client.post("/api/v1/auth/login", json={
        "username_or_email": "nonexistent",
        "password": "WrongPassword"
    })
    assert response.status_code == 401


def test_get_user_profile(client):
    """测试获取用户资料"""
    client.post("/api/v1/auth/register", json={
        "username": "profileuser",
        "email": "profile@example.com",
        "password": "Profile@123",
        "full_name": "Profile User"
    })
    
    login_response = client.post("/api/v1/auth/login", json={
        "username_or_email": "profileuser",
        "password": "Profile@123"
    })
    token = login_response.json()["access_token"]
    
    profile_response = client.get("/api/v1/users/me", headers={
        "Authorization": f"Bearer {token}"
    })
    assert profile_response.status_code == 200
    data = profile_response.json()
    assert data["username"] == "profileuser"
    assert data["email"] == "profile@example.com"


def test_get_profile_without_auth(client):
    """测试未认证获取资料"""
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401


def test_update_user_profile(client):
    """测试更新用户资料"""
    client.post("/api/v1/auth/register", json={
        "username": "updateuser",
        "email": "update@example.com",
        "password": "Update@123"
    })
    
    login_response = client.post("/api/v1/auth/login", json={
        "username_or_email": "updateuser",
        "password": "Update@123"
    })
    token = login_response.json()["access_token"]
    
    update_response = client.patch("/api/v1/users/me", 
        json={"full_name": "Updated Name"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert update_response.status_code == 200
    assert update_response.json()["full_name"] == "Updated Name"


def test_request_password_reset(client):
    """测试请求密码重置"""
    client.post("/api/v1/auth/register", json={
        "username": "resetuser",
        "email": "reset@example.com",
        "password": "Reset@123"
    })
    
    response = client.post("/api/v1/users/password/reset/request?email=reset@example.com")
    assert response.status_code == 200
    assert "Password reset token sent" in response.json()["message"]


def test_request_password_reset_nonexistent(client):
    """测试请求不存在的用户密码重置"""
    response = client.post("/api/v1/users/password/reset/request?email=nonexistent@example.com")
    assert response.status_code == 200
    assert "User not found" in response.json()["message"]


def test_logout(client):
    """测试登出"""
    client.post("/api/v1/auth/register", json={
        "username": "logoutuser",
        "email": "logout@example.com",
        "password": "Logout@123"
    })
    
    login_response = client.post("/api/v1/auth/login", json={
        "username_or_email": "logoutuser",
        "password": "Logout@123"
    })
    token = login_response.json()["access_token"]
    
    logout_response = client.post("/api/v1/auth/logout", headers={
        "Authorization": f"Bearer {token}"
    })
    assert logout_response.status_code == 200
    assert "Logged out successfully" in logout_response.json()["message"]
