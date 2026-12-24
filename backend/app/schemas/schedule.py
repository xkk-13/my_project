from datetime import date
from typing import List
from pydantic import BaseModel, ConfigDict, Field


class ScheduleCreateRequest(BaseModel):
    """管理员新增课表。"""

    user_id: int = Field(..., gt=0, description="学生ID")
    class_date: date = Field(..., description="上课日期")
    period: str = Field(..., min_length=1, max_length=50, description="节次，如 1-2节")
    course_id: int = Field(..., gt=0, description="课程ID")
    location: str | None = Field(None, max_length=100, description="上课地点")

    model_config = ConfigDict(str_strip_whitespace=True)

class ScheduleUpdateRequest(BaseModel):
    """管理员更新课表（局部更新，传哪个改哪个）。"""

    user_id: int | None = Field(None, gt=0, description="学生ID")
    class_date: date | None = Field(None, description="上课日期")
    period: str | None = Field(None, min_length=1, max_length=50, description="节次")
    course_id: int | None = Field(None, gt=0, description="课程ID")
    location: str | None = Field(None, max_length=100, description="上课地点")

    model_config = ConfigDict(str_strip_whitespace=True)

class ScheduleResponse(BaseModel):
    """课表返回（联表带出账号、姓名、课程名，方便页面直接展示）。"""

    id: int
    user_id: int
    username: str
    user_name: str
    class_date: date
    period: str
    course_id: int
    course_name: str
    location: str | None = None

    model_config = ConfigDict(from_attributes=True)



class SchedulePageResponse(BaseModel):
    """分页课程返回信息"""
    total: int
    page: int
    size: int
    items: List[ScheduleResponse]
