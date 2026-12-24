from datetime import date
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class StudyPlanCreateRequest(BaseModel):
    """新增学习计划。"""

    title: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="计划标题",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="计划内容",
    )
    status: int = Field(
        0,
        ge=0,
        le=2,
        description="状态：0进行中，1已完成，2已放弃",
    )
    deadline: date | None = Field(
        None,
        description="截止日期",
    )

    model_config = ConfigDict(str_strip_whitespace=True)


class StudyPlanUpdateRequest(BaseModel):
    """更新学习计划（局部更新）。"""

    title: str | None = Field(
        None,
        min_length=1,
        max_length=100,
        description="计划标题",
    )
    content: str | None = Field(
        None,
        min_length=1,
        max_length=2000,
        description="计划内容",
    )
    status: int | None = Field(
        None,
        ge=0,
        le=2,
        description="状态：0进行中，1已完成，2已放弃",
    )
    deadline: date | None = Field(
        None,
        description="截止日期",
    )

    model_config = ConfigDict(str_strip_whitespace=True)


class StudyPlanResponse(BaseModel):
    """学习计划返回。"""

    id: int
    user_id: int
    title: str
    content: str
    status: int
    deadline: date | None = None
    # 如果你的 Base 自带时间字段，前端需要可以取消注释
    # create_time: datetime | None = None
    # update_time: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class StudyPlanPageResponse(BaseModel):
    """学习计划分页返回。"""

    total: int
    page: int
    size: int
    items: List[StudyPlanResponse]
