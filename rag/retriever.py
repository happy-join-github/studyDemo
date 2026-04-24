"""RAG检索器"""

from typing import List, Optional, Tuple
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from llm.openai_llm import OpenAILLM


class RAGRetriever:
    """RAG检索器 - 基于PostgreSQL/pgvector"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.settings = get_settings()
        self.embedding_model = OpenAILLM()

    async def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        similarity_threshold: Optional[float] = None
    ) -> List[Tuple[str, float]]:
        """
        检索相关文档

        Args:
            query: 查询文本
            top_k: 返回数量
            similarity_threshold: 相似度阈值

        Returns:
            List of (document_content, similarity_score)
        """
        top_k = top_k or self.settings.rag_top_k
        similarity_threshold = similarity_threshold or self.settings.rag_similarity_threshold

        # 获取查询向量
        query_vector = await self.embedding_model.embed(query)

        # 在PostgreSQL中执行向量相似度搜索
        # 假设有一个knowledge_base表存储文档
        sql = text("""
            SELECT content, 1 - (embedding <=> :query_vector::vector) as similarity
            FROM knowledge_base
            WHERE 1 - (embedding <=> :query_vector::vector) > :threshold
            ORDER BY embedding <=> :query_vector::vector
            LIMIT :top_k
        """)

        result = await self.db.execute(
            sql,
            {
                "query_vector": str(query_vector),
                "threshold": similarity_threshold,
                "top_k": top_k
            }
        )

        rows = result.fetchall()
        return [(row[0], row[1]) for row in rows]

    async def add_document(
        self,
        content: str,
        metadata: Optional[dict] = None
    ) -> int:
        """
        添加文档到知识库

        Args:
            content: 文档内容
            metadata: 元数据

        Returns:
            文档ID
        """
        # 获取文档向量
        embedding = await self.embedding_model.embed(content)

        sql = text("""
            INSERT INTO knowledge_base (content, metadata, embedding)
            VALUES (:content, :metadata, :embedding::vector)
            RETURNING id
        """)

        result = await self.db.execute(
            sql,
            {
                "content": content,
                "metadata": str(metadata or {}),
                "embedding": str(embedding)
            }
        )

        row = result.fetchone()
        await self.db.commit()
        return row[0]

    async def delete_document(self, doc_id: int) -> bool:
        """删除文档"""
        sql = text("DELETE FROM knowledge_base WHERE id = :id")
        await self.db.execute(sql, {"id": doc_id})
        await self.db.commit()
        return True

    async def init_knowledge_base(self) -> None:
        """初始化知识库表"""
        sql = text("""
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id SERIAL PRIMARY KEY,
                content TEXT NOT NULL,
                metadata TEXT,
                embedding vector,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_knowledge_base_embedding
            ON knowledge_base USING ivfflat (embedding vector_cosine_ops);
        """)
        await self.db.execute(sql)
        await self.db.commit()
