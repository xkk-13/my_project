# 校园课程助手（Campus Course Agent）

基于大模型的校园课程查询与知识问答系统。后端使用 FastAPI + LangGraph 构建智能体，前端使用 Vue 3 + Element Plus，数据存储在 MySQL。

## 功能特性

- 🔐 用户注册 / 登录（JWT 认证，bcrypt 密码加密）
- 🤖 AI 智能问答：基于 LangGraph 的课程助手，支持工具调用查询课表
- 📚 课程列表查询
- 🗓️ 课表管理（我的课表 / 课表详情 / 搜索）
- 📝 学习计划
- 📊 数据仪表盘
- 👤 个人中心与用户管理（管理员）

## 技术栈

| 端 | 技术 |
|---|---|
| 后端 | FastAPI、SQLAlchemy、LangChain / LangGraph、PyJWT、bcrypt |
| 前端 | Vue 3、Vue Router、Element Plus、Axios、Vite |
| 数据库 | MySQL |
| 大模型 | OpenAI 兼容接口（如通义千问） |

## 项目结构

```
├── backend/
│   ├── app/
│   │   ├── api/          # 路由（认证、聊天、课程、课表、学习计划、仪表盘、用户）
│   │   ├── services/     # 业务逻辑（含 LangGraph 智能体）
│   │   ├── models/       # SQLAlchemy 数据模型
│   │   ├── schemas/      # Pydantic 请求/响应模型
│   │   ├── common/       # 统一异常处理
│   │   ├── utils/        # JWT、密码工具
│   │   ├── config.py     # 配置（读取 .env）
│   │   ├── database.py   # 数据库连接
│   │   └── main.py       # 应用入口
│   ├── requirements.txt
│   └── .env.example      # 环境变量模板
└── frontend/
    ├── src/
    │   ├── views/        # 页面（登录、注册、聊天、课表、课程等）
    │   ├── components/   # 组件
    │   ├── api/          # 接口封装
    │   └── router/       # 路由
    └── package.json
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- MySQL 8.x

### 1. 初始化数据库

```sql
CREATE DATABASE campus DEFAULT CHARACTER SET utf8mb4;
```

> 数据表会在后端首次启动时自动创建。

### 2. 启动后端

```bash
cd backend

# 创建虚拟环境并安装依赖
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt

# 配置环境变量：复制模板并填入真实的数据库密码、JWT 密钥、大模型 API Key
cp .env.example .env

# 启动服务（默认 8000 端口）
uvicorn app.main:app --reload --port 8000
```

启动后可访问接口文档：<http://127.0.0.1:8000/docs>

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

浏览器访问 <http://localhost:5173> 即可使用。

## 环境变量说明

见 [`backend/.env.example`](backend/.env.example)，主要包括：

| 变量 | 说明 |
|---|---|
| `DATABASE_URL` | MySQL 连接串 |
| `JWT_SECRET_KEY` / `JWT_EXPIRE_HOURS` / `JWT_ALGORITHM` | JWT 认证配置 |
| `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL_NAME` / `LLM_TEMPERATURE` | 大模型接口配置 |

> ⚠️ `.env` 包含真实密钥，已被 `.gitignore` 排除，请勿提交到仓库。