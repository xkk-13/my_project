from app.models.user import User
from app.schemas.user import UserResponse
from app.utils.password import hash_password, verify_password
from app.common.exceptions import BusinessException
from sqlalchemy.orm import Session


def get_user_by_id(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise BusinessException(message="用户不存在")
    return user


def update_profile(db: Session, user: User, data: dict) -> UserResponse:
    allowed_fields = {"name", "email", "phone", "avatar"}
    for field, value in data.items():
        if field in allowed_fields:
            setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def change_password(db: Session, user: User, old_password: str, new_password: str) -> None:
    if not verify_password(old_password, user.password):
        raise BusinessException(message="原密码错误")
    user.password = hash_password(new_password)
    db.commit()


def list_users(db: Session, page: int = 1, size: int = 10, keywords: str | None = None):
    query = db.query(User)
    if keywords:
        kw = f"%{keywords.strip()}%"
        query = query.filter(
            (User.username.ilike(kw)) | (User.name.ilike(kw))
        )
    total = query.count()
    rows = (
        query.order_by(User.id.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return total, rows


def update_user(db: Session, user: User, data: dict) -> UserResponse:
    allowed_fields = {"name", "role", "status", "email", "phone"}
    for field, value in data.items():
        if field in allowed_fields:
            setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def reset_password(db: Session, user: User, new_password: str) -> None:
    user.password = hash_password(new_password)
    db.commit()
