from datetime import date
from sqlalchemy import Date, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


# Base 假设已继承 id/create_time/update_time

class Schedule(Base):
    __tablename__ = "schedule"
    __table_args__ = (
        UniqueConstraint("user_id", "class_date", "period", name="uq_schedule_user_date_period"),
        Index("ix_schedule_user_date", "user_id", "class_date"),
        {"comment": "课表信息"},
    )

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"), comment="学生ID")
    course_id: Mapped[int] = mapped_column(ForeignKey("course.id", ondelete="RESTRICT"), comment="课程ID")
    class_date: Mapped[date] = mapped_column(Date, comment="上课日期")
    period: Mapped[str] = mapped_column(String(20), comment="节次")
    location: Mapped[str | None] = mapped_column(String(100), comment="地点", nullable=True)

    # 可选关系
    # user = relationship("User", back_populates="schedules")
    # course = relationship("Course", back_populates="schedules")