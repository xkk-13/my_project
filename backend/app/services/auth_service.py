import typing
from sqlalchemy.orm import Session
from app.common.exceptions import BusinessException
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest
from app.schemas.user import UserResponse
from app.utils.jwt import create_jwt_token
from app.utils.password import hash_password, verify_password


def login(data: LoginRequest, db: Session) -> LoginResponse:
    # 根据用户账号查询数据库
    user = db.query(User).filter(User.username == data.username).first()
    # 判断账号密码是否正确
    if not user or not verify_password(data.password, typing.cast(str, user.password)):
        raise BusinessException(message="账号或密码错误")
    # 判断账号状态
    if user.status != 1:
        raise BusinessException(message="账号已被禁用，请联系管理员")
    # 创建 token
    token = create_jwt_token(typing.cast(int, user.id))
    return LoginResponse(token=token, user=UserResponse.model_validate(user))


def register(data: RegisterRequest, db: Session) -> User:
    if len(data.username) < 3:
        raise BusinessException(message="账号长度不能少于 3 位")
    if len(data.password) < 6:
        raise BusinessException(message="密码长度不能少于 6 位")
    # 根据用户账号查询数据库
    user = db.query(User).filter(User.username == data.username).first()
    if user:
        raise BusinessException(message="账号已存在")
    user_model = User(
        username=data.username,
        password=hash_password(data.password),
        name=data.name or data.username,
        role="student",
        status=1,
    )
    db.add(user_model)
    db.commit()
    db.refresh(user_model)
    return user_model