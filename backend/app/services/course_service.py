from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.common.exceptions import BusinessException
from app.models.course import Course
from app.schemas.course import CoursePageResponse, CourseResponse, CourseCreateRequest, CourseUpdateRequest


def list_course(
    db: Session,
    keywords: str | None = None,
    page: int = 1,
    size: int = 10,
) -> CoursePageResponse:
    """
    获取课程列表（带关键词搜索 + 分页）
    - keywords: 模糊匹配 名称/代码/描述
    - page: 当前页码，从 1 开始
    - size: 每页条数
    """
    # 1. 基础查询对象（此时还没真正查库）
    query = db.query(Course)

    # 2. 关键词搜索：先 strip 一次，避免重复调用
    if keywords:
        clean_keywords = keywords.strip()
        if clean_keywords:
            kw = f"%{clean_keywords}%"
            query = query.filter(
                or_(
                    Course.name.ilike(kw),
                    Course.code.ilike(kw),
                    Course.description.ilike(kw),
                )
            )

    # 3. 统计符合条件的总条数（供前端分页器使用）
    total = query.count()

    # 4. 分页 + 排序 + 真正执行查询
    # 按 id 倒序，最新课程排前面
    rows = (
        query.order_by(Course.id.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    # 5. ORM 对象 -> Pydantic Response 列表
    items = [CourseResponse.model_validate(row) for row in rows]

    # 6. 返回统一分页结构
    return CoursePageResponse(
        total=total,
        page=page,
        size=size,
        items=items,
    )



def create_course(db: Session, data: CourseCreateRequest) -> CourseResponse:
    """新增课程"""
    name = data.name.strip()
    code = data.code.strip()

    if not name:
        raise BusinessException(message="课程名称必传")
    if not code:
        raise BusinessException(message="课程编码必传")

    exist = db.query(Course).filter(Course.code == code).first()
    if exist:
        raise BusinessException(message="课程编码已存在")

    course = Course(
        name=name,
        code=code,
        description=(data.description or "").strip() or None,
        status=data.status if data.status in (0, 1) else 1,
    )

    try:
        db.add(course)
        db.commit()
        db.refresh(course)
    except IntegrityError:
        # 并发下唯一索引兜底
        db.rollback()
        raise BusinessException(message="课程编码已存在")
    except Exception:
        db.rollback()
        raise

    return CourseResponse.model_validate(course)


def update_course(
    db: Session,
    course_id: int,
    data: CourseUpdateRequest,
) -> CourseResponse:
    """更新课程信息"""
    # 1. 查询课程是否存在
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise BusinessException(message="课程不存在")

    # 2. 只取前端实际传了的字段，区分“没传”和“传了 None”
    payload = data.model_dump(exclude_unset=True)

    # 3. 清洗 name
    if "name" in payload:
        name = payload["name"].strip()
        if not name:
            raise BusinessException(message="课程名称不能为空")
        payload["name"] = name

    # 4. 清洗 code + 唯一性校验
    if "code" in payload:
        code = payload["code"].strip()
        if not code:
            raise BusinessException(message="课程编码不能为空")

        # 只有编码真的变了，才去查冲突，省一次查询
        if code != course.code:
            conflict = (
                db.query(Course)
                .filter(Course.code == code, Course.id != course_id)
                .first()
            )
            if conflict:
                raise BusinessException(message="课程编号已存在")

        payload["code"] = code

    # 5. 清洗 description：空字符串统一转 None
    if "description" in payload:
        desc = payload["description"]
        if isinstance(desc, str):
            desc = desc.strip()
        payload["description"] = desc or None

    # 6. 把更新字段写到 ORM 对象上
    for field, value in payload.items():
        setattr(course, field, value)

    # 7. 提交事务 + 回滚保护
    try:
        db.commit()
        db.refresh(course)
    except IntegrityError:
        db.rollback()
        raise BusinessException(message="课程编号已存在")
    except Exception:
        db.rollback()
        raise

    return CourseResponse.model_validate(course)


def delete_course(db: Session, course_id: int) -> None:
    """删除课程"""
    course = db.get(Course, course_id)
    if not course:
        raise BusinessException(message="课程不存在")

    try:
        db.delete(course)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise BusinessException(message="该课程已被其他数据引用，无法删除")
    except Exception:
        db.rollback()
        raise