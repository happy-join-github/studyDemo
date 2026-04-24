# 向量库流程说明

## 向量生成与存储流程

### 1. 向量生成 (`OpenAILLM.embed`)

**文件**: `llm/openai_llm.py`

```python
async def embed(self, text: str) -> List[float]:
    """获取文本向量"""
    from langchain_openai import OpenAIEmbeddings

    embeddings = OpenAIEmbeddings(
        api_key=self.api_key,
        base_url=self.base_url
    )
    return await embeddings.aembed_query(text)
```

**关键点**：
- 使用 LangChain 的 `OpenAIEmbeddings` 生成向量
- 调用 OpenAI 的 `text-embedding-ada-002` 或 `text-embedding-3` 模型
- 输出是 1536 维的浮点数向量（`text-embedding-ada-002`）

### 2. 向量存储 (`RAGRetriever.add_document`)

**文件**: `rag/retriever.py`

```python
async def add_document(
    self,
    content: str,
    metadata: Optional[dict] = None
) -> int:
    # 获取文档向量
    embedding = await self.embedding_model.embed(content)

    sql = text("""
        INSERT INTO knowledge_base (content, metadata, embedding)
        VALUES (:content, :metadata, :embedding::vector)
        RETURNING id
    """)
```

**关键点**：
- 向量存储在 PostgreSQL + **pgvector** 扩展中
- `embedding` 列类型为 `vector`（pgvector 提供）
- 使用 `<=>` 操作符计算 **余弦距离**（cosine distance）

### 3. 向量检索 (`RAGRetriever.retrieve`)

**文件**: `rag/retriever.py`

```python
# 获取查询向量
query_vector = await self.embedding_model.embed(query)

# 在PostgreSQL中执行向量相似度搜索
sql = text("""
    SELECT content, 1 - (embedding <=> :query_vector::vector) as similarity
    FROM knowledge_base
    WHERE 1 - (embedding <=> :query_vector::vector) > :threshold
    ORDER BY embedding <=> :query_vector::vector
    LIMIT :top_k
""")
```

**关键点**：
- 查询时同样通过 `embed()` 生成查询向量
- 使用 `1 - cosine_distance` 转换为相似度分数

### 4. 数据库表结构

**文件**: `rag/retriever.py`

```sql
CREATE TABLE IF NOT EXISTS knowledge_base (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    metadata TEXT,
    embedding vector,           -- pgvector 类型
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_knowledge_base_embedding
ON knowledge_base USING ivfflat (embedding vector_cosine_ops);  -- IVFFlat 索引加速
```

## 流程图

```
文本输入 → OpenAIEmbeddings.embed() → 1536维向量 → PostgreSQL/pgvector 存储
                                                          ↓
查询文本 → OpenAIEmbeddings.embed() → 1536维向量 → 向量相似度检索 (余弦距离)
```

## LangChain 在其中的作用

| 组件 | LangChain 解决方案 |
|------|-------------------|
| 向量生成 | `langchain_openai.OpenAIEmbeddings` |
| LLM 对话 | `langchain_openai.ChatOpenAI` |
| 提示词管理 | `langchain_core.messages` |
| 后续扩展 | LCEL 链式调用、Tools、Agents |

## 设计优势

这样设计的好处是：**嵌入模型和 LLM 都通过 LangChain 统一管理**，后续可以轻松切换到本地模型（如 Ollama、LM Studio）或 Azure OpenAI。
