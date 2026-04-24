# 教学领域对话管理系统

面向教学领域的智能问答机器人系统，解决学生在线学习时的连续多轮对话问题。

## 核心功能

- **多轮对话上下文维护**：支持长时间的上下文记忆，管理对话历史
- **对话状态跟踪（DST）**：识别和跟踪用户意图、实体、情感等状态
- **对话策略管理**：根据对话状态生成最优响应策略
- **RAG检索增强**：基于教学内容知识库进行检索增强
- **教学场景适配**：支持课程问答、作业辅导、知识讲解等场景

## 技术栈

- **框架**：FastAPI + Pydantic
- **LLM**：LangChain + OpenAI GPT-4 / 本地模型
- **向量检索**：LangChain + PostgreSQL/pgvector
- **数据库**：PostgreSQL + pgvector
- **ORM**：SQLAlchemy (异步)

## 项目结构

```
bbb/
├── main.py                    # FastAPI入口
├── config.py                  # 配置文件
├── config.toml                # 配置示例
├── requirements.txt           # 依赖
├── models/                    # 数据模型
│   ├── message.py             # 消息模型
│   └── state.py               # 状态模型
├── dialogue_manager/          # 对话管理核心
│   ├── manager.py             # 对话管理器主类
│   ├── context.py             # 上下文管理
│   ├── state_tracker.py       # 状态跟踪器
│   └── strategy_engine.py     # 策略引擎
├── llm/                       # LLM调用模块
│   ├── base.py                # LLM基类
│   └── openai_llm.py          # OpenAI实现
├── rag/                       # RAG模块
│   └── retriever.py           # 检索器
├── database/                  # 数据库层
│   ├── connection.py          # 数据库连接
│   └── repositories/          # 数据仓库
└── api/                       # API路由
    └── routes.py              # 路由定义
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```
### 2. 创建数据库
```bash
# 登录 PostgreSQL 后执行：
CREATE DATABASE dialogue_db;

# 启用 pgvector 扩展（在 dialogue_db 数据库中执行）：
CREATE EXTENSION IF NOT EXISTS vector;
```
### 2. 配置环境

创建 `.env` 文件或修改 `config.toml`：

```bash
# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_NAME=dialogue_db
DB_USER=postgres
DB_PASSWORD=your_password

# LLM配置
LLM_API_KEY=your_api_key
LLM_MODEL=gpt-4
```

### 3. 启动服务

```bash
python main.py
# 或
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API 文档

启动服务后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 主要接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/chat` | 发送聊天消息 |
| GET | `/api/v1/dialogue/{id}/history` | 获取对话历史 |
| GET | `/api/v1/dialogue/{id}/state` | 获取对话状态 |
| DELETE | `/api/v1/dialogue/{id}` | 清空对话 |

### 示例请求

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "dialogue_id": 1,
    "user_id": 1,
    "message": "你好，请解释一下Python中的列表推导式"
  }'
```

## 对话策略

系统支持以下响应策略：

| 策略 | 适用场景 |
|------|----------|
| helpful | 通用助手 |
| explain | 知识点解释 |
| guide | 引导性提问 |
| quiz | 检验学习 |
| encourage | 鼓励肯定 |
| clarify | 澄清确认 |
| summarize | 总结归纳 |

## 数据库要求

需要 PostgreSQL 15+ 并启用 pgvector 扩展：

```sql
CREATE EXTENSION vector;
```

知识库表会自动创建：
```sql
CREATE TABLE knowledge_base (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    metadata TEXT,
    embedding vector,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 许可证

MIT
