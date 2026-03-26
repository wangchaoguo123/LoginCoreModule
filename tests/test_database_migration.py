import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from logincore.models import Base, User, AuditLog
from datetime import datetime

def test_database_tables_exist(session):
    """验证所有数据库表已创建"""
    inspector = inspect(session.bind)
    
    existing_tables = inspector.get_table_names()
    
    assert "users" in existing_tables
    assert "audit_logs" in existing_tables
    assert "roles" in existing_tables
    assert "permissions" in existing_tables
    assert "user_roles" in existing_tables
    assert "role_permissions" in existing_tables

def test_user_table_structure(session):
    """验证 users 表结构"""
    inspector = inspect(session.bind)
    columns = {col['name']: col for col in inspector.get_columns('users')}
    
    assert 'id' in columns
    assert 'username' in columns
    assert 'email' in columns
    assert 'hashed_password' in columns
    assert 'full_name' in columns
    assert 'status' in columns
    assert 'failed_login_attempts' in columns
    assert 'last_login_at' in columns
    assert 'created_at' in columns
    assert 'updated_at' in columns
    
    assert columns['id']['primary_key'] == 1

def test_role_table_structure(session):
    """验证 roles 表结构"""
    inspector = inspect(session.bind)
    columns = {col['name']: col for col in inspector.get_columns('roles')}
    
    assert 'id' in columns
    assert 'name' in columns
    assert 'description' in columns
    assert 'created_at' in columns
    
    assert columns['id']['primary_key'] == 1

def test_permission_table_structure(session):
    """验证 permissions 表结构"""
    inspector = inspect(session.bind)
    columns = {col['name']: col for col in inspector.get_columns('permissions')}
    
    assert 'id' in columns
    assert 'name' in columns
    assert 'resource' in columns
    assert 'action' in columns
    assert 'description' in columns
    assert 'created_at' in columns
    
    assert columns['id']['primary_key'] == 1

def test_user_roles_association_table(session):
    """验证 user_roles 关联表结构"""
    inspector = inspect(session.bind)
    columns = {col['name']: col for col in inspector.get_columns('user_roles')}
    
    assert 'user_id' in columns
    assert 'role_id' in columns
    
    foreign_keys = inspector.get_foreign_keys('user_roles')
    assert any(fk['constrained_columns'] == ['user_id'] for fk in foreign_keys)
    assert any(fk['constrained_columns'] == ['role_id'] for fk in foreign_keys)

def test_role_permissions_association_table(session):
    """验证 role_permissions 关联表结构"""
    inspector = inspect(session.bind)
    columns = {col['name']: col for col in inspector.get_columns('role_permissions')}
    
    assert 'role_id' in columns
    assert 'permission_id' in columns
    
    foreign_keys = inspector.get_foreign_keys('role_permissions')
    assert any(fk['constrained_columns'] == ['role_id'] for fk in foreign_keys)
    assert any(fk['constrained_columns'] == ['permission_id'] for fk in foreign_keys)

def test_audit_log_table_structure(session):
    """验证 audit_logs 表结构"""
    inspector = inspect(session.bind)
    columns = {col['name']: col for col in inspector.get_columns('audit_logs')}
    
    assert 'id' in columns
    assert 'user_id' in columns
    assert 'action' in columns
    assert 'resource' in columns
    assert 'ip_address' in columns
    assert 'user_agent' in columns
    assert 'details' in columns
    assert 'created_at' in columns
    
    assert columns['id']['primary_key'] == 1

def test_create_user_with_role(session):
    """测试创建用户并分配角色"""
    from logincore.models import User, Role, UserStatus
    
    role = Role(name="admin", description="Administrator role")
    session.add(role)
    session.commit()
    
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password="hashed",
        status=UserStatus.ACTIVE
    )
    user.roles.append(role)
    session.add(user)
    session.commit()
    
    assert user.id is not None
    assert len(user.roles) == 1
    assert user.roles[0].name == "admin"

def test_role_permission_assignment(session):
    """测试角色权限分配"""
    from logincore.models import Role, Permission
    
    permission = Permission(
        name="user:read",
        resource="user",
        action="read",
        description="Read user data"
    )
    session.add(permission)
    session.commit()
    
    role = Role(name="admin", description="Administrator role")
    role.permissions.append(permission)
    session.add(role)
    session.commit()
    
    assert len(role.permissions) == 1
    assert role.permissions[0].name == "user:read"
