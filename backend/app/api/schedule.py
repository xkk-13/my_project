from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_admin, get_current_user
from app.common.response import Response
from app.database import get_db
from app.models.user import User
from app.schemas.schedule import ScheduleCreateRequest, ScheduleUpdateRequest
from app.services import schedule_service

router = APIRouter(prefix="/schedule", tags=["课表相关的api接口"])


@router.post("", summary="新增课表")
def create_schedule(
    data: ScheduleCreateRequest,
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """新增课表（仅管理员）"""
    schedule = schedule_service.create_schedule(db, data)
    return Response.success(message="新增课表成功", data=schedule)


@router.get("", summary="获取课表列表（分页 + 筛选）")
def list_schedules(
    page: int = Query(1, ge=1, description="当前页码，从 1 开始"),
    size: int = Query(10, ge=1, le=100, description="每页数量，最大 100"),
    user_id: int | None = Query(None, gt=0, description="学生 ID"),
    course_id: int | None = Query(None, gt=0, description="课程 ID"),
    class_date: date | None = Query(None, description="上课日期"),
    period: str | None = Query(None, description="节次，如 1-2节"),
    keywords: str | None = Query(None, description="搜索关键词"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """分页查询课表列表，支持按学生、课程、日期、节次筛选及关键词搜索。
    管理员可查看所有学生课表；学生只能查看自己的课表。
    """
    # 学生角色强制只能查自己的课表
    if current_user.role != "admin":
        user_id = current_user.id

    result = schedule_service.list_schedule(
        db=db,
        page=page,
        size=size,
        user_id=user_id,
        course_id=course_id,
        class_date=class_date,
        period=period,
        keywords=keywords,
    )
    return Response.success(data=result)


@router.get("/{schedule_id}", summary="获取课表详情")
def get_schedule(
    schedule_id: Annotated[int, Path(gt=0, description="课表 ID")],
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """根据 ID 查询课表详情（仅管理员）"""
    schedule = schedule_service.get_schedule(db, schedule_id)
    return Response.success(data=schedule)


@router.put("/{schedule_id}", summary="更新课表")
def update_schedule(
    schedule_id: Annotated[int, Path(gt=0, description="课表 ID")],
    data: ScheduleUpdateRequest,
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """更新课表信息（仅管理员）"""
    schedule = schedule_service.update_schedule(db, schedule_id, data)
    return Response.success(message="更新课表成功", data=schedule)


@router.delete("/{schedule_id}", summary="删除课表")
def delete_schedule(
    schedule_id: Annotated[int, Path(gt=0, description="课表 ID")],
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """删除课表（仅管理员）"""
    schedule_service.delete_schedule(db, schedule_id)
    return Response.success(message="删除课表成功")
