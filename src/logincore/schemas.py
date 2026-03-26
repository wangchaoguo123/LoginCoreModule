from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime
from logincore.models import UserStatus


class UserCreate(BaseModel):
    """
   用户创建请求模型
    
    Attributes:
        username: 用户名（3-50字符）
        email: 邮箱
        password: 密码（8-100字符，必须包含大小写字母、数字和特殊字符）
        full_name: 全名（可选）
    """
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: Optional[str] = Field(None, max_length=100)
    
    @field_validator('password')
    @classmethod
    def password_strength(cls, v):
        """
        验证密码强度
        
        Args:
            v: 密码值
                
        Returns:
            str: 验证通过后的密码
            
        Raises:
            ValueError: 密码不符合强度要求
        """
        from logincore.config import get_settings
        settings = get_settings()
        
        if len(v) < settings.password.password_min_length:
            raise ValueError(f'密码长度至少为{settings.password.password_min_length}位')
        
        if settings.password.require_uppercase and not any(c.isupper() for c in v):
            raise ValueError('密码必须包含大写字母')
        if settings.password.require_lowercase and not any(c.islower() for c in v):
            raise ValueError('密码必须包含小写字母')
        if settings.password.require_digit and not any(c.isdigit() for c in v):
            raise ValueError('密码必须包含数字')
        
        if settings.password.require_special:
            if not any(c in settings.password.special_chars for c in v):
                raise ValueError('密码必须包含至少一个特殊字符')
        
        return v


class UserResponse(BaseModel):
    """
    用户响应模型
    
    Attributes:
        id: 用户 ID
        username: 用户名
        email: 邮箱
        full_name: 全名
        status: 用户状态
        created_at: 创建时间
    """
    id: int
    username: str
    email: str
    full_name: Optional[str]
    status: UserStatus
    created_at: datetime
    
    model_config = {"from_attributes": True}


class UserLogin(BaseModel):
    """
    用户登录请求模型
    
    Attributes:
        username_or_email: 用户名或邮箱
        password: 密码
        ip_address: 客户端 IP 地址
    """
    username_or_email: str
    password: str
    ip_address: Optional[str] = None


class TokenResponse(BaseModel):
    """
    Token 响应模型
    
    Attributes:
        access_token: 访问令牌
        refresh_token: 刷新令牌
        token_type: 令牌类型
        expires_in: 过期时间（秒）
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class PasswordResetRequest(BaseModel):
    """
    密码重置请求模型
    
    Attributes:
        email: 邮箱
    """
    email: EmailStr


class PasswordReset(BaseModel):
    """
    密码重置模型
    
    Attributes:
        token: 重置 token（refresh token）
        new_password: 新密码（8-100字符，必须符合密码强度要求）
    """
    token: str
    new_password: str = Field(..., min_length=8, max_length=100)
    
    @field_validator('new_password')
    @classmethod
    def password_strength(cls, v):
        """
        验证密码强度
        
        Args:
            v: 密码值
                
        Returns:
            str: 验证通过后的密码
                
        Raises:
            ValueError: 密码不符合强度要求
        """
        from logincore.config import get_settings
        settings = get_settings()
        
        if len(v) < settings.password.password_min_length:
            raise ValueError(f'密码长度至少为{settings.password.password_min_length}位')
        
        if settings.password.require_uppercase and not any(c.isupper() for c in v):
            raise ValueError('密码必须包含大写字母')
        if settings.password.require_lowercase and not any(c.islower() for c in v):
            raise ValueError('密码必须包含小写字母')
        if settings.password.require_digit and not any(c.isdigit() for c in v):
            raise ValueError('密码必须包含数字')
        
        if settings.password.require_special:
            if not any(c in settings.password.special_chars for c in v):
                raise ValueError('密码必须包含至少一个特殊字符')
        
        return v


class UserProfileUpdate(BaseModel):
    """
    用户资料更新模型
    
    Attributes:
        full_name: 全名（可选）
        email: 邮箱（可选）
    """
    full_name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
