import pytest
from unittest.mock import Mock, patch
from logincore.client import LoginCoreClient


def test_sdk_initialization():
    """测试SDK初始化"""
    client = LoginCoreClient(base_url="http://localhost:8000")
    assert client is not None
    assert client.base_url == "http://localhost:8000"
    assert client.api_version == "v1"


def test_sdk_register():
    """测试SDK注册"""
    with patch('logincore.client.requests.post') as mock_post:
        mock_response = Mock()
        mock_response.json.return_value = {"username": "testuser", "email": "test@example.com"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        client = LoginCoreClient(base_url="http://localhost:8000")
        result = client.register("testuser", "test@example.com", "Test@123", "Test User")
        
        assert result["username"] == "testuser"
        mock_post.assert_called_once()


def test_sdk_login():
    """测试SDK登录"""
    with patch('logincore.client.requests.post') as mock_post:
        mock_response = Mock()
        mock_response.json.return_value = {
            "access_token": "test_token",
            "refresh_token": "refresh_token",
            "token_type": "bearer"
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        client = LoginCoreClient(base_url="http://localhost:8000")
        tokens = client.login("testuser", "Test@123")
        
        assert tokens["access_token"] == "test_token"
        assert client.access_token == "test_token"
        assert client.refresh_token == "refresh_token"


def test_sdk_logout():
    """测试SDK登出"""
    with patch('logincore.client.requests.post') as mock_post:
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        client = LoginCoreClient(base_url="http://localhost:8000")
        client.access_token = "test_token"
        
        client.logout()
        
        assert client.access_token is None
        assert client.refresh_token is None


def test_sdk_get_profile():
    """测试SDK获取资料"""
    with patch('logincore.client.requests.get') as mock_get:
        mock_response = Mock()
        mock_response.json.return_value = {"username": "testuser", "email": "test@example.com"}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        client = LoginCoreClient(base_url="http://localhost:8000")
        client.access_token = "test_token"
        
        profile = client.get_profile()
        
        assert profile["username"] == "testuser"


def test_sdk_update_profile():
    """测试SDK更新资料"""
    with patch('logincore.client.requests.post') as mock_post:
        mock_response = Mock()
        mock_response.json.return_value = {"username": "testuser", "full_name": "Updated"}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        client = LoginCoreClient(base_url="http://localhost:8000")
        client.access_token = "test_token"
        
        profile = client.update_profile(full_name="Updated")
        
        assert profile["full_name"] == "Updated"
