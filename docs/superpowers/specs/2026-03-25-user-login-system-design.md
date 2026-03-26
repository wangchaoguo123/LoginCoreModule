# 用户登录管理系统 - 技术需求文档

## 一、项目概述

### 1.1 项目目标

开发一个完整的用户登录管理系统，实现用户注册、登录验证、JWT 令牌生成、密码加密存储、权限控制（管理员/普通用户）等核心功能。系统采用前后端分离架构，后端基于 FastAPI 提供 RESTful API，前端使用 PyQt 开发桌面客户端，数据存储使用 MySQL。

### 1.2 技术栈

- **后端框架：** FastAPI
- **数据库 ORM：** SQLAlchemy
- **密码加密：** bcrypt
- **JWT 认证：** PyJWT
- **数据库驱动：** PyMySQL
- **前端框架：** PyQt6
- **HTTP 客户端：** requests
- **数据库：** MySQL 8.0+

### 1.3 项目规模

- **预期用户规模：** 100-1000 用户（中等规模）
- **系统类型：** 独立管理客户端
- **部署方式：** 单服务器部署
- **JWT 有效期：** 24 小时

## 二、系统架构设计

### 2.1 整体架构

采用前后端分离架构，包含三个主要组件：

1. **后端服务**
   - 基于 FastAPI 框架
   - 提供 RESTful API
   - 功能包括：用户认证（注册、登录、登出）、用户管理（CRUD 操作）、权限验证（基于 JWT）、日志记录

2. **桌面客户端**
   - 基于 PyQt 框架
   - 功能包括：登录/注册界面、用户管理界面（管理员专用）、系统配置界面（管理员专用）、日志查看界面（管理员专用）

3. **MySQL 数据库**
   - 存储用户数据、操作日志、系统配置

### 2.2 目录结构

```
LoginCoreModule/
├── backend/                      # 后端服务
│   ├── app/
│   │   ├── api/                  # API 路由
│   │   │   ├── auth.py          # 认证相关
│   │   │   ├── users.py         # 用户管理
│   │   │   ├── logs.py          # 日志查询
│   │   │   └── config.py        # 系统配置

│   │   ├── core/                 # 核心功能
│   │   │   ├── security.py      # JWT 和密码
│   │   │   ├── config.py        # 配置管理
│   │   │   └── database.py      # 数据库连接
│   │   ├── models/               # SQLAlchemy 模型
│   │   ├── schemas/              # Pydantic schemas
│   │   └── main.py               # FastAPI 应用入口
│   └── scripts/                  # 数据库初始化脚本
│
├── frontend/                     # 桌面客户端
│   ├── main.py                   # 客户端入口
│   ├── ui/                       # UI 组件
│   │   ├── login_window.py
│   │   ├── main_window.py
│   │   └── admin_panel.py
│   ├── services/                 # API 调用封装
│   └── utils/                    # 工具函数
│
├── tests/                        # 测试
├── docs/                         # 文档
└── requirements.txt
```

## 三、数据库设计

### 3.1 用户表 (users)

```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role ENUM('admin', 'user') DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP NULL,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role)
);
```

**字段说明：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INT | 主键，自增 |
| username | VARCHAR(50) | 用户名，唯一索引 |
| email | VARCHAR(100) | 邮箱，唯一索引 |
| password_hash | VARCHAR(255) | bcrypt 加密的密码哈希 |
| full_name | VARCHAR(100) | 真实姓名 |
| role | ENUM('admin', 'user') | 角色（admin/user） |
| is_active | BOOLEAN | 账号状态 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |
| last_login_at | TIMESTAMP | 最后登录时间 |

### 3.2 操作日志表 (operation_logs)

```sql
CREATE TABLE operation_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    operation_type VARCHAR(50) NOT NULL,
    operation_detail TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_operation_type (operation_type),
    INDEX idx_created_at (created_at)
);
```

**字段说明：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INT | 主键，自增 |
| user_id | INT | 操作用户 ID，外键 |
| operation_type | VARCHAR(50) | 操作类型（login, logout, create_user, update_user, delete_user 等） |
| operation_detail | TEXT | 操作详情（JSON 格式） |
| ip_address | VARCHAR(45) | 客户端 IP |
| user_agent | TEXT | 客户端信息 |
| created_at | TIMESTAMP | 操作时间 |

### 3.3 系统配置表 (system_config)

```sql
CREATE TABLE system_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    config_key VARCHAR(100) UNIQUE NOT NULL,
    config_value TEXT NOT NULL,
    description VARCHAR(255),
    updated_by INT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_config_key (config_key)
);
```

**字段说明：**

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INT | 主键，自增 |
| config_key | VARCHAR(100) | 配置键，唯一索引 |
| config_value | TEXT | 配置值 |
| description | VARCHAR(255) | 配置描述 |
| updated_by | INT | 更新者 ID，外键 |
| updated_at | TIMESTAMP | 更新时间 |

**初始配置项：**

| 配置键 | 默认值 | 说明 |
|--------|--------|------|
| password_min_length | 6 | 密码最小长度 |
| password_require_uppercase | true | 是否要求大写字母 |
| password_require_numbers | true | 是否要求数字 |
| session_timeout_hours | 24 | 会话超时小时数 |
| max_login_attempts | 5 | 最大登录尝试次数 |
| lockout_duration_minutes | 30 | 账号锁定时长（分钟） |

## 四、API 设计

### 4.1 认证相关 API

#### 4.1.1 用户注册

**接口信息：**

- **请求方式：** POST
- **请求路径：** `/api/v1/auth/register`
- **权限：** 公开
- **Content-Type：** application/json

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | string | 是 | 用户名（3-50 个字符） |
| email | string | 是 | 邮箱地址 |
| password | string | 是 | 密码（需符合密码策略） |
| full_name | string | 否 | 真实姓名 |

**请求示例：**

```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "Test123",
  "full_name": "测试用户"
}
```

**响应示例：**

```json
{
  "message": "注册成功",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "role": "user"
  }
}
```

#### 4.1.2 用户登录

**接口信息：**

- **请求方式：** POST
- **请求路径：** `/api/v1/auth/login`
- **权限：** 公开
- **Content-Type：** application/json

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | string | 是 | 用户名 |
| password | string | 是 | 密码 |

**请求示例：**

```json
{
  "username": "admin",
  "password": "Admin123"
}
```

**响应示例：**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": 1,
    "username": "admin",
    "email": "admin@system.com",
    "role": "admin",
    "full_name": "System Administrator"
  }
}
```

#### 4.1.3 用户登出

**接口信息：**

- **请求方式：** POST
- **请求路径：** `/api/v1/auth/logout`
- **权限：** 需要认证
- **请求头：** `Authorization: Bearer {token}`

**响应示例：**

```json
{
  "message": "登出成功"
}
```

#### 4.1.4 获取当前用户信息

**接口信息：**

- **请求方式：** GET
- **请求路径：** `/api/v1/auth/me`
- **权限：** 需要认证
- **请求头：** `Authorization: Bearer {token}`

**响应示例：**

```json
{
  "id": 1,
  "username": "admin",
  "email": "admin@system.com",
  "full_name": "System Administrator",
  "role": "admin",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-15T12:00:00Z",
  "last_login_at": "2024-01-15T14:30:00Z"
}
```

### 4.2 用户管理 API（管理员专用）

#### 4.2.1 获取用户列表

**接口信息：**

- **请求方式：** GET
- **请求路径：** `/api/v1/users`
- **权限：** 需要管理员
- **请求头：** `Authorization: Bearer {token}`

**查询参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| page | integer | 否 | 页码（默认 1） |
| size | integer | 否 | 每页数量（默认 20） |
| search | string | 否 | 搜索关键词（用户名/邮箱） |
| role | string | 否 | 角色筛选（admin/user） |
| is_active | boolean | 否 | 状态筛选 |

**响应示例：**

```json
{
  "total": 100,
  "page": 1,
  "size": 20,
  "users": [
    {
      "id": 1,
      "username": "admin",
      "email": "admin@system.com",
      "full_name": "System Administrator",
      "role": "admin",
      "is_active": true,
      "created_at": "2024-01-01T00:00:00Z",
      "last_login_at": "2024-01-15T14:30:00Z"
    }
  ]
}
```

#### 4.2.2 获取单个用户详情

**接口信息：**

- **请求方式：** GET
- **请求路径：** `/api/v1/users/{user_id}`
- **权限：** 需要管理员
- **请求头：** `Authorization: Bearer {token}`

#### 4.2.3 创建用户

**接口信息：**

- **请求方式：** POST
- **请求路径：** `/api/v1/users`
- **权限：** 需要管理员
- **Content-Type：** application/json

**请求参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | string | 是 | 用户名 |
| email | string | 是 | 邮箱 |
| password | string | 是 | 密码 |
| full_name | string | 否 | 真实姓名 |
| role | string | 否 | 角色（admin/user，默认 user） |

#### 4.2.4 更新用户信息

**接口信息：**

- **请求方式：** PUT
- **请求路径：** `/api/v1/users/{user_id}`
- **权限：** 需要管理员
- **Content-Type：** application/json

**请求参数（所有字段可选）：**

| 参数名 | 类型 | 说明 |
|--------|------|------|
| email | string | 邮箱 |
| full_name | string | 真实姓名 |
| role | string | 角色（admin/user） |
| is_active | boolean | 账号状态 |
| password | string | 重置密码 |

#### 4.2.5 删除用户

**接口信息：**

- **请求方式：** DELETE
- **请求路径：** `/api/v1/users/{user_id}`
- **权限：** 需要管理员

### 4.3 日志查询 API（管理员专用）

#### 4.3.1 获取操作日志

**接口信息：**

- **请求方式：** GET
- **请求路径：** `/api/v1/logs`
- **权限：** 需要管理员
- **请求头：** `Authorization: Bearer {token}`

**查询参数：**

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| page | integer | 否 | 页码（默认 1） |
| size | integer | 否 | 每页数量（默认 20） |
| user_id | integer | 否 | 用户 ID 筛选 |
| operation_type | string | 否 | 操作类型筛选 |
| start_date | string | 否 | 开始日期（ISO 8601 格式） |
| end_date | string | 否 | 结束日期（ISO 8601 格式） |

**响应示例：**

```json
{
  "total": 500,
  "page": 1,
  "size": 20,
  "logs": [
    {
      "id": 1,
      "user_id": 1,
      "username": "admin",
      "operation_type": "login",
      "operation_detail": {"ip": "192.168.1.1"},
      "ip_address": "192.168.1.1",
      "user_agent": "Mozilla/5.0...",
      "created_at": "2024-01-15T14:30:00Z"
    }
  ]
}
```

### 4.4 系统配置 API（管理员专用）

#### 4.4.1 获取系统配置

**接口信息：**

- **请求方式：** GET
- **请求路径：** `/api/v1/config`
- **权限：** 需要管理员
- **请求头：** `Authorization: Bearer {token}`

**响应示例：**

```json
{
  "password_min_length": 6,
  "password_require_uppercase": true,
  "password_require_numbers": true,
  "session_timeout_hours": 24,
  "max_login_attempts": 5,
  "lockout_duration_minutes": 30
}
```

#### 4.4.2 更新系统配置

**接口信息：**

- **请求方式：** PUT
- **请求路径：** `/api/v1/config`
- **权限：** 需要管理员
- **Content-Type：** application/json

**请求参数（所有字段可选）：**

| 参数名 | 类型 | 说明 |
|--------|------|------|
| password_min_length | integer | 密码最小长度 |
| password_require_uppercase | boolean | 是否要求大写字母 |
| password_require_numbers | boolean | 是否要求数字 |
| session_timeout_hours | integer | 会话超时小时数 |
| max_login_attempts | integer | 最大登录尝试次数 |
| lockout_duration_minutes | integer | 账号锁定时长（分钟） |

### 4.5 JWT Payload 结构

```json
{
  "sub": "user_id",
  "username": "string",
  "role": "admin|user",
  "iat": 1234567890,
  "exp": 1234567890
}
```

### 4.6 错误响应格式

```json
{
  "error": "错误类型",
  "message": "详细错误信息",
  "detail": {}
}
```

### 4.7 常见错误码

| 错误码 | HTTP 状态码 | 说明 |
|--------|------------|------|
| `invalid_request` | 400 | 请求参数无效 |
| `user_already_exists` | 400 | 用户已存在 |
| `invalid_credentials` | 401 | 凭证无效 |
| `token_expired` | 401 | Token 已过期 |
| `permission_denied` | 403 | 权限不足 |
| `user_not_found` | 404 | 用户不存在 |
| `internal_server_error` | 500 | 服务器内部错误 |

## 五、桌面客户端设计

### 5.1 登录窗口

**窗口特性：**

- 居中显示，固定大小（400×500）
- 包含：Logo、用户名输入框、密码输入框、登录按钮、注册按钮

**功能：**

- 表单验证（非空检查）
- 调用登录 API
- 保存 JWT token 到本地（可选加密存储）
- 登录成功后显示主窗口
- 错误提示（用户名/密码错误、网络错误等）

### 5.2 注册对话框

**窗口特性：**

- 模态对话框（300×400）
- 包含：用户名、邮箱、密码、确认密码、真实姓名（可选）、注册按钮

**功能：**

- 实时密码强度检测
- 邮箱格式验证
- 密码一致性检查
- 调用注册 API
- 成功后自动登录或返回登录窗口

### 5.3 主窗口

**窗口特性：**

- 可调整大小（最小 800×600）
- 菜单栏：文件（退出）、用户（个人信息、登出）、帮助（关于）

**根据角色显示不同内容：**

**普通用户视图：**

显示用户基本信息（用户名、邮箱、角色、注册时间、最后登录时间）

**管理员视图：**

包含三个主要面板：用户管理、日志查看、系统配置

### 5.4 用户管理面板（管理员）

**功能：**

- 用户列表展示（表格形式）
- 搜索功能（按用户名、邮箱）
- 筛选功能（按角色、状态）
- 分页显示
- 新增用户
- 编辑用户（双击行或点击编辑按钮）
- 删除用户
- 批量操作（批量启用/禁用）

**表格列：**

- ID
- 用户名
- 邮箱
- 真实姓名
- 角色
- 状态
- 创建时间
- 最后登录
- 操作（编辑/删除）

### 5.5 日志查看面板（管理员）

**功能：**

- 日志列表展示（表格）
- 搜索功能（按用户名、操作类型）
- 时间范围筛选
- 分页显示
- 导出日志（CSV/Excel）
- 日志详情查看

### 5.6 系统配置面板（管理员）

**功能：**

- 密码策略配置
  - 最小长度
  - 是否要求大写字母
  - 是否要求数字
- 会话配置
  - 超时时间
- 安全配置
  - 最大登录尝试次数
  - 账号锁定时长
- 保存配置
- 重置为默认值

### 5.7 客户端架构

```python
# frontend/main.py
class LoginApp(QApplication):
    def __init__(self):
        self.api_client = APIClient()  # API 调用封装
        self.token_store = TokenStore()  # Token 存储
        self.current_user = None

# frontend/services/api_client.py
class APIClient:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()

    def set_token(self, token):
        self.session.headers.update({
            'Authorization': f'Bearer {token}'
        })

    def login(self, username, password):
        return self.post('/api/v1/auth/login', ...)

    def register(self, username, email, password):
        return self.post('/api/v1/auth/register', ...)

    def get_users(self, page, size, **filters):
        return self.get('/api/v1/users', params={...})
```

### 5.8 状态管理

- **Token 存储：** 使用 QSettings 或加密文件存储
- **当前用户信息：** 内存中保存，登录成功后更新
- **自动登录：** 保存 token，下次启动时自动登录
- **会话超时处理：** 捕获 401 错误，跳转到登录窗口

## 六、安全设计

### 6.1 密码安全

```python
import bcrypt
from datetime import datetime, timedelta

def hash_password(password: str) -> str:
    """使用 bcrypt 哈希密码"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

def validate_password_strength(password: str, config: dict) -> tuple[bool, str]:
    """验证密码强度"""
    if len(password) < config.get('password_min_length', 6):
        return False, f"密码长度不能少于 {config['password_min_length']} 位"

    if config.get('password_require_uppercase', True):
        if not any(c.isupper() for c in password):
            return False, "密码必须包含大写字母"

    if config.get('password_require_numbers', True):
        if not any(c.isdigit() for c in password):
            return False, "密码必须包含数字"

    return True, "密码验证通过"
```

### 6.2 JWT 安全

```python
# JWT 配置
JWT_SECRET_KEY = "your-secret-key-change-in-production"  # 生产环境使用环境变量
JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 24 * 60  # 24 小时

def create_access_token(data: dict) -> str:
    """创建 JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

def decode_token(token: str) -> dict:
    """解码 JWT token"""
    return jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
```

### 6.3 权限控制

使用依赖注入实现权限控制：

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """获取当前用户"""
    try:
        payload = decode_token(credentials.credentials)
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="无效的凭证")
    except JWTError:
        raise HTTPException(status_code=401, detail="无效的凭证")

    user = db.query.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="用户不存在或已被禁用")

    return user

async def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前管理员用户"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="权限不足，需要管理员权限"
        )
    return current_user
```

### 6.4 安全防护措施

1. **SQL 注入防护**
   - 使用 SQLAlchemy ORM，自动防止 SQL 注入
   - 禁止使用原始 SQL 语句
   - 使用参数化查询（如需要）

2. **跨站请求伪造（CSRF）**
   - 使用 JWT Bearer Token，不需要 CSRF 保护
   - 敏感操作验证用户身份

3. **登录尝试限制**
   - 记录登录失败次数
   - 超过最大尝试次数后锁定账号
   - 设置锁定时长

4. **密码策略**
   - 最小长度限制
   - 要求包含大写字母和数字
   - 可通过系统配置调整

## 七、部署和运维

### 7.1 依赖配置

#### 后端依赖

```txt
# backend/requirements.txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
pymysql==1.1.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
```

#### 前端依赖

```txt
# frontend/requirements.txt
PyQt6==6.6.1
requests==2.31.0
pytest==7.4.3
pytest-qt==4.2.0
```

### 7.2 环境变量配置

```bash
# .env 文件（后端）
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/login_system
JWT_SECRET_KEY=your-super-secret-key-change-in-production
API_HOST=0.0.0.0
API_PORT=8000

# .env 文件（前端）
API_BASE_URL=http://localhost:8000
```

### 7.3 数据库初始化

初始化脚本需要完成以下任务：

1. 创建数据库表结构
2. 创建默认管理员账号（admin / Admin123）
3. 初始化系统配置项

### 7.4 启动命令

**后端启动：**

```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**前端启动：**

```bash
cd frontend
python main.py
```

### 7.5 API 文档

FastAPI 自动生成交互式 API 文档：

- **Swagger UI：** http://localhost:8000/docs
- **ReDoc：** http://localhost:8000/redoc

### 7.6 性能优化建议

1. **数据库优化**
   - 为常用查询字段添加索引
   - 使用连接池（SQLAlchemy 的 create_engine 默认已支持）
   - 定期清理旧日志（如保留 90 天）

2. **API 优化**
   - 实现分页查询
   - 使用异步数据库操作（SQLAlchemy 2.0+ 支持）

### 7.7 备份策略

1. **数据库备份**
   ```bash
   # 每日备份
   mysqldump -u user -p login_system > backup_$(date +%Y%m%d).sql
   ```

2. **配置文件备份**
   - 定期备份 .env 文件
   - 版本控制配置文件（注意敏感信息加密）

## 八、测试策略

### 8.1 后端测试

**测试覆盖率目标：> 80%**

**测试内容：**

- 单元测试：认证逻辑、密码验证、权限检查
- 集成测试：API 端点测试
- 安全测试：SQL 注入、XSS、权限绕过

### 8.2 前端测试

**使用 pytest-qt**

**测试内容：**

- UI 组件测试
- API 调用测试
- 用户交互流程测试

### 8.3 集成测试

**完整用户流程测试：**

1. 管理员登录
2. 创建用户
3. 新用户登录
4. 查看用户信息
5. 用户登出
6. 管理员删除用户

## 九、开发规范

### 9.1 代码规范

- 遵循 PEP 8 规范
- 使用类型注解
- 编写函数文档字符串

### 9.2 Git 提交规范

使用中文提交信息：

```
feat: 添加用户注册功能
fix: 修复密码验证逻辑错误
docs: 更新 API 文档
style: 代码格式调整
refactor: 重构权限验证模块
test: 添加用户登录测试
chore: 更新依赖版本
```

### 9.3 分支管理

- `main`：主分支，稳定版本
- `develop`：开发分支
- `feature/*`：功能分支
- `bugfix/*`：修复分支
