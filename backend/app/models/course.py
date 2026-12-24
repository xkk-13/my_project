from click import command

from app.database import Base
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import String

class Course(Base):
    __tablename__ = 'course'
    __table_args__ = {"comment":"课程信息表"}

    name : Mapped[str] = mapped_column(String(50),comment="课程信息",nullable=False)
    code: Mapped[str] = mapped_column(
        String(50), comment="课程编码",unique=True, nullable=False
    )
    description: Mapped[str] = mapped_column(
        String(255),comment= "课程简介",nullable=True
    )
    status: Mapped[int] = mapped_column(default=1, comment="状态：0-禁用，1-正常" )


