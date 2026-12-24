from fastapi import APIRouter, Depends

from app.api.dependencies.auth import get_current_user
from app.common.response import Response
from app.models.user import User
from app.schemas.chat import ChatRequest
from app.services.agent_service import chat_with_schedule

router = APIRouter(prefix="/chat", tags=["智能问答"])


@router.post("", summary="课程智能问答")
async def chat(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    """
    接收用户自然语言问题，由 Agent 调用课表工具并返回回答。

    示例请求：
    ```json
    {
        "question": "我今天有什么课？"
    }
    ```
    """
    answer = await chat_with_schedule(
        user_id=current_user.id,
        message=data.question,
        history=data.history,
        is_admin=current_user.role == "admin",
    )
    return Response.success(data={"answer": answer})
