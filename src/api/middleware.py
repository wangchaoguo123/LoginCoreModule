from fastapi import Request, Response, HTTPException, status, Depends
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
from logincore.security import decode_access_token
from api.limiter import RateLimiter, get_client_ip


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    限流中间件
    
    基于客户端 IP 地址进行访问频率限制，防止恶意请求
    """
    def __init__(self, app, limiter: RateLimiter):
        super().__init__(app)
        self.limiter = limiter
    
    async def dispatch(self, request: Request, call_next):
        ip = get_client_ip(request)
        if not self.limiter.allow(ip):
            return Response(
                content='{"error": "Rate limit exceeded"}',
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                media_type="application/json"
            )
        return await call_next(request)


class AuditMiddleware(BaseHTTPMiddleware):
    """
    审计中间件
    
    记录请求的响应时间等信息
    """
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        request.state.response_time = response.headers.get("X-Response-Time")
        return response


def get_current_user(request: Request) -> int:
    """
    从请求中获取当前用户 ID
    
    Args:
        request: FastAPI 请求对象
        
    Returns:
        int: 用户 ID
        
    Raises:
        HTTPException: token 无效或不存在
    """
    token = request.headers.get("Authorization")
    if not token or not token.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    try:
        token = token.replace("Bearer ", "")
        payload = decode_access_token(token)
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return user_id
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


def check_user_permission(db: Session, user_id: int, resource: str, action: str) -> bool:
    """
    检查用户是否有指定权限
    
    Args:
        db: 数据库会话
        user_id: 用户 ID
        resource: 资源名称（如 'user', 'order'）
        action: 操作类型（如 'read', 'write', 'delete'）
        
    Returns:
        bool: 用户是否有该权限
    """
    from logincore.repository import UserRepository
    repo = UserRepository(db)
    user = repo.find_by_id(user_id)
    
    if not user:
        return False
    
    for role in user.roles:
        for permission in role.permissions:
            if permission.resource == resource and permission.action == action:
                return True
    
    return False


def require_permission(resource: str, action: str):
    """
    权限验证依赖工厂
    
    Args:
        resource: 资源名称
        action: 操作类型
        
    Returns:
        依赖函数：验证权限并返回用户 ID
    """
    async def _require_permission(
        request: Request, 
        user_id: int = Depends(get_current_user), 
        db: Session = Depends(get_db)
    ) -> int:
        from logincore.audit import AuditLogger
        
        if not check_user_permission(db, user_id, resource, action):
            audit_logger = AuditLogger(db)
            audit_logger.log_permission_denied(user_id, resource, action)
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {action} on {resource}"
            )
        
        audit_logger = AuditLogger(db)
        audit_logger.log_permission_check(user_id, resource, action, True)
        return user_id
    
    return _require_permission


def get_db():
    """
    获取数据库会话依赖
    
    Returns:
        Session: 数据库会话
    """
    from api.routes.auth import SessionLocal
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
