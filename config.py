"""配置文件"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""

    # 数据库配置
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "dialogue_db"
    db_user: str = "postgres"
    db_password: str = ""

    # LLM配置
    llm_provider: str = "openai"
    llm_api_key: str = ""
    llm_model: str = "qwen-plus-2025-07-28"
    llm_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    # 向量模型配置
    embedding_provider: str = "openai"
    embedding_api_key: str = ""
    embedding_model: str = "text-embedding-v3"
    embedding_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    embedding_dimension: int = 1536
    rag_top_k: int = 5
    rag_similarity_threshold: float = 0.7

    # 对话配置
    max_history_length: int = 20
    context_window: int = 10
    default_strategy: str = "helpful"

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def sync_database_url(self) -> str:
        return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
