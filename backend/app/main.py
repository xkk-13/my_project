import logging
from fastapi.exceptions import RequestValidationError
from fastapi import FastAPI
import uvicorn

from fastapi.middleware.cors import CORSMiddleware

from app.api import api
from app.models import *
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.common.exceptions import (
    BusinessException,
    handle_business_exception,
    handle_database_exception,
    handle_http_exception,
    handle_unexpected_exception,
    handle_validation_exception,
)
from app.config import settings
from app.database import Base, engine



logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("app")


app = FastAPI(
    title="校园课程助手api",
    description="基于大模型的校园查询与知识问答系统",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,  # type: ignore
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
        "http://localhost:5176",
        "http://127.0.0.1:5176",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 注册异常处理器
app.add_exception_handler(BusinessException, handle_business_exception)  # type: ignore
app.add_exception_handler(RequestValidationError, handle_validation_exception)  # type: ignore
app.add_exception_handler(SQLAlchemyError, handle_database_exception)  # type: ignore
app.add_exception_handler(StarletteHTTPException, handle_http_exception)  # type: ignore
app.add_exception_handler(Exception, handle_unexpected_exception)

app.include_router(api)

@app.get("/")
async def root():
    return {"code":200,"message":"欢迎使用校园课程助手后端！服务端正常运转中..."}

if __name__ == "__main__":
    # reload=True 表示你修改代码后，服务器会自动重启，不用每次都手动关掉重开
    uvicorn.run("main:app", host="127.0.0.1", port=8000)