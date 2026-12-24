from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.common.response import Response
from app.database import get_db
from app.models.user import User
from app.schemas.study_plan import (
    StudyPlanCreateRequest,
    StudyPlanUpdateRequest,
)
from app.services import study_plan_service

router = APIRouter(prefix="/study-plan", tags=["学习计划相关的api接口"])


@router.post("", summary="新增学习计划")
def create_study_plan(
    data: StudyPlanCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """当前登录学生新增自己的学习计划"""
    plan = study_plan_service.create_study_plan(db, current_user.id, data)
    return Response.success(message="新增学习计划成功", data=plan)


@router.get("", summary="获取学习计划列表")
def list_study_plans(
    page: int = Query(1, ge=1, description="当前页码，从 1 开始"),
    size: int = Query(10, ge=1, le=100, description="每页数量，最大 100"),
    status: int | None = Query(None, ge=0, le=2, description="状态：0进行中，1已完成，2已放弃"),
    keywords: str | None = Query(None, description="按标题或内容关键词搜索"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """当前登录学生查看自己的学习计划列表"""
    result = study_plan_service.list_study_plan(
        db=db,
        page=page,
        size=size,
        user_id=current_user.id,
        status=status,
        keywords=keywords,
    )
    return Response.success(data=result)


@router.get("/{plan_id}", summary="获取学习计划详情")
def get_study_plan(
    plan_id: Annotated[int, Path(gt=0, description="学习计划 ID")],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """当前登录学生查看自己的某个学习计划详情"""
    plan = study_plan_service.get_study_plan(db, plan_id, user_id=current_user.id)
    return Response.success(data=plan)


@router.put("/{plan_id}", summary="更新学习计划")
def update_study_plan(
    plan_id: Annotated[int, Path(gt=0, description="学习计划 ID")],
    data: StudyPlanUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """当前登录学生更新自己的学习计划"""
    plan = study_plan_service.update_study_plan(db, plan_id, data, user_id=current_user.id)
    return Response.success(message="更新学习计划成功", data=plan)


@router.delete("/{plan_id}", summary="删除学习计划")
def delete_study_plan(
    plan_id: Annotated[int, Path(gt=0, description="学习计划 ID")],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """当前登录学生删除自己的学习计划"""
    study_plan_service.delete_study_plan(db, plan_id, user_id=current_user.id)
    return Response.success(message="删除学习计划成功")
