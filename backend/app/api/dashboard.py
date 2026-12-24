from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.auth import CurrentUser
from app.common.response import Response
from app.database import get_db
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["仪表盘"])


@router.get("/stats")
def get_dashboard_stats(current_user: CurrentUser, db: Session = Depends(get_db)):
    """获取首页仪表盘统计数据"""
    is_admin = current_user.role == "admin"
    stats = dashboard_service.get_dashboard_stats(
        db, user_id=current_user.id, is_admin=is_admin
    )
    return Response.success(data=stats)
