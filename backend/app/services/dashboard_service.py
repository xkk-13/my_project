from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.course import Course
from app.models.schedule import Schedule
from app.models.study_plan import StudyPlan
from app.models.user import User


def get_dashboard_stats(db: Session, user_id: int, is_admin: bool = False) -> dict:
    """获取仪表盘统计数据，包括课程总数、用户数、学习计划数、待办数以及今日课表数；
    非管理员无法看到用户总数"""
    today = date.today()

    total_courses = db.query(func.count(Course.id)).scalar() or 0
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_study_plans = db.query(func.count(StudyPlan.id)).filter(
        StudyPlan.user_id == user_id
    ).scalar() or 0
    pending_study_plans = db.query(func.count(StudyPlan.id)).filter(
        StudyPlan.user_id == user_id,
        StudyPlan.status == 0,
    ).scalar() or 0
    today_schedule = db.query(func.count(Schedule.id)).filter(
        Schedule.user_id == user_id,
        Schedule.class_date == today,
    ).scalar() or 0

    return {
        "total_courses": total_courses,
        "total_users": total_users if is_admin else 0,
        "total_study_plans": total_study_plans,
        "pending_study_plans": pending_study_plans,
        "today_schedule": today_schedule,
        "is_admin": is_admin,
    }