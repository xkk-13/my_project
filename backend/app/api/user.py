from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies.auth import CurrentUser, AdminUser
from app.common.response import Response
from app.database import get_db
from app.schemas.user import (
    UserResponse,
    UserProfileUpdateRequest,
    PasswordUpdateRequest,
    UserAdminUpdateRequest,
    UserPageResponse,
)
from app.services import user_service

router = APIRouter(prefix="/user", tags=["用户信息"])


@router.get("/info")
def get_user_info(current_user: CurrentUser):
    """获取当前登入用户信息"""
    return Response.success(
        message="请求成功", data=UserResponse.model_validate(current_user)
    )


@router.put("/info")
def update_user_info(
    data: UserProfileUpdateRequest,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """修改当前登录用户信息"""
    result = user_service.update_profile(db, current_user, data.model_dump(exclude_unset=True))
    return Response.success(message="更新成功", data=result)


@router.put("/password")
def change_password(
    data: PasswordUpdateRequest,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """修改当前登录用户密码"""
    user_service.change_password(db, current_user, data.old_password, data.new_password)
    return Response.success(message="密码修改成功")


@router.get("/admin/list", summary="获取用户列表（管理员）")
def list_users(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    keywords: str | None = Query(None),
    _: AdminUser = ...,
    db: Session = Depends(get_db),
):
    """分页获取用户列表，仅管理员"""
    total, rows = user_service.list_users(db, page=page, size=size, keywords=keywords)
    items = [UserResponse.model_validate(row) for row in rows]
    return Response.success(
        data=UserPageResponse(total=total, page=page, size=size, items=items)
    )


@router.put("/admin/{user_id}", summary="更新用户信息（管理员）")
def admin_update_user(
    user_id: int,
    data: UserAdminUpdateRequest,
    _: AdminUser = ...,
    db: Session = Depends(get_db),
):
    """管理员更新用户信息"""
    user = user_service.get_user_by_id(db, user_id)
    result = user_service.update_user(db, user, data.model_dump(exclude_unset=True))
    return Response.success(message="更新成功", data=result)


@router.put("/admin/{user_id}/reset-password", summary="重置用户密码（管理员）")
def admin_reset_password(
    user_id: int,
    _: AdminUser = ...,
    db: Session = Depends(get_db),
):
    """管理员重置用户密码为 123456"""
    user = user_service.get_user_by_id(db, user_id)
    user_service.reset_password(db, user, "123456")
    return Response.success(message="密码已重置为 123456")
