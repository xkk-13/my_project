from pydantic import BaseModel, ConfigDict
from typing import List

from typing import Literal
from pydantic import BaseModel, Field, field_validator

class CourseCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, description="课程名称")
    code: str = Field(..., min_length=1, max_length=20, description="课程编码")
    description: str | None = Field(None, max_length=255)
    status: Literal[0, 1] = Field(1, description="状态：0禁用，1正常")

    @field_validator("name", "code", mode="before")
    @classmethod
    def strip_text(cls, v):
        if isinstance(v, str):
            return v.strip()
        return v

class CourseUpdateRequest(BaseModel):
    """更新课程（可选）"""

    name: str | None = None
    code: str | None = None
    description: str | None = None
    status: int | None = None

# 👇 新增这个类：专门用于返回给前端的课程信息
class CourseResponse(BaseModel):
    """返回单个课程信息"""
    id: int
    name: str
    code: str
    description: str | None = None
    status: int

    # 必须加这个！因为数据是从数据库 ORM 对象转过来的
    model_config = ConfigDict(from_attributes=True)



class CoursePageResponse(BaseModel):
    """返回课程列表信息"""
    total: int
    page: int
    size: int
    items: List[CourseResponse]