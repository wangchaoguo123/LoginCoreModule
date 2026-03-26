from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from logincore.models import User, UserStatus
from logincore.exceptions import UserNotFoundError, DuplicateUserError
from typing import Optional

class UserRepository:
    """
    用户数据访问类（Repository）
    
    负责用户数据的 CRUD 操作，不包含业务逻辑
    """
    
    def __init__(self, session: Session):
        self.session = session
    
    def create(self, username: str, email: str, hashed_password: str, full_name: Optional[str] = None) -> User:
        """
        创建新用户
        
        Args:
            username: 用户名
            email: 邮箱
            hashed_password: 加密后的密码
            full_name: 全名（可选）
                
        Returns:
            User: 创建的用户对象
                
        Raises:
            DuplicateUserError: 用户名或邮箱已存在
        """
        user = User(username=username, email=email, hashed_password=hashed_password, full_name=full_name, status=UserStatus.ACTIVE)
        self.session.add(user)
        try:
            self.session.commit()
            self.session.refresh(user)
            return user
        except IntegrityError:
            self.session.rollback()
            raise DuplicateUserError(f"User with username {username} or email {email} already exists")
    
    def find_by_username(self, username: str) -> Optional[User]:
        """
        根据用户名查找用户
        
        Args:
            username: 用户名
                
        Returns:
            Optional[User]: 用户对象或 None
        """
        return self.session.query(User).filter(User.username == username).first()
    
    def find_by_email(self, email: str) -> Optional[User]:
        """
        根据邮箱查找用户
        
        Args:
            email: 邮箱
                
        Returns:
            Optional[User]: 用户对象或 None
        """
        return self.session.query(User).filter(User.email == email).first()
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        """
        根据用户 ID 查找用户
        
        Args:
            user_id: 用户 ID
                
        Returns:
            Optional[User]: 用户对象或 None
        """
        return self.session.query(User).filter(User.id == user_id).first()
    
    def update(self, user_id: int, **kwargs) -> User:
        """
        更新用户信息
        
        Args:
            user_id: 用户 ID
            **kwargs: 要更新的字段（email, full_name, hashed_password 等）
                
        Returns:
            User: 更新后的用户对象
                
        Raises:
            UserNotFoundError: 用户不存在
        """
        user = self.find_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User with id {user_id} not found")
        
        # 允许更新的字段白名单，防止字段注入
        ALLOWED_UPDATE_FIELDS = {'email', 'full_name', 'hashed_password', 'failed_login_attempts', 'last_login_at', 'status'}
        
        for key, value in kwargs.items():
            if key in ALLOWED_UPDATE_FIELDS:
                setattr(user, key, value)
        
        self.session.commit()
        self.session.refresh(user)
        return user
    
    def delete(self, user_id: int):
        """
        删除用户
        
        Args:
            user_id: 用户 ID
                
        Raises:
            UserNotFoundError: 用户不存在
        """
        user = self.find_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User with id {user_id} not found")
        self.session.delete(user)
        self.session.commit()
