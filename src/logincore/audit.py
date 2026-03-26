from sqlalchemy.orm import Session
from logincore.models import AuditLog
from typing import Optional
import json


class AuditLogger:
    """
    审计日志记录器
    
    负责记录用户操作、安全事件、权限检查等审计信息
    """
    def __init__(self, session: Session):
        self.session = session
    
    def log_login(self, user_id: int, ip_address: Optional[str] = None, user_agent: Optional[str] = None):
        """
        记录成功登录
        
        Args:
            user_id: 用户 ID
            ip_address: 客户端 IP 地址
            user_agent: 用户代理（User-Agent）
        """
        log = AuditLog(
            user_id=user_id,
            action="login",
            resource="auth",
            ip_address=ip_address,
            user_agent=user_agent,
            details=json.dumps({"success": True})
        )
        self.session.add(log)
    
    def log_logout(self, user_id: int, ip_address: Optional[str] = None):
        """
        记录登出
        
        Args:
            user_id: 用户 ID
            ip_address: 客户端 IP 地址
        """
        log = AuditLog(
            user_id=user_id,
            action="logout",
            resource="auth",
            ip_address=ip_address,
            details=json.dumps({"success": True})
        )
        self.session.add(log)
    
    def log_failed_login(self, username: str, ip_address: Optional[str] = None, reason: str = "unknown"):
        """
        记录失败登录
        
        Args:
            username: 用户名或邮箱
            ip_address: 客户端 IP 地址
            reason: 失败原因（user_not_found, invalid_password, user_locked）
        """
        log = AuditLog(
            user_id=None,
            action="failed_login",
            resource="auth",
            ip_address=ip_address,
            details=json.dumps({
                "username": username,
                "reason": reason
            })
        )
        self.session.add(log)
    
    def log_password_reset(self, user_id: int, ip_address: Optional[str] = None):
        """
        记录密码重置
        
        Args:
            user_id: 用户 ID
            ip_address: 客户端 IP 地址
        """
        log = AuditLog(
            user_id=user_id,
            action="password_reset",
            resource="account",
            ip_address=ip_address,
            details=json.dumps({"success": True})
        )
        self.session.add(log)
    
    def log_profile_update(self, user_id: int, changes: dict, ip_address: Optional[str] = None):
        """
        记录资料更新
        
        Args:
            user_id: 用户 ID
            changes: 更新的字段字典
            ip_address: 客户端 IP 地址
        """
        log = AuditLog(
            user_id=user_id,
            action="profile_update",
            resource="account",
            ip_address=ip_address,
            details=json.dumps({"changes": changes})
        )
        self.session.add(log)
    
    def log_permission_denied(self, user_id: int, resource: str, action: str, ip_address: Optional[str] = None):
        """
        记录权限拒绝
        
        Args:
            user_id: 用户 ID
            resource: 资源名称
            action: 操作类型
            ip_address: 客户端 IP 地址
        """
        log = AuditLog(
            user_id=user_id,
            action="permission_denied",
            resource=resource,
            ip_address=ip_address,
            details=json.dumps({
                "action": action,
                "reason": "insufficient_permissions"
            })
        )
        self.session.add(log)
    
    def log_permission_check(self, user_id: int, resource: str, action: str, granted: bool, ip_address: Optional[str] = None):
        """
        记录权限检查结果
        
        Args:
            user_id: 用户 ID
            resource: 资源名称
            action: 操作类型
            granted: 是否授权
            ip_address: 客户端 IP 地址
        """
        log = AuditLog(
            user_id=user_id,
            action="permission_check",
            resource=resource,
            ip_address=ip_address,
            details=json.dumps({
                "action": action,
                "granted": granted
            })
        )
        self.session.add(log)
