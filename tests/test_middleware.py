import pytest
from fastapi import Request, Response
from unittest.mock import Mock
from api.limiter import RateLimiter
from api.middleware import RateLimitMiddleware, AuditMiddleware


def test_rate_limiter_basic():
    """测试限流器基本功能"""
    limiter = RateLimiter(max_requests=5, period=60)
    
    for i in range(5):
        assert limiter.allow("127.0.0.1") is True
    
    assert limiter.allow("127.0.0.1") is False


def test_rate_limiter_different_keys():
    """测试不同key的限流独立"""
    limiter = RateLimiter(max_requests=2, period=60)
    
    assert limiter.allow("192.168.1.1") is True
    assert limiter.allow("192.168.1.1") is True
    assert limiter.allow("192.168.1.1") is False
    
    assert limiter.allow("192.168.1.2") is True


def test_rate_limiter_time_window():
    """测试时间窗口过期"""
    import time
    limiter = RateLimiter(max_requests=1, period=1)
    
    assert limiter.allow("test_ip") is True
    assert limiter.allow("test_ip") is False
    
    time.sleep(1.1)
    assert limiter.allow("test_ip") is True


def test_get_client_ip_from_x_forwarded_for():
    """测试从 X-Forwarded-For 头获取IP"""
    request = Mock()
    request.headers = {"X-Forwarded-For": "192.168.1.1, 10.0.0.1"}
    
    from api.limiter import get_client_ip
    ip = get_client_ip(request)
    assert ip == "192.168.1.1"


def test_get_client_ip_from_client():
    """测试从 client 获取IP"""
    from api.limiter import get_client_ip
    request = Mock()
    request.headers = {}
    request.client = Mock()
    request.client.host = "127.0.0.1"
    
    ip = get_client_ip(request)
    assert ip == "127.0.0.1"


def test_get_client_ip_unknown():
    """测试无法获取IP时返回unknown"""
    from api.limiter import get_client_ip
    request = Mock()
    request.headers = {}
    request.client = None
    
    ip = get_client_ip(request)
    assert ip == "unknown"


def test_rate_limit_middleware_allow():
    """测试限流中间件允许请求"""
    limiter = RateLimiter(max_requests=10, period=60)
    app = Mock()
    
    middleware = RateLimitMiddleware(app, limiter=limiter)
    
    request = Mock()
    request.headers = {}
    request.client = Mock()
    request.client.host = "192.168.1.1"
    
    call_next_called = False
    
    async def call_next(req):
        nonlocal call_next_called
        call_next_called = True
        return Response(status_code=200, content=b'{"message": "OK"}')
    
    import asyncio
    response = asyncio.run(middleware.dispatch(request, call_next))
    
    assert call_next_called is True
    assert response.status_code == 200


def test_rate_limit_middleware_block():
    """测试限流中间件阻止请求"""
    limiter = RateLimiter(max_requests=1, period=60)
    app = Mock()
    
    middleware = RateLimitMiddleware(app, limiter=limiter)
    
    request = Mock()
    request.headers = {}
    request.client = Mock()
    request.client.host = "192.168.1.2"
    
    call_next_called = False
    
    async def call_next(req):
        nonlocal call_next_called
        call_next_called = True
        return Response(status_code=200)
    
    import asyncio
    
    response1 = asyncio.run(middleware.dispatch(request, call_next))
    assert response1.status_code == 200
    
    response2 = asyncio.run(middleware.dispatch(request, call_next))
    assert response2.status_code == 429


def test_audit_middleware():
    """测试审计中间件"""
    app = Mock()
    middleware = AuditMiddleware(app)
    
    request = Mock()
    request.state = Mock()
    request.headers = {}
    
    call_next_called = False
    
    async def call_next(req):
        nonlocal call_next_called
        call_next_called = True
        response = Response(status_code=200, content=b'{"message": "OK"}')
        response.headers["X-Response-Time"] = "100ms"
        return response
    
    import asyncio
    response = asyncio.run(middleware.dispatch(request, call_next))
    
    assert call_next_called is True
    assert request.state.response_time == "100ms"


def test_get_current_user_with_valid_token():
    """测试使用有效token获取当前用户"""
    from logincore.security import create_access_token
    import asyncio
    
    token = create_access_token(1)
    
    request = Mock()
    request.headers = {"Authorization": f"Bearer {token}"}
    
    user_id = asyncio.run(get_current_user(request))
    
    assert user_id == 1


def test_get_current_user_with_invalid_token():
    """测试使用无效token获取当前用户"""
    request = Mock()
    request.headers = {"Authorization": "Bearer invalid.token.here"}
    
    import asyncio
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(get_current_user(request))
    
    assert exc_info.value.status_code == 401


def test_get_current_user_without_token():
    """测试没有token时获取当前用户"""
    request = Mock()
    request.headers = {}
    
    import asyncio
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(get_current_user(request))
    
    assert exc_info.value.status_code == 401


def test_get_current_user_without_token():
    """测试没有token时获取当前用户"""
    from fastapi import HTTPException
    
    request = Mock()
    request.headers = {}
    
    import asyncio
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(get_current_user(request))
    
    assert exc_info.value.status_code == 401
