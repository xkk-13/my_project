from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ChatMessage(BaseModel):
    """历史消息：用户消息或者助手的消息"""
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000, description="消息内容")


class ChatRequest(BaseModel):
    """一次提问的请求"""
    question: str = Field(min_length=1, max_length=2000, description="用户问题")
    history: list[ChatMessage] = Field(default_factory=list, max_length=20, description="历史消息，最多20条")

    model_config = ConfigDict(str_strip_whitespace=True)