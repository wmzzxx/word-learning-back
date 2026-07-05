"""
全局异常体系
- AppException: 业务异常基类，自动映射 HTTP 状态码
- 通过 FastAPI 全局异常处理器统一捕获，返回统一响应格式
"""


class AppException(Exception):
    """业务异常基类"""

    def __init__(self, code: int, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


# ===== 常用异常快捷类 =====

class NotFoundException(AppException):
    """资源不存在 (404)"""
    def __init__(self, resource: str = "资源"):
        super().__init__(code=1001, message=f"{resource} 不存在", status_code=404)


class UnauthorizedException(AppException):
    """未授权 (401)"""
    def __init__(self, message: str = "未授权访问"):
        super().__init__(code=1002, message=message, status_code=401)


class ForbiddenException(AppException):
    """无权限 (403)"""
    def __init__(self, message: str = "权限不足"):
        super().__init__(code=1003, message=message, status_code=403)


class ConflictException(AppException):
    """资源冲突 (409)，如用户名已存在"""
    def __init__(self, message: str = "资源已存在"):
        super().__init__(code=1004, message=message, status_code=409)


class ValidationException(AppException):
    """参数校验失败 (422)"""
    def __init__(self, message: str = "参数校验失败"):
        super().__init__(code=1005, message=message, status_code=422)


class RateLimitException(AppException):
    """请求过于频繁 (429)"""
    def __init__(self, message: str = "请求过于频繁，请稍后重试"):
        super().__init__(code=1006, message=message, status_code=429)


class ServiceUnavailableException(AppException):
    """服务不可用 (503)，如 AI 服务离线"""
    def __init__(self, message: str = "服务暂时不可用"):
        super().__init__(code=3001, message=message, status_code=503)
