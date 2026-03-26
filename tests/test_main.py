import pytest
from fastapi.testclient import TestClient
from api.main import app


def test_root_endpoint():
    """测试根端点"""
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["version"] == "1.0.0"


def test_health_check():
    """测试健康检查端点"""
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "login-core"


def test_api_docs_available():
    """测试API文档可用"""
    client = TestClient(app)
    response = client.get("/docs")
    assert response.status_code == 200


def test_auth_routes_registered():
    """测试认证路由已注册"""
    client = TestClient(app)
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/v1/auth/register" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/auth/logout" in paths


def test_users_routes_registered():
    """测试用户路由已注册"""
    client = TestClient(app)
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/v1/users/me" in paths
    assert "/api/v1/users/password/reset/request" in paths
