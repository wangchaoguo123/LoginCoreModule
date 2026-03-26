# 用户登录管理系统实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 构建一个企业级用户登录管理系统，支持注册、登录、密码重置、个人资料管理，提供HTTP/REST API和Python SDK，具备高级安全特性

**架构：** 采用分层架构设计 - 数据层（Repository）+ 业务层（Service）+ 接口层（API/SDK）。使用SQLAlchemy ORM实现数据库抽象，bcrypt处理密码加密，JWT进行认证，中间件实现访问限流和审计日志

**技术栈：** Python 3.10+, SQLAlchemy, FastAPI, Pydantic, bcrypt, PyJWT, alembic, pytest

---

## 文件结构

### 核心模块
```
src/
├── logincore/
│   ├── __init__.py           # 包入口，导出SDK接口
│   ├── config.py             # 配置管理（数据库、安全设置等）
│   ├── models.py             # SQLAlchemy ORM模型定义
│   ├── schemas.py            # Pydantic数据验证模型
│   ├── repository.py         # 数据访问层
│   ├── service.py            # 业务逻辑层
│   ├── security.py           # 安全工具（密码、JWT、限流）
│   ├── audit.py              # 审计日志模块
│   └── exceptions.py         # 自定义异常
```

### API层
```
src/
├── api/
│   ├── __init__.py
│   ├── main.py               # FastAPI应用入口
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py           # 认证路由（登录、注册、登出）
│   │   ├── users.py          # 用户路由（资料管理、密码重置）
│   │   └── admin.py          # 管理路由（用户列表、统计）
│   └── middleware.py          # 中间件（限流、审计、认证）
```

### 数据库迁移
```
migrations/
├── alembic.ini
├── env.py
└── versions/
    └── 001_initial_schema.py  # 初始化数据库表结构
```

### 测试
```
tests/
├── conftest.py               # pytest配置和fixture
├── test_config.py
├── test_models.py
├── test_security.py
├── test_audit.py
├── test_repository.py
├── test_service.py
├── test_api_auth.py
├── test_api_users.py
└── test_integration.py       # 集成测试
```

---

## 开发进度总览（3天）

### 第1天：基础架构与核心模块
- 任务1-2：项目配置与模型定义
- 任务3-4：安全模块与审计模块
- 任务5：数据访问层
- 任务6：业务逻辑层（认证相关）

### 第2天：业务逻辑完善与测试
- 任务7-8：业务逻辑层（用户管理、密码重置）
- 任务9：单元测试（模型、安全、服务层）
- 任务10：数据库迁移脚本
- 任务11：集成测试

### 第3天：API层与SDK封装
- 任务12-13：API路由与中间件
- 任务14：FastAPI应用集成
- 任务15：SDK封装
- 任务16：API测试
- 任务17：文档与优化


---

## 任务1：项目配置模块

**文件：**
- 创建：`src/logincore/__init__.py`
- 创建：`src/logincore/config.py`

- [ ] **步骤1：编写配置模块测试**

```python
# tests/test_config.py
import os
from logincore.config import Settings, get_settings

def test_default_settings():
    settings = Settings()
    assert settings.database_url.startswith("postgresql://")
    assert settings.secret_key
    assert len(settings.secret_key) >= 32

def test_settings_from_env():
    os.environ["DATABASE_URL"] = "sqlite:///test.db"
    os.environ["SECRET_KEY"] = "test-secret-key"
    settings = Settings()
    assert settings.database_url == "sqlite:///test.db"
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_config.py -v`
预期：FAIL，模块不存在

- [ ] **步骤3：实现配置模块**

```python
# src/logincore/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    database_url: str = "postgresql://user:pass@localhost/logincore"
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    rate_limit_requests: int = 100
    rate_limit_period: int = 60
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

```python
# src/logincore/__init__.py
from logincore.config import get_settings

__version__ = "1.0.0"

__all__ = ["get_settings"]
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest tests/test_config.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/logincore/__init__.py src/logincore/config.py tests/test_config.py
git commit -m "feat: add configuration management module"
```

---


## 任务2：数据库模型定义

**文件：**
- 创建：`src/logincore/models.py`
- 创建：`src/logincore/schemas.py`
- 创建：`src/logincore/exceptions.py`
- 修改：`requirements.txt`

- [ ] **步骤1：更新依赖**

```bash
pip install sqlalchemy pydantic-settings bcrypt pyjwt alembic fastapi uvicorn
```

- [ ] **步骤2：编写模型测试**

```python
# tests/test_models.py
from datetime import datetime
from logincore.models import User, UserStatus, AuditLog
from logincore.schemas import UserCreate, UserResponse

def test_user_model_creation():
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed",
        status=UserStatus.ACTIVE
    )
    assert user.username == "testuser"
    assert user.status == UserStatus.ACTIVE

def test_user_schema_validation():
    data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test@123"
    }
    user_create = UserCreate(**data)
    assert user_create.username == "testuser"
```

- [ ] **步骤3：运行测试验证失败**

运行：`pytest tests/test_models.py -v`
预期：FAIL

- [ ] **步骤4：实现模型和Schema**

```python
# src/logincore/models.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, Index
from sqlalchemy.ext.declarative import declarative_base
import enum

Base = declarative_base()

class UserStatus(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    LOCKED = "locked"
    SUSPENDED = "suspended"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    status = Column(Enum(UserStatus), default=UserStatus.ACTIVE)
    failed_login_attempts = Column(Integer, default=0)
    last_login_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_user_status', 'status'),
    )

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, index=True)
    action = Column(String(50), nullable=False)
    resource = Column(String(100))
    ip_address = Column(String(45))
    user_agent = Column(String(255))
    details = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
```

```python
# src/logincore/exceptions.py
class LoginCoreError(Exception):
    pass

class UserNotFoundError(LoginCoreError):
    pass

class DuplicateUserError(LoginCoreError):
    pass

class InvalidCredentialsError(LoginCoreError):
    pass

class UserLockedError(LoginCoreError):
    pass

class InvalidTokenError(LoginCoreError):
    pass
```

```python
# src/logincore/schemas.py
from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime
from logincore.models import UserStatus

class UserCreate(BaseModel):
    username: = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    full_name: Optional[str] = Field(None, max_length=100)
    
    @field_validator('password')
    @classmethod
    def password_strength(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('密码必须包含大写字母')
        if not any(c.islower() for c in v):
            raise ValueError('密码必须包含小写字母')
        if not any(c.isdigit() for c in v):
            raise ValueError('密码必须包含数字')
        return v

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    status: UserStatus
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username_or_email: str
    password: str
    ip_address: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordReset(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=100)

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
```

- [ ] **步骤5：运行测试验证通过**

运行：`pytest tests/test_models.py -v`
预期：PASS

- [ ] **步骤6：Commit**

```bash
git add src/logincore/models.py src/logincore/schemas.py src/logincore/exceptions.py requirements.txt tests/test_models.py
git commit -m "feat: define database models and schemas"
```

---


## 任务3：安全模块（密码加密与JWT）

**文件：**
- 创建：`src/logincore/security.py`

- [ ] **步骤1：编写安全模块测试**

```python
# tests/test_security.py
import pytest
from logincore.security import (
    hash_password, verify_password,
    create_access_token, decode_access_token,
    create_refresh_token, verify_refresh_token
)

def test_password_hashing():
    password = "Test@123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong", hashed) is False

def test_jwt_tokens():
    user_id = 1
    access_token = create_access_token(user_id)
    decoded = decode_access_token(access_token)
    assert decoded["user_id"] == user_id
    
    refresh_token = create_refresh_token(user_id)
    assert verify_refresh_token(refresh_token) is True

def test_invalid_tokens():
    with pytest.raises(Exception):
        decode_access_token("invalid.token.here")
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_security.py -v`
预期：FAIL

- [ ] **步骤3：实现安全模块**

```python
# src/logincore/security.py
import bcrypt
import jwt
from datetime import datetime, timedelta
from typing import Dict, Any
from logincore.config import get_settings

settings = get_settings()

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

def create_access_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "user_id": user_id,
        "exp": expire,
        "type": "access"
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)

def decode_access_token(token: str) -> Dict[str, Any]:
    payload = jwt.decode(
        token,
        settings.secret_key,
        algorithms=[settings.algorithm]
    )
    if payload.get("type") != "access":
        raise ValueError("Invalid token type")
    return payload

def create_refresh_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    payload = {
        "user_id": user_id,
        "exp": expire,
        "type": "refresh"
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)

def verify_refresh_token(token: str) -> bool:
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        return payload.get("type") == "refresh"
    except jwt.PyJWTError:
        return False
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest tests/test_security.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/logincore/security.py tests/test_security.py
git commit -m "feat: add security module for password and JWT"
```

---

## 任务4：审计日志模块

**文件：**
- 创建：`src/logincore/audit.py`

- [ ] **步骤1：编写审计模块测试**

```python
# tests/test_audit.py
from logincore.audit import AuditLogger
from logincore.models import AuditLog

def test_audit_logger_creation(session):
    logger = AuditLogger(session)
    assert logger is not None

def test_log_user_login(session):
    logger = AuditLogger(session)
    logger.log_login(
        user_id=1,
        ip_address="127.0.0.1",
        user_agent="test-agent"
    )
    session.commit()
    
    logs = session.query(AuditLog).filter_by(user_id=1).all()
    assert len(logs) == 1
    assert logs[0].action == "login"

def test_log_failed_login(session):
    logger = AuditLogger(session)
    logger.log_failed_login(
        username="testuser",
        ip_address="127.0.0.1",
        reason="invalid_password"
    )
    session.commit()
    
    logs = session.query(AuditLog).filter_by(action="failed_login").all()
    assert len(logs) == 1
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_audit.py -v`
预期：FAIL

- [ ] **步骤3：实现审计模块**

```python
# src/logincore/audit.py
from sqlalchemy.orm import Session
from logincore.models import AuditLog
from typing import Optional
import json

class AuditLogger:
    def __init__(self, session: Session):
        self.session = session
    
    def log_login(self, user_id: int, ip_address: Optional[str] = None, user_agent: Optional[str] = None):
        log = AuditLog(user_id=user_id, action="login", resource="auth", ip_address=ip_address, user_agent=user_agent, details=json.dumps({"success": True}))
        self.session.add(log)
    
    def log_logout(self, user_id: int, ip_address: Optional[str] = None):
        log = AuditLog(user_id=user_id, action="logout", resource="auth", ip_address=ip_address, details=json.dumps({"success": True}))
        self.session.add(log)
    
    def log_failed_login(self, username: str, ip_address: Optional[str] = None, reason: str = "unknown"):
        log = AuditLog(user_id=None, action="failed_login", resource="auth", ip_address=ip_address, details=json.dumps({"username": username, "reason": reason}))
        self.session.add(log)
    
    def log_password_reset(self, user_id: int, ip_address: Optional[str] = None):
        log = AuditLog(user_id=user_id, action="password_reset", resource="account", ip_address=ip_address, details=json.dumps({"success": True}))
        self.session.add(log)
    
    def log_profile_update(self, user_id: int, changes: dict, ip_address: Optional[str] = None):
        log = AuditLog(user_id=user_id, action="profile_update", resource="account", ip_address=ip_address, details=json.dumps({"changes": changes}))
        self.session.add(log)
```

```python
# tests/conftest.py - 更新fixture
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from logincore.models import Base

@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest tests/test_audit.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/logincore/audit.py tests/test_audit.py tests/conftest.py
git commit -m "feat: add audit logging module"
```

---


## 任务5：数据访问层（Repository）

**文件：**
- 创建：`src/logincore/repository.py`

- [ ] **步骤1：编写Repository测试**

```python
# tests/test_repository.py
import pytest
from logincore.repository import UserRepository
from logincore.models import User, UserStatus
from logincore.exceptions import UserNotFoundError, DuplicateUserError

def test_create_user(session):
    repo = UserRepository(session)
    user = repo.create(username="testuser", email="test@example.com", hashed_password="hashed")
    assert user.username == "testuser"
    assert user.status == UserStatus.ACTIVE

def test_find_by_username(session):
    repo = UserRepository(session)
    repo.create("testuser", "test@example.com", "hashed")
    user = repo.find_by_username("testuser")
    assert user.username == "testuser"

def test_find_by_email(session):
    repo = UserRepository(session)
    repo.create("testuser", "test@example.com", "hashed")
    user = repo.find_by_email("test@example.com")
    assert user.email == "test@example.com"

def test_duplicate_user(session):
    repo = UserRepository(session)
    repo.create("testuser", "test@example.com", "hashed")
    with pytest.raises(DuplicateUserError):
        repo.create("testuser", "other@example.com", "hashed")
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_repository.py -v`
预期：FAIL

- [ ] **步骤3：实现Repository**

```python
# src/logincore/repository.py
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from logincore.models import User, UserStatus
from logincore.exceptions import UserNotFoundError, DuplicateUserError
from typing import Optional

class UserRepository:
    def __init__(self, session: Session):
        self.session = session
    
    def create(self, username: str, email: str, hashed_password: str, full_name: Optional[str] = None) -> User:
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            status=UserStatus.ACTIVE
        )
        self.session.add(user)
        try:
            self.session.commit()
            self.session.refresh(user)
            return user
        except IntegrityError:
            self.session.rollback()
            raise DuplicateUserError(f"User with username {username} or email {email} already exists")
    
    def find_by_username(self, username: str) -> Optional[User]:
        return self.session.query(User).filter(User.username == username).first()
    
    def find_by_email(self, email: str) -> Optional[User]:
        return self.session.query(User).filter(User.email == email).first()
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        return self.session.query(User).filter(User.id == user_id).first()
    
    def update(self, user_id: int, **kwargs) -> User:
        user = self.find_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User with id {user_id} not found")
        
        for key, value in = kwargs.items():
            setattr(user, key, value)
        
        self.session.commit()
        self.session.refresh(user)
        return user
    
    def delete(self, user_id: int):
        user = self.find_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User with id {user_id} not found")
        self.session.delete(user)
        self.session.commit()
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest tests/test_repository.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/logincore/repository.py tests/test_repository.py
git commit -m "feat: add user repository layer"
```

---


## 任务6-8：业务逻辑层（Service）

**文件：**
- 创建：`src/logincore/service.py`

- [ ] **步骤1：编写Service测试**

```python
# tests/test_service.py
import pytest
from logincore.service import LoginService, UserService
from logincore.models import User, UserStatus
from logincore.exceptions import InvalidCredentialsError, UserLockedError

def test_register_user(session):
    repo = UserRepository(session)
    service = UserService(session)
    user = service.register(username="testuser", email="test@example.com", password="Test@123", full_name="Test User")
    assert user.username == "testuser"

def test_login_success(session):
    repo = UserRepository(session)
    service = LoginService(session)
    repo.create("testuser", "test@example.com", hash_password("Test@123"))
    result = service.login(username_or_email="testuser", password="Test@123", ip_address="127.0.0.1")
    assert "access_token" in result

def test_login_invalid_credentials(session):
    repo = UserRepository(session)
    service = LoginService(session)
    repo.create("testuser", "test@example.com", hash_password("Test@123"))
    with pytest.raises(InvalidCredentialsError):
        service.login(username_or_email="testuser", password="WrongPass", ip_address="127.0.0.1")

def test_login_locked_user(session):
    repo = UserRepository(session)
    service = LoginService(session)
    user = repo.create("testuser", "test@example.com", hash_password("Test@123"))
    user.status = UserStatus.LOCKED
    session.commit()
    with pytest.raises(UserLockedError):
        service.login(username_or_email="testuser", password="Test@123", ip:="127.0.0.1")
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_service.py -v`
预期：FAIL

- [ ] ****步骤3：实现Service**

```python
# src/logincore/service.py
from sqlalchemy.orm import Session
from logincore.repository import UserRepository
from logincore.security import hash_password, verify_password, create_access_token, create_refresh_token
from logincore.audit import AuditLogger
from logincore.models import UserStatus
from logincore.exceptions import InvalidCredentialsError, UserLockedError, UserNotFoundError
from logincore.config import get_settings

settings = get_settings()

class LoginService:
    def __init__(self, session: Session):
        self.repo = UserRepository(session)
        self.audit = AuditLogger(session)
        self.session = session
    
    def login(self, username_or_email: str, password: str, ip_address: str = None) -> dict:
        user = self.repo.find_by_username(username_or_email)
        if not user:
            user = self.repo.find_by_email(username_or_email)
        
        if not user:
            self.audit.log_failed_login(username=username_or_email, ip_address=ip_address, reason="user_not_found")
            raise InvalidCredentialsError("Invalid username or password")
        
        if user.status == UserStatus.LOCKED:
            self.audit.log_failed_login(username=username_or_email, ip_address=ip_address, reason="user_locked")
            raise UserLockedError("User account is locked")
        
        if not verify_password(password, user.hashed_password):
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.status = UserStatus.LOCKED
            self.session.commit()
            self.audit.log_failed_login(username=username_or_email, ip_address=ip_address, reason="invalid_password")
            raise InvalidCredentialsError("Invalid username or password")
        
        user.failed_login_attempts = 0
        user.last_login_at = datetime.utcnow()
        self.session.commit()
        
        self.audit.log_login(user_id=user.id, ip_address=ip_address)
        
        return {
            "access_token": create_access_token(user.id),
            "refresh_token": create_refresh_token(user.id),
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60
        }
    
    def logout(self, user_id: int, ip_address: str = None):
        self.audit.log_logout(user_id=user_id, ip_address=ip_address)

class UserService:
    def __init__(self, session: Session):
        self.repo = UserRepository(session)
        self.audit = AuditLogger(session)
        self.session = session
    
    def register(self, username: str, email: str, password: str, full_name: str = None) -> User:
        hashed = hash_password(password)
        user = self.repo.create(username=username, email=email, hashed_password=hashed, full_name=full_name)
        self.audit.log_login(user_id=user.id, ip_address=None, user_agent="registration")
        return user
    
    def get_profile(self, user_id: int) -> User:
        user = self.repo.find_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User with id {user_id} not found")
        return user
    
    def update_profile(self, user_id: int, **kwargs) -> User:
        changes = {k: v for k, v in kwargs.items() if v is not None}
        user = self.repo.update(user_id, **changes)
        self.audit.log_profile_update(user_id=user_id, changes=changes)
        return user
    
    def request_password_reset(self, email: str) -> str:
        user = self.repo.find_by_email(email)
        if user:
            token = create_refresh_token(user.id)
            self.audit.log_password_reset(user_id=user.id)
            return token
        return ""
    
    def reset_password(self, token: str, new_password: str) -> bool:
        if verify_refresh_token(token):
            decoded = decode_access_token(token)
            user_id = decoded.get("user_id")
            hashed = hash_password(new_password)
            self.repo.update(user_id, hashed_password=hashed)
            self.audit.log_password_reset(user_id=user_id)
            return True
        return False
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest tests/test_service.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/logincore/service.py tests/test_service.py
git commit -m "feat: add business logic service layer"
```

---


## 任务9：数据库迁移脚本

**文件：**
- 创建：`migrations/alembic.ini`
- 创建：`migrations/env.py`
- 创建：`migrations/versions/001_initial_schema.py`

- [ ] **步骤1：初始化Alembic**

运行：`alembic init migrations`
预期：创建migrations目录和配置文件

- [ ] **步骤2：配置Alembic**

```bash
# migrations/alembic.ini
[alembic]
script_location = migrations
prepend_sys_path = .
sqlalchemy.url = postgresql://user:pass@localhost/logincore

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic
```

```python
# migrations/env.py
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import sys
sys.path.insert(0, '..')
from logincore.models import Base
from logincore.config import get_settings

config = context.config
config.set_main_option('sqlalchemy.url', get_settings().database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **步骤3：创建迁移版本**

运行：`alembic revision --autogenerate -m "Initial schema"`
预期：生成001_initial_schema.py

- [ ] **步骤4：运行迁移**

运行：`alembic upgrade head`
预期：PASS，数据库表创建成功

- [ ] **步骤5：Commit**

```bash
git add migrations/
git commit -m "feat: add database migration scripts"
```

---


## 任务10-11：中间件与限流

**文件：**
- 创建：`src/api/limiter.py`
- 创建：`src/api/middleware.py`

- [ ] **步骤1：编写限流测试**

```python
# tests/test_limiter.py
from api.limiter import RateLimiter

def test_rate_limiter():
    limiter = RateLimiter(max_requests=5, period=60)
    for i in range(5):
        assert limiter.allow("127.0.0.1") is True
    assert limiter.allow("127.0.0.1") is False
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_limiter.py -v`
预期：FAIL

- [ ] **步骤3：实现限流和中间件**

```python
# src/api/limiter.py
import time
from collections import defaultdict
from typing import Dict, List

class RateLimiter:
    def __init__(self, max_requests: int = 100, period: int = 60):
        self.max_requests = max_requests
        self.period = period
        self.requests: Dict[str, List[float]] = defaultdict(list)
    
    def allow(self, key: str) -> bool:
        now = time.time()
        self.requests[key] = [t for t in self.requests[key] if now - t < self.period]
        
        if len(self.requests[key]) >= self.max_requests:
            return False
        
        self.requests[key].append(now)
        return True

def get_client_ip(request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
```

```python
# src/api/middleware.py
from fastapi import Request, Response, HTTPException, status
from fastapi.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from logincore.security import decode_access_token, InvalidTokenError
from api.limiter import RateLimiter, get_client_ip

class RateLimitMiddleware(BaseHTTPMiddleware):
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
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        request.state.response_time = response.headers.get("X-Response-Time")
        return response

async def get_current_user(request: Request) -> int:
    token = request.headers.get("Authorization")
    if not token or not token.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    
    try:
        token = token.replace("Bearer ", "")
        payload = decode_access_token(token)
        return payload.get("user_id")
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest tests/test_limiter.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/api/limiter.py src/api/middleware.py tests/test_limiter.py
git commit -m "feat: add rate limiting and middleware"
```

---

## 任务12-13：API路由

**文件：**
- 创建：`src/api/routes/auth.py`
- 创建：`src/api/routes/users.py`
- 创建：`src/api/routes/__init__.py`

- [ ] **步骤1：编写API路由测试**

```python
# tests/test_api_auth.py
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_register():
    response = client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test@123",
        "full_name": "Test User"
    })
    assert response.status_code == 201
    assert response.json()["username"] == "testuser"

def test_login():
    response = client.post("/api/v1/auth/login", json={
        "username_or_email": "testuser",
        "password": "Test@123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_api_auth.py -v`
预期：FAIL

- [ ] **步骤3：实现API路由**

```python
# src/api/routes/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from logincore.schemas import UserCreate, UserLogin, TokenResponse, UserResponse
from logincore.service import LoginService, UserService
from logincore.exceptions import LoginCoreError
from logincore.models import Base
from api.middleware import get_client_ip

router = APIRouter(prefix="/auth", tags=["Authentication"])

def get_db():
    from logincore.config import get_settings
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    engine = create_engine(get_settings().database_url)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    service = UserService(db)
    user = service.register(
        username=user_data.username,
        email=user_data.email,
        password=user_data.password,
        full_name=user_data.full_name
    )
    return UserResponse.from_orm(user)

@router.post("/login", response_model=TokenResponse)
async def login(login_data: UserLogin, request: Request, db: Session = Depends(get_db)):
    service = LoginService(db)
    ip = get_client_ip(request)
    try:
        return service.login(
            username_or_email=login_data.username_or_email,
            password=login_data.password,
            ip_address=ip
        )
    except LoginCoreError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

@router.post("/logout")
async def logout(request: Request, db: Session = Depends(get_db)):
    user_id = await get_current_user(request)
    service = LoginService(db)
    service.logout(user_id, ip_address=get_client_ip(request))
    return {"message": "Logged out successfully"}
```

```python
# src/api/routes/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from logincore.schemas import UserProfileUpdate, UserResponse, PasswordReset
from logincore.service import UserService
from api.middleware import get_current_user, get_db

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    service = UserService(db)
    user = service.get_profile(user_id)
    return UserResponse.from_orm(user)

@router.patch("/me", response_model=UserResponse)
async def update_profile(update_data: UserProfileUpdate, user_id: int = Depends(get_current_user), db: Session = Depends(get_db)):
    service = UserService(db)
    user = service.update_profile(user_id, **update_data.dict(exclude_unset=True))
    return UserResponse.from_orm(user)

@router.post("/password/reset/request")
async def request_password_reset(email: str, db: Session = Depends(get_db)):
    service = UserService(db)
    token = service.request_password_reset(email)
    return {"message": "Password reset token sent" if token else "User not found"}

@router.post("/password/reset")
async def reset_password(reset_data: PasswordReset, db: Session = Depends(get_db)):
    service = UserService(db)
    if service.reset_password(reset_data.token, reset_data.new_password):
        return {"message": "Password reset successfully"}
    raise HTTPException(status_code=400, detail="Invalid or expired token")
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest` tests/test_api_auth.py tests/test_api_users.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/api/routes/ tests/test_api_auth.py tests/test_api_users.py
git commit -m "feat: add API routes for auth and users"
```

---


## 任务14：FastAPI应用集成

**文件：**
- 创建：`src/api/main.py`

- [ ] **步骤1：编写主应用测试**

```python
# tests/test_api_main.py
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_api_main.py -v`
预期：FAIL

- [ ] **步骤3：实现FastAPI应用**

```python
# src/api/main.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from logincore.models import Base
from logincore.config import get_settings
from api.middleware import RateLimitMiddleware, AuditMiddleware
from api.limiter import RateLimiter
import time

settings = get_settings()

app = FastAPI(
    title="Login Core API",
    description="User authentication and management API",
    version="1.0.0"
)

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine)

limiter = RateLimiter(max_requests=settings.rate_limit_requests, period=settings.rate_limit_period)
app.add_middleware(RateLimitMiddleware, limiter=limiter)
app.add_middleware(AuditMiddleware)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
async def root():
    return {"message": "Login Core API", "version": "1.0.0", "docs": "/docs"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "login-core"}

from api.routes.auth import router as auth_router
from api.routes.users import router as users_router

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "message": str(exc)}
    )
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest tests/test_api_main.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/api/main.py tests/test_api_main.py
git commit -m "feat: integrate FastAPI application"
```

---

## 任务15：SDK封装

**文件：**
- 修改：`src/logincore/__init__.py`
- 创建：`src/logincore/client.py`

- [ ] **步骤1：编写SDK测试**

```python
# tests/test_sdk.py
from logincore import LoginCoreClient

def test_sdk_initialization():
    client = LoginCoreClient(base_url="http://localhost:8000")
    assert client is not None

def test_sdk_register():
    client = LoginCoreClient(base_url="http://localhost:8000")
    result = client.register("testuser", "test@example.com", "Test@123", "Test User")
    assert result["username"] == "testuser"

def test_sdk_login():
    client = LoginCoreClient(base_url="http://localhost:8000")
    tokens = client.login("testuser", "Test@123")
    assert "access_token" in tokens
```

- [ ] **步骤2：运行测试验证失败**

运行：`pytest tests/test_sdk.py -v`
预期：FAIL

- [ ] **步骤3：实现SDK**

```python
# src/logincore/client.py
import requests
from typing import Optional, Dict, Any

class LoginCoreClient:
    def __init__(self, base_url: str = "http://localhost:8000", api_version: str = "v1"):
        self.base_url = base_url.rstrip("/")
        self.api_version = api_version
        self.api_prefix = f"{self.base_url}/api/{self.api_version}"
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
    
    def _post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.api_prefix}/{endpoint}"
        headers = {}
        if self.access:
            headers["Authorization"] = f"Bearer {self.access_token}"
        
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()
    
    def _get(self, endpoint: str) -> Dict[str, Any]:
        url = f"{self.api_prefix}/{endpoint}"
        headers = {}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    
    def register(self, username: str, email: str, password: str, full_name: Optional[str] = None) -> Dict[str, Any]:
        data = {"username": username, "email": email, "password": password}
        if full_name:
            data["full_name"] = full_name
        return self._post("auth/register", data)
    
    def login(self, username_or_email: str, password: str) -> Dict[str, Any]:
        data = {"username_or_email": username_or_email, "password": password}
        result = self._post("auth/login", data)
        self.access_token = result["access_token"]
        self.refresh_token = result["refresh_token"]
        return result
    
    def logout(self):
        if self.access_token:
            self._post("auth/logout", {})
            self.access_token = None
            self.refresh_token = None
    
    def get_profile(self) -> Dict[str, Any]:
        return self._get("users/me")
    
    def update_profile(self, **kwargs) -> Dict[str, Any]:
        return self._post("users/me", kwargs)
    
    def request_password_reset(self, email: str) -> Dict[str, Any]:
        return self._post("users/password/reset/request", {"email": email})
    
    def reset_password(self, token: str, new_password: str) -> Dict[str, Any]:
        return self._post("users/password/reset", {"token": token, "new_password": new_password})
```

```python
# src/logincore/__init__.py (更新)
from logincore.config import get_settings
from logincore.service import LoginService, UserService
from logincore.client import LoginCoreClient

__version__ = "1.0.0"

__all__ = [
    "get_settings",
    "LoginService",
    "UserService",
    "LoginCoreClient"
]
```

- [ ] **步骤4：运行测试验证通过**

运行：`pytest tests/test_sdk.py -v`
预期：PASS

- [ ] **步骤5：Commit**

```bash
git add src/logincore/__init__.py src/logincore/client.py tests/test_sdk.py
git commit -m "feat: add Python SDK client"
```

---

## 任务16：集成测试

**文件：**
- 创建：`tests/test_integration.py`

- [ ] **步骤1：编写集成测试**

```python
# tests/test_integration.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from logincore.models import Base
from api.main import app

engine = create_engine("sqlite:///:memory:")
Base.metadata.create_all(bind=engine)

def test_full_user_flow():
    client = TestClient(app)
    
    # Register
    register_resp = client.post("/api/v1/auth/register", json={
        "username": "integration_user",
        "email": "integration@example.com",
        "password": "Integration@123",
        "full_name": "Integration Test User"
    })
    assert register_resp.status_code == 201
    
    # Login
    login_resp = client.post("/api/v1/auth/login", json={
        "username_or_email": "integration_user",
        "password": "Integration@123"
    })
    assert login_resp.status_code == 200
    tokens = login_resp.json()
    access_token = tokens["access_token"]
    
    # Get profile
    profile_resp = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {access_token}"})
    assert profile_resp.status_code == 200
    assert profile_resp.json()["username"] == "integration_user"
    
    # Update profile
    update_resp = client.patch("/api/v1/users/me", 
        json={"full_name": "Updated Name"},
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert update_resp.status_code == 200
    
    # Logout
    logout_resp = client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {access_token}"})
    assert logout_resp.status_code == 200
```

- [ ] **步骤2：运行集成测试**

运行：`pytest tests/test_integration.py -v`
预期：PASS

- [ ] **步骤3：Commit**

```bash
git add tests/test_integration.py
git commit -m "test: add inte
