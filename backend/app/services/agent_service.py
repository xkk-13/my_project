import logging
import threading
from datetime import date
from typing import Any

from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode
from pydantic import SecretStr
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.schemas.chat import ChatMessage
from app.services.schedule_service import get_schedule_dict, list_schedule_dict

logger = logging.getLogger(__name__)


class ScheduleAgent:
    """
    校园课程助手 Agent。

    基于 LangGraph + ChatOpenAI + 工具调用，能够回答学生关于自己课表的查询问题。
    """

    SYSTEM_PROMPT = """你是校园课程助手，擅长帮学生查询课表信息。

你可以使用以下工具：
- get_my_schedules: 查询当前登录用户自己的课程列表。
- get_schedule_detail: 根据课表 ID 查询某条课表的详细信息。

请根据用户的问题决定是否需要调用工具。回答时请尽量简洁、友好。
"""

    def __init__(self, user_id: int, db: Session | None = None, is_admin: bool = False):
        """
        初始化 Agent。

        Args:
            user_id: 当前登录用户的 ID，查询课表时会自动过滤该用户。
            db: 可选的数据库会话；不传则内部新建一个 SessionLocal 会话。
            is_admin: 当前用户是否为管理员；管理员可以查询所有学生的课表。
        """
        self.user_id = user_id
        self.is_admin = is_admin
        self._db = db
        self._owns_db = db is None
        # ToolNode 会并发执行多个工具调用，共享 Session 必须串行访问
        self._db_lock = threading.Lock()

        self.llm = ChatOpenAI(
            api_key=SecretStr(settings.LLM_API_KEY),
            base_url=settings.LLM_BASE_URL,
            model=settings.LLM_MODEL_NAME,
            temperature=settings.LLM_TEMPERATURE,
            timeout=30,  # 单次 LLM 请求最长 30 秒，防止无限挂起
            max_retries=1,
        )

        self.tools = self._build_tools()
        self.workflow = self._build_workflow()

    @property
    def db(self) -> Session:
        if self._db is None:
            self._db = SessionLocal()
        return self._db

    def _build_tools(self) -> list:
        """构建 Agent 可调用的工具列表。"""
        user_id = self.user_id

        @tool
        def get_my_schedules(
            date_str: str | None = None,
            page: int = 1,
            size: int = 10,
        ) -> dict[str, Any]:
            """查询当前登录用户个人的课程列表。

            Args:
                date_str: 可选，上课日期，格式 YYYY-MM-DD；不传则返回全部。
                page: 页码，从 1 开始，默认 1。
                size: 每页数量，默认 10。
            """
            class_date = date.fromisoformat(date_str) if date_str else None
            with self._db_lock:
                return list_schedule_dict(
                    self.db,
                    user_id=user_id,
                    class_date=class_date,
                    page=page,
                    size=size,
                )

        @tool
        def get_schedule_detail(schedule_id: int) -> dict[str, Any]:
            """根据课表 ID 查询单条课表详情。

            Args:
                schedule_id: 课表记录 ID。
            """
            with self._db_lock:
                # 管理员可查任何记录，学生只能查自己的
                return get_schedule_dict(
                    self.db,
                    schedule_id,
                    user_id=None if self.is_admin else user_id,
                )

        tools = [get_my_schedules, get_schedule_detail]

        if self.is_admin:

            @tool
            def search_schedules(
                keywords: str | None = None,
                date_str: str | None = None,
                page: int = 1,
                size: int = 20,
            ) -> dict[str, Any]:
                """【管理员专用】查询所有学生的课表，可按学生账号/姓名等关键词筛选。

                Args:
                    keywords: 可选，模糊匹配学生账号、学生姓名、课程名、课程代码、上课地点。
                        例如查某个学生的课表时传该学生的账号或姓名。
                    date_str: 可选，上课日期，格式 YYYY-MM-DD；不传则返回全部日期。
                    page: 页码，从 1 开始，默认 1。
                    size: 每页数量，默认 20。
                """
                class_date = date.fromisoformat(date_str) if date_str else None
                with self._db_lock:
                    return list_schedule_dict(
                        self.db,
                        keywords=keywords,
                        class_date=class_date,
                        page=page,
                        size=size,
                    )

            tools.append(search_schedules)

        return tools

    def _build_workflow(self) -> CompiledStateGraph:
        """使用 LangGraph 构建工具调用工作流。"""
        llm_with_tools = self.llm.bind_tools(self.tools)

        def agent_node(state: MessagesState) -> MessagesState:
            """调用 LLM，决定是直接回答还是使用工具。"""
            return {"messages": [llm_with_tools.invoke(state["messages"])]}

        def should_continue(state: MessagesState) -> str:
            """判断最后一条消息是否包含工具调用。"""
            last_message = state["messages"][-1]
            if isinstance(last_message, AIMessage) and last_message.tool_calls:
                return "tools"
            return END

        # noinspection PyTypeChecker
        workflow = StateGraph(MessagesState)
        # noinspection PyTypeChecker
        workflow.add_node("agent", agent_node)
        workflow.add_node("tools", ToolNode(self.tools))

        workflow.add_edge(START, "agent")
        workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
        workflow.add_edge("tools", "agent")

        return workflow.compile()

    # noinspection PyTypeChecker
    async def chat(
        self,
        message: str,
        history: list[ChatMessage] | None = None,
    ) -> str:
        """接收用户问题，返回 Agent 回答。"""
        reply: str
        try:
            today = date.today()
            weekday = "一二三四五六日"[today.weekday()]
            system_prompt = (
                f"{self.SYSTEM_PROMPT}\n"
                f"今天的日期是 {today.isoformat()}（星期{weekday}）。"
                f"用户提到“今天”“明天”“本周”等相对日期时，请基于该日期计算，"
                f"并把计算出的具体日期传给工具。"
            )
            if self.is_admin:
                system_prompt += (
                    "\n当前登录用户是管理员。管理员额外拥有 search_schedules 工具，"
                    "可以按学生账号或姓名查询任何学生的课表；"
                    "用户问到某个学生（如 zhangsan）的课表时，用该工具并把学生账号/姓名作为 keywords 传入。"
                    "查不到记录时如实告知该学生暂无课表安排。"
                )
            messages: list[Any] = [("system", system_prompt)]
            if history:
                for msg in history:
                    messages.append((msg.role, msg.content))
            messages.append(("human", message))

            # noinspection PyTypeChecker
            result = await self.workflow.ainvoke(
                {"messages": messages},
                config={"recursion_limit": 12},  # 限制工具调用循环，防止死循环
            )
            last_message = result["messages"][-1]
            reply = str(last_message.content or "")
        except Exception as e:
            logger.exception(f"Agent 回答失败: {e}")
            reply = "抱歉，我暂时无法回答这个问题，请稍后重试。"
        finally:
            self._close_db()
        return reply

    def _close_db(self) -> None:
        if self._owns_db and self._db is not None:
            try:
                self._db.close()
            except Exception as e:
                logger.warning(f"关闭数据库会话失败: {e}")
            finally:
                self._db = None


async def chat_with_schedule(
    user_id: int,
    message: str,
    history: list[ChatMessage] | None = None,
    is_admin: bool = False,
) -> str:
    """对外暴露的便捷入口。"""
    agent = ScheduleAgent(user_id=user_id, is_admin=is_admin)
    return await agent.chat(message=message, history=history)
