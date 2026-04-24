"""消息数据模型"""

from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    """消息角色枚举"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class Message(BaseModel):
    """对话消息模型"""
    id: Optional[int] = None
    dialogue_id: int
    role: MessageRole
    content: str
    metadata: Optional[dict] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class MessageCreate(BaseModel):
    """创建消息请求"""
    dialogue_id: int
    role: MessageRole
    content: str
    metadata: Optional[dict] = None


class MessageResponse(BaseModel):
    """消息响应"""
    id: int
    dialogue_id: int
    role: MessageRole
    content: str
    metadata: dict
    created_at: datetime
