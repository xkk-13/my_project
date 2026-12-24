import logging
import traceback
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

# 引入你写的泛型响应体
from app.common.response import Response

logger = logging.getLogger("app")


# ==========================================
# 1. 自定义业务异常基类
# ==========================================
class BusinessException(Exception):
    """自定义业务异常（用于主动抛出业务逻辑错误）"""

    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code
        super().__init__(self.message)


# ==========================================
# 2. 五大异常处理器
# ==========================================

async def handle_business_exception(request: Request, exc: BusinessException) -> JSONResponse:
    """处理自定义业务异常（如：实验室已满、余额不足）"""
    logger.warning(f"业务异常: {exc.message} | 路径: {request.method} {request.url.path}")
    # 业务异常通常返回 HTTP 200，前端根据 code 判断业务状态
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=Response.error(message=exc.message, code=exc.code).model_dump()
    )


async def handle_validation_exception(request: Request, exc: RequestValidationError) -> JSONResponse:
    """处理 Pydantic 参数校验异常（422）"""
    error_messages = []
    for error in exc.errors():
        # 提取字段名 (忽略 body/query 等前缀)
        field = ".".join([str(loc) for loc in error["loc"] if loc not in ("body", "query", "path")])
        msg = error["msg"]
        error_messages.append(f"[{field}] {msg}")

    full_msg = "参数校验失败: " + "; ".join(error_messages)
    logger.warning(f"参数校验失败: {full_msg} | 路径: {request.url.path}")

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=Response.error(message=full_msg, code=422).model_dump()
    )


async def handle_database_exception(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """处理数据库相关异常"""
    logger.error(f"数据库异常: {str(exc)} | 路径: {request.url.path}")

    # 精细化拦截：唯一键冲突（比如用户名重复）
    if isinstance(exc, IntegrityError):
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=Response.error(message="数据已存在或违反唯一性约束", code=4009).model_dump()
        )

    # 其他数据库错误，绝不能把报错内容抛给前端，防泄露表结构
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=Response.error(message="数据库繁忙，请稍后再试", code=500).model_dump()
    )


async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """处理 HTTP 异常（如 404 Not Found, 405 Method Not Allowed）"""
    logger.warning(f"HTTP异常: {exc.status_code} {exc.detail} | 路径: {request.url.path}")
    return JSONResponse(
        status_code=exc.status_code,
        content=Response.error(message=str(exc.detail), code=exc.status_code).model_dump()
    )


async def handle_unexpected_exception(request: Request, exc: Exception) -> JSONResponse:
    """处理未知异常（终极兜底，防系统崩溃）"""
    # 捕获完整堆栈信息，极其重要！
    error_trace = traceback.format_exc()
    logger.error(f"未捕获的致命异常: {error_trace} | 路径: {request.url.path}")

    # 就算报错，也要给前端返回标准的 Response 格式
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=Response.error(message="服务器发生未知错误，请联系管理员", code=500).model_dump()
    )


