from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from starlette.responses import JSONResponse

from app.common.exceptions import BusinessException
from app.common.response import Response
from app.schemas.auth import  RegisterRequest, LoginRequest
from app.api.dependencies.auth import DBSession
from app.services import  auth_service

router = APIRouter(prefix="/auth", tags=["权限验证"])

@router.post("/token")
def get_token(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DBSession,
):
    """Oauth获取标注的 token格式"""
    try:
        result = auth_service.login(
            data=LoginRequest(username=form.username, password=form.password),
            db=db,
        )
    except BusinessException as exc:
        return JSONResponse(
            status_code=400,
            content={"error": "非法授权", "error_description": exc.message},
        )
    # 返回信息
    return {"access_token": result.token, "token_type": "bearer"}

@router.post("/login",summary="用户登入")
def login(data: LoginRequest, db: DBSession):
    """登入"""
    result = auth_service.login(data,db)
    return Response.success(message="登入成功", data=result)

@router.post("/register",summary="注册用户")
def register(data: RegisterRequest, db: DBSession):
    """注册"""
    auth_service.register(data,db)
    return Response.success(message="注册成功")

