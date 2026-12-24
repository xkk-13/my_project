from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings
from sqlalchemy.orm import DeclarativeBase,mapped_column,Mapped


engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class  Base(DeclarativeBase):
    #定义公共字段
    id : Mapped[int] = mapped_column(primary_key=True, autoincrement=True,comment="主键")
    create_time :Mapped[datetime] = mapped_column(default=datetime.now,comment="创建时间")
    update_time :Mapped[datetime] = mapped_column(default=datetime.now,onupdate=datetime.now,comment="更新时间")
