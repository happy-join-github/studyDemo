"""对话状态数据模型"""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class Intent(str, Enum):
    """意图枚举"""
    GREETING = "greeting"
    QUESTION = "question"
    HOMEWORK_HELP = "homework_help"
    KNOWLEDGE_EXPLAIN = "knowledge_explain"
    COURSE_QUERY = "course_query"
    CONFUSION = "confusion"
    GOODBYE = "goodbye"
    UNKNOWN = "unknown"


class KnowledgePoint(BaseModel):
    """知识点模型"""
    name: str
    difficulty: float = Field(ge=0.0, le=1.0)
    mastered: bool = False


class DialogueState(BaseModel):
    """对话状态模型"""
    id: Optional[int] = None
    dialogue_id: int
    user_id: Optional[int] = None

    # 意图跟踪
    current_intent: Intent = Intent.UNKNOWN
    intent_history: List[Intent] = Field(default_factory=list)

    # 实体追踪
    entities: Dict[str, str] = Field(default_factory=dict)

    # 知识点追踪
    knowledge_points: List[KnowledgePoint] = Field(default_factory=list)

    # 情感分析
    sentiment: float = Field(default=0.0, ge=-1.0, le=1.0)
    confusion_level: float = Field(default=0.0, ge=0.0, le=1.0)

    # 对话轮次
    turn_count: int = 0
    last_turn_at: Optional[datetime] = None

    # 元数据
    metadata: Dict[str, str] = Field(default_factory=dict)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class DialogueStateUpdate(BaseModel):
    """更新对话状态请求"""
    current_intent: Optional[Intent] = None
    entities: Optional[Dict[str, str]] = None
    sentiment: Optional[float] = None
    confusion_level: Optional[float] = None
    knowledge_points: Optional[List[KnowledgePoint]] = None
    metadata: Optional[Dict[str, str]] = None
