from datetime import date
from typing import Any, cast
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.common.exceptions import BusinessException
from app.models.schedule import Schedule
from app.models.user import User
from app.models.course import Course
from app.schemas.schedule import (
    ScheduleCreateRequest,
    ScheduleUpdateRequest,
    ScheduleResponse,
    SchedulePageResponse,
)


# =========================================================
# 内部辅助函数
# =========================================================

def _get_user(db: Session, user_id: int) -> User:
    user = cast(User | None, db.get(User, user_id))
    if not user:
        raise BusinessException(message="学生不存在")
    if user.status != 1:
        raise BusinessException(message="该学生账号已被禁用")
    return user


def _get_course(db: Session, course_id: int) -> Course:
    course = cast(Course | None, db.get(Course, course_id))
    if not course:
        raise BusinessException(message="课程不存在")
    if course.status != 1:
        raise BusinessException(message="该课程已被禁用")
    return course


def _check_student_conflict(
    db: Session,
    user_id: int,
    class_date: date,
    period: str,
    exclude_id: int | None = None,
) -> None:
    """同一学生同一天同一节次不能重复排课"""
    query = db.query(Schedule).filter(
        Schedule.user_id == user_id,
        Schedule.class_date == class_date,
        Schedule.period == period,
    )
    if exclude_id is not None:
        query = query.filter(Schedule.id != exclude_id)

    if query.first():
        raise BusinessException(message="该学生在此时段已有课程安排")


def _check_location_conflict(
    db: Session,
    location: str | None,
    class_date: date,
    period: str,
    exclude_id: int | None = None,
) -> None:
    """同一地点同一时间不能排两门课"""
    if not location:
        return

    query = db.query(Schedule).filter(
        Schedule.location == location,
        Schedule.class_date == class_date,
        Schedule.period == period,
    )
    if exclude_id is not None:
        query = query.filter(Schedule.id != exclude_id)

    if query.first():
        raise BusinessException(message="该时段实验室已满，请换个时间")


def _build_schedule_response(
    schedule: Schedule,
    username: str,
    user_name: str,
    course_name: str,
) -> ScheduleResponse:
    return ScheduleResponse(
        id=schedule.id,
        user_id=schedule.user_id,
        username=username,
        user_name=user_name,
        class_date=schedule.class_date,
        period=schedule.period,
        course_id=schedule.course_id,
        course_name=course_name,
        location=schedule.location,
    )


# =========================================================
# 创建课表
# =========================================================

def create_schedule(db: Session, data: ScheduleCreateRequest) -> ScheduleResponse:
    """管理员新增课表"""
    user = _get_user(db, data.user_id)
    course = _get_course(db, data.course_id)

    location = data.location.strip() if isinstance(data.location, str) else None
    location = location or None

    _check_student_conflict(
        db,
        user_id=data.user_id,
        class_date=data.class_date,
        period=data.period,
    )
    _check_location_conflict(
        db,
        location=location,
        class_date=data.class_date,
        period=data.period,
    )

    schedule = Schedule(
        user_id=data.user_id,
        class_date=data.class_date,
        period=data.period,
        course_id=data.course_id,
        location=location,
    )

    try:
        db.add(schedule)
        db.commit()
        db.refresh(schedule)
    except IntegrityError:
        db.rollback()
        raise BusinessException(message="该学生在此时段已有课程安排")
    except Exception:
        db.rollback()
        raise

    return _build_schedule_response(
        schedule=schedule,
        username=user.username,
        user_name=user.name,
        course_name=course.name,
    )


# =========================================================
# 课表列表（分页 + 筛选）
# =========================================================

def list_schedule(
    db: Session,
    page: int = 1,
    size: int = 10,
    user_id: int | None = None,
    course_id: int | None = None,
    class_date: date | None = None,
    period: str | None = None,
    keywords: str | None = None,
) -> SchedulePageResponse:
    """分页查询课表，联表带出学生账号、姓名、课程名，mcp工具使用"""

    base_query = (
        db.query(Schedule)
        .join(User, Schedule.user_id == User.id)
        .join(Course, Schedule.course_id == Course.id)
    )

    if user_id is not None:
        base_query = base_query.filter(Schedule.user_id == user_id)

    if course_id is not None:
        base_query = base_query.filter(Schedule.course_id == course_id)

    if class_date is not None:
        base_query = base_query.filter(Schedule.class_date == class_date)

    if period:
        base_query = base_query.filter(Schedule.period == period.strip())

    if keywords:
        clean_kw = keywords.strip()
        if clean_kw:
            kw = f"%{clean_kw}%"
            base_query = base_query.filter(
                or_(
                    User.username.ilike(kw),
                    User.name.ilike(kw),
                    Course.name.ilike(kw),
                    Course.code.ilike(kw),
                    Schedule.location.ilike(kw),
                )
            )

    total = base_query.distinct().count()

    rows = (
        base_query.with_entities(
            Schedule,
            User.username,
            User.name.label("user_name"),
            Course.name.label("course_name"),
        )
        .order_by(Schedule.class_date.desc(), Schedule.id.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    items = [
        _build_schedule_response(
            schedule=row[0],
            username=row[1],
            user_name=row[2],
            course_name=row[3],
        )
        for row in rows
    ]

    return SchedulePageResponse(
        total=total,
        page=page,
        size=size,
        items=items,
    )


# =========================================================
# 课表详情
# =========================================================

def get_schedule(db: Session, schedule_id: int) -> ScheduleResponse:
    """查询单个课表详情"""
    row = (
        db.query(
            Schedule,
            User.username,
            User.name.label("user_name"),
            Course.name.label("course_name"),
        )
        .join(User, Schedule.user_id == User.id)
        .join(Course, Schedule.course_id == Course.id)
        .filter(Schedule.id == schedule_id)
        .first()
    )

    if not row:
        raise BusinessException(message="课表记录不存在")

    return _build_schedule_response(
        schedule=row[0],
        username=row[1],
        user_name=row[2],
        course_name=row[3],
    )


# =========================================================
# 更新课表
# =========================================================

def update_schedule(
    db: Session,
    schedule_id: int,
    data: ScheduleUpdateRequest,
) -> ScheduleResponse:
    """管理员更新课表（局部更新）"""
    schedule = cast(Schedule | None, db.get(Schedule, schedule_id))
    if not schedule:
        raise BusinessException(message="课表记录不存在")

    payload: dict[str, Any] = data.model_dump(exclude_unset=True)

    # 非空字段不允许显式传 None
    non_nullable_fields = {"user_id", "class_date", "period", "course_id"}
    for field in non_nullable_fields:
        if field in payload and payload[field] is None:
            raise BusinessException(message=f"{field} 不能为空")

    # 清洗字符串
    if "period" in payload:
        period = payload["period"].strip()
        if not period:
            raise BusinessException(message="节次不能为空")
        payload["period"] = period

    if "location" in payload:
        loc = payload["location"]
        if isinstance(loc, str):
            loc = loc.strip()
        payload["location"] = loc or None

    # 合并新旧值，用于校验冲突
    new_user_id = payload.get("user_id", cast(int, schedule.user_id))
    new_class_date = payload.get("class_date", cast(date, schedule.class_date))
    new_period = payload.get("period", cast(str, schedule.period))
    new_course_id = payload.get("course_id", cast(int, schedule.course_id))
    new_location = payload.get("location", cast(str | None, schedule.location))

    user = _get_user(db, new_user_id)
    course = _get_course(db, new_course_id)

    _check_student_conflict(
        db,
        user_id=new_user_id,
        class_date=new_class_date,
        period=new_period,
        exclude_id=schedule_id,
    )
    _check_location_conflict(
        db,
        location=new_location,
        class_date=new_class_date,
        period=new_period,
        exclude_id=schedule_id,
    )

    allowed_fields = {"user_id", "course_id", "class_date", "period", "location"}
    for field, value in payload.items():
        if field in allowed_fields:
            setattr(schedule, field, value)

    try:
        db.commit()
        db.refresh(schedule)
    except IntegrityError:
        db.rollback()
        raise BusinessException(message="该学生在此时段已有课程安排")
    except Exception:
        db.rollback()
        raise

    return _build_schedule_response(
        schedule=schedule,
        username=user.username,
        user_name=user.name,
        course_name=course.name,
    )


# =========================================================
# 删除课表
# =========================================================

def delete_schedule(db: Session, schedule_id: int) -> None:
    """删除课表"""
    schedule = cast(Schedule | None, db.get(Schedule, schedule_id))
    if not schedule:
        raise BusinessException(message="课表记录不存在")

    try:
        db.delete(schedule)
        db.commit()
    except Exception:
        db.rollback()
        raise


# =========================================================
# Agent 工具专用：返回 JSON 可序列化的 dict
# =========================================================

def list_schedule_dict(
    db: Session,
    page: int = 1,
    size: int = 10,
    user_id: int | None = None,
    course_id: int | None = None,
    class_date: date | None = None,
    period: str | None = None,
    keywords: str | None = None,
) -> dict[str, Any]:
    """list_schedule 的 dict 版本，供 Agent 工具调用。

    date 等字段会被转成字符串，方便大模型阅读。
    """
    result = list_schedule(
        db,
        page=page,
        size=size,
        user_id=user_id,
        course_id=course_id,
        class_date=class_date,
        period=period,
        keywords=keywords,
    )
    return result.model_dump(mode="json")


def get_schedule_dict(
    db: Session,
    schedule_id: int,
    user_id: int | None = None,
) -> dict[str, Any]:
    """get_schedule 的 dict 版本，供 Agent 工具调用。

    传入 user_id 时校验归属，防止学生通过 ID 查到别人的课表。
    """
    result = get_schedule(db, schedule_id)
    if user_id is not None and result.user_id != user_id:
        raise BusinessException(message="课表记录不存在")
    return result.model_dump(mode="json")


