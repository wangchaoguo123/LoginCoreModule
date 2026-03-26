class LoginCoreError(Exception):
    """
    登录核心错误基类
    
    所有自定义错误都应该继承此类
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class InvalidCredentialsError(LoginCoreError):
    """无效凭证错误"""
    pass


class UserNotFoundError(LoginCoreError):
    """用户不存在错误"""
    pass


class DuplicateUserError(LoginCoreError):
    """重复用户错误"""
    pass


class UserLockedError(LoginCoreError):
    """用户被锁定错误"""
    pass


class PermissionDeniedError(LoginCoreError):
    """权限不足错误"""
    pass


class InvalidTokenError(LoginCoreError):
    """无效 token 错误"""
    pass


class ExpiredTokenError(LoginCoreError):
    """token 已过期错误"""
    pass


class ValidationError(LoginCoreError):
    """数据验证错误"""
    pass


class DatabaseError(LoginCoreError):
    """数据库错误"""
    pass

class DuplicateUserError(LoginCoreError):
    pass

class InvalidCredentialsError(LoginCoreError):
    pass

class UserLockedError(LoginCoreError):
    pass

class InvalidTokenError(LoginCoreError):
    pass
