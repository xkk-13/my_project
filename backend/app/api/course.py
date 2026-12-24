from sqlalchemy.orm import Session
from app.api.dependencies.auth import get_current_admin
from app.common.response import Response
from fastapi import APIRouter, Depends, Query,Path
from typing import Annotated
from app.database import get_db
from app.models.user import User
from app.schemas.course import CourseCreateRequest, CourseUpdateRequest
from app.services import course_service

# 导入你刚才写好的业务逻辑

router = APIRouter(
    prefix="/course",
    tags=["课程相关的api接口"]
)


@router.get("", summary="获取课程列表（分页+关键词搜索）")
def get_courses(
    page: int = Query(1, ge=1, description="当前页码，从1开始"),
    size: int = Query(10, ge=1, le=100, description="每页数量，最大100"),
    keywords: str | None = Query(None, max_length=50, description="搜索关键词"),
    db:Session = Depends(get_db)
) -> Response :
    """
       分页查询课程列表，支持按课程名称、代码、描述模糊搜索。
       - page: 页码，从 1 开始
       - size: 每页条数，最大 100
       - keywords: 可选搜索关键词
       """

    result = course_service.list_course(
        db=db,
        keywords=keywords,
        page=page,
        size=size,
    )
    return Response.success(
        data=result
    )



@router.post("", summary="新增课程")
def create_course(
    data: CourseCreateRequest,
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """新增一门课程（仅管理员）"""
    course = course_service.create_course(db, data)
    return Response.success(message="新增课程成功", data=course)

@router.put("/{course_id}", summary="更新课程")
def update_course(
    course_id: Annotated[int, Path(gt=0, description="课程ID")],
    data: CourseUpdateRequest,
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """更新课程信息（仅管理员）"""
    course = course_service.update_course(db, course_id, data)
    return Response.success(message="更新课程成功", data=course)


@router.delete("/{course_id}", summary="删除课程")
def delete_course(
    course_id: Annotated[int, Path(gt=0, description="课程ID")],
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """删除课程（仅管理员）"""
    course_service.delete_course(db, course_id)
    return Response.success(message="删除课程成功")
