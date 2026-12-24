from datetime import date

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class StudyPlan(Base):
    __tablename__ = "study_plan"
    __table_args__ = (
        Index("ix_study_plan_user_status", "user_id", "status"),
        {"comment": "学习计划"},
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        comment="用户ID",
    )
    title: Mapped[str] = mapped_column(
        String(100),
        comment="计划标题",
    )
    content: Mapped[str] = mapped_column(
        Text,
        comment="计划内容",
    )
    status: Mapped[int] = mapped_column(
        default=0,
        comment="状态：0进行中，1已完成，2已放弃",
    )
    deadline: Mapped[date | None] = mapped_column(
        comment="截止日期",
        nullable=True,
    )