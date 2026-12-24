from datetime import date
from typing import Any, cast

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.common.exceptions import BusinessException
from app.models.study_plan import StudyPlan
from app.models.user import User
from app.schemas.study_plan import (
    StudyPlanCreateRequest,
    StudyPlanUpdateRequest,
    StudyPlanResponse,
    StudyPlanPageResponse,
)


# =========================================================
# 内部辅助函数
# =========================================================

ALLOWED_STATUSES = {0, 1, 2}


def _get_user(db: Session, user_id: int) -> User:
    user = cast(User | None, db.get(User, user_id))
    if not user:
        raise BusinessException(message="用户不存在")
    if user.status != 1:
        raise BusinessException(message="该账号已被禁用")
    return user


def _get_plan(db: Session, plan_id: int) -> StudyPlan:
    plan = cast(StudyPlan | None, db.get(StudyPlan, plan_id))
    if not plan:
        raise BusinessException(message="学习计划不存在")
    return plan


def _check_owner(plan: StudyPlan, user_id: int | None) -> None:
    """如果传了 user_id，就校验是否只能操作自己的计划"""
    if user_id is not None and plan.user_id != user_id:
        raise BusinessException(message="无权操作他人的学习计划")


def _clean_text(text: str) -> str:
    """清洗并校验非空文本"""
    if text is None:
        raise BusinessException(message="文本不能为空")
    cleaned = text.strip()
    if not cleaned:
        raise BusinessException(message="文本不能为空")
    return cleaned


# =========================================================
# 新增学习计划
# =========================================================

def create_study_plan(
    db: Session,
    user_id: int,
    data: StudyPlanCreateRequest,
) -> StudyPlanResponse:
    """学生保存自己的学习计划"""
    _get_user(db, user_id)

    plan = StudyPlan(
        user_id=user_id,
        title=_clean_text(data.title),
        content=_clean_text(data.content),
        status=data.status,
        deadline=data.deadline,
    )

    try:
        db.add(plan)
        db.commit()
        db.refresh(plan)
    except IntegrityError:
        db.rollback()
        raise BusinessException(message="保存学习计划失败，请检查用户是否存在")
    except Exception:
        db.rollback()
        raise

    return StudyPlanResponse.model_validate(plan)


# =========================================================
# 学习计划列表（分页 + 关键词搜索）
# =========================================================

def list_study_plan(
    db: Session,
    page: int = 1,
    size: int = 10,
    user_id: int | None = None,
    status: int | None = None,
    keywords: str | None = None,
) -> StudyPlanPageResponse:
    """
    分页查询学习计划。
    - user_id: 普通学生查自己时传当前用户ID；管理员不传可查全部
    - status: 按状态筛选
    - keywords: 按标题或内容模糊搜索
    """
    query = db.query(StudyPlan)

    if user_id is not None:
        query = query.filter(StudyPlan.user_id == user_id)

    if status is not None:
        query = query.filter(StudyPlan.status == status)

    if keywords:
        clean_kw = keywords.strip()
        if clean_kw:
            kw = f"%{clean_kw}%"
            query = query.filter(
                (StudyPlan.title.ilike(kw)) | (StudyPlan.content.ilike(kw))
            )

    total = query.count()

    rows = (
        query.order_by(StudyPlan.id.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    items = [StudyPlanResponse.model_validate(row) for row in rows]

    return StudyPlanPageResponse(
        total=total,
        page=page,
        size=size,
        items=items,
    )


# =========================================================
# 学习计划详情
# =========================================================

def get_study_plan(
    db: Session,
    plan_id: int,
    user_id: int | None = None,
) -> StudyPlanResponse:
    """查询单个学习计划；传 user_id 时只允许看自己的"""
    plan = _get_plan(db, plan_id)
    _check_owner(plan, user_id)
    return StudyPlanResponse.model_validate(plan)


# =========================================================
# 更新学习计划
# =========================================================

def update_study_plan(
    db: Session,
    plan_id: int,
    data: StudyPlanUpdateRequest,
    user_id: int | None = None,
) -> StudyPlanResponse:
    """更新学习计划内容（局部更新）"""
    plan = _get_plan(db, plan_id)
    _check_owner(plan, user_id)

    payload: dict[str, Any] = data.model_dump(exclude_unset=True)

    # 清洗字符串字段
    if "title" in payload:
        if payload["title"] is None:
            raise BusinessException(message="计划标题不能为空")
        payload["title"] = _clean_text(payload["title"])

    if "content" in payload:
        if payload["content"] is None:
            raise BusinessException(message="计划内容不能为空")
        payload["content"] = _clean_text(payload["content"])

    # 校验状态字段
    if "status" in payload:
        if payload["status"] is None:
            raise BusinessException(message="状态不能为空")
        if payload["status"] not in ALLOWED_STATUSES:
            raise BusinessException(message="状态值不合法")

    # 只允许更新模型中存在的字段
    allowed_fields = {"title", "content", "status", "deadline"}
    for field, value in payload.items():
        if field in allowed_fields:
            setattr(plan, field, value)

    try:
        db.commit()
        db.refresh(plan)
    except Exception:
        db.rollback()
        raise

    return StudyPlanResponse.model_validate(plan)


# =========================================================
# 删除学习计划
# =========================================================

def delete_study_plan(
    db: Session,
    plan_id: int,
    user_id: int | None = None,
) -> None:
    """删除学习计划"""
    plan = _get_plan(db, plan_id)
    _check_owner(plan, user_id)

    try:
        db.delete(plan)
        db.commit()
    except Exception:
        db.rollback()
        raise
