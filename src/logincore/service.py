from sqlalchemy.orm import Session
from logincore.repository import UserRepository
from logincore.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_access_token, verify_refresh_token
from logincore.audit import AuditLogger
from logincore.models import UserStatus, User
from logincore.exceptions import InvalidCredentialsError, UserLockedError, UserNotFoundError
from logincore.config import get_settings
from datetime import datetime, timezone
import jwt

settings = get_settings()

class LoginService:
    """
    登录服务类
    
    负责处理用户登录、登出等认证相关业务逻辑
    """
    def __init__(self, session: Session):
        self.repo = UserRepository(session)
        self.audit = AuditLogger(session)
        self.session = session
    
    def login(self, username_or_email: str, password: str, ip_address: str = None) -> dict:
        """
        用户登录
        
        Args:
            username_or_email: 用户名或邮箱
            password: 密码
            ip_address: 客户端 IP 地址
            
        Returns:
            dict: 包含 access_token 和 refresh_token 的字典
            
        Raises:
            InvalidCredentialsError: 用户名或密码错误
            UserLockedError: 用户账户被锁定
        """
        user = self.repo.find_by_username(username_or_email)
        if not user:
            user = self.repo.find_by_email(username_or_email)
        
        if not user:
            self.audit.log_failed_login(username=username_or_email, ip_address=ip_address, reason="user_not_found")
            raise InvalidCredentialsError("Invalid username or password")
        
        if user.status == UserStatus.LOCKED:
            self.audit.log_failed_failed_login(username=username_or_email, ip_address=ip_address, reason="user_locked")
            raise UserLockedError("User account is locked")
        
        if not verify_password(password, user.hashed_password):
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.status = UserStatus.LOCKED
            self.session.commit()
            self.audit.log_failed_login(username=username_or_email, ip_address=ip_address, reason="invalid_password")
            raise InvalidCredentialsError("Invalid username or password")
        
        user.failed_login_attempts = 0
        user.last_login_at = datetime.now(timezone.utc)
        self.session.commit()
        
        self.audit.log_login(user_id=user.id, ip_address=ip_address)
        
        return {
            "access_token": create_access_token(user.id),
            "refresh_token": create_refresh_token(user.id),
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60
        }
    
    def logout(self, user_id: int, ip_address: str = None):
        """
        用户登出
        
        Args:
            user_id: 用户 ID
            ip_address: 客户端 IP 地址
        """
        self.audit.log_logout(user_id=user_id, ip_address=ip_address)

class UserService:
    """
    用户服务类
    
    负责处理用户注册、资料管理、密码重置等业务逻辑
    """
    def __init__(self, session: Session):
        self.repo = UserRepository(session)
        self.audit = AuditLogger(session)
        self.session = session
    
    def register(self, username: str, email: str, password: str, full_name: str = None):
        """
        注册新用户
        
        Args:
            username: 用户名
            email: 邮箱
            password: 密码
            full_name: 全名（可选）
            
        Returns:
            User: 创建的用户对象
        """
        hashed = hash_password(password)
        user = self.repo.create(username=username, email=email, hashed_password=hashed, full_name=full_name)
        self.audit.log_login(user_id=user.id, ip_address=None, user_agent="registration")
        return user
    
    def get_profile(self, user_id: int) -> User:
        """
        获取用户资料
        
        Args:
            user_id: 用户 ID
            
        Returns:
            User: 用户对象
            
        Raises:
            UserNotFoundError: 用户不存在
        """
        user = self.repo.find_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User with id {user_id} not found")
        return user
    
    def update_profile(self, user_id: int, **kwargs) -> User:
        """
        更新用户资料
        
        Args:
            user_id: 用户 ID
            **kwargs: 要更新的字段
            
        Returns:
            User: 更新后的用户对象
        """
        changes = {k: v for k, v in kwargs.items() if v is not None}
        user = self.repo.update(user_id, **changes)
        self.audit.log_profile_update(user_id=user_id, changes=changes)
        return user
    
    def request_password_reset(self, email: str) -> str:
        """
        请求密码重置
        
        Args:
            email: 用户邮箱
            
        Returns:
            str: 重置 token（如果用户存在）或空字符串（如果用户不存在）
        """
        user = self.repo.find_by_email(email)
        if user:
            token = create_refresh_token(user.id)
            self.audit.log_password_reset(user_id=user.id)
            return token
        return ""
    
    def reset_password(self, token: str, new_password: str) -> bool:
        """
        重置用户密码
        
        Args:
            token: 重置 token（refresh token）
            new_password: 新密码
            
        Returns:
            bool: 重置成功返回 True
        """
        try:
            if not verify_refresh_token(token):
                return False
            
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm]
            )
            user_id = payload.get("user_id")
            
            if not user_id:
                return False
            
            hashed = hash_password(new_password)
            self.repo.update(user_id, hashed_password=hashed)
            self.audit.log_password_reset(user_id=user_id)
            return True
        except (jwt.InvalidTokenError, jwt.ExpiredSignatureError):
            return False
