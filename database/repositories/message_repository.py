"""消息数据仓库"""

from typing import List, Optional
from datetime import datetime

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from models.message import Message, MessageCreate, MessageRole


class MessageRepository:
    """消息仓库"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, message_data: MessageCreate) -> Message:
        """创建消息"""
        message = Message(
            dialogue_id=message_data.dialogue_id,
            role=message_data.role,
            content=message_data.content,
            metadata=message_data.metadata or {}
        )
        self.db.add(message)
        await self.db.flush()
        await self.db.refresh(message)
        return message

    async def get_by_id(self, message_id: int) -> Optional[Message]:
        """根据ID获取消息"""
        result = await self.db.execute(
            select(Message).where(Message.id == message_id)
        )
        return result.scalar_one_or_none()

    async def get_by_dialogue(
        self,
        dialogue_id: int,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Message]:
        """获取对话的所有消息"""
        query = (
            select(Message)
            .where(Message.dialogue_id == dialogue_id)
            .order_by(desc(Message.created_at))
        )

        if limit:
            query = query.limit(limit).offset(offset)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_recent(
        self,
        dialogue_id: int,
        count: int = 10
    ) -> List[Message]:
        """获取最近N条消息"""
        result = await self.db.execute(
            select(Message)
            .where(Message.dialogue_id == dialogue_id)
            .order_by(desc(Message.created_at))
            .limit(count)
        )
        return list(result.scalars().all())

    async def delete_by_dialogue(self, dialogue_id: int) -> int:
        """删除对话的所有消息"""
        from sqlalchemy import delete
        result = await self.db.execute(
            delete(Message).where(Message.dialogue_id == dialogue_id)
        )
        return result.rowcount
