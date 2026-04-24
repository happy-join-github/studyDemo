"""对话数据仓库"""

from typing import List, Optional
from datetime import datetime

from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.state import DialogueState, Intent, KnowledgePoint


class DialogueRepository:
    """对话状态仓库"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, dialogue_id: int, user_id: Optional[int] = None) -> DialogueState:
        """创建对话状态"""
        state = DialogueState(
            dialogue_id=dialogue_id,
            user_id=user_id
        )
        self.db.add(state)
        await self.db.flush()
        await self.db.refresh(state)
        return state

    async def get(self, dialogue_id: int) -> Optional[DialogueState]:
        """获取对话状态"""
        result = await self.db.execute(
            select(DialogueState).where(DialogueState.dialogue_id == dialogue_id)
        )
        return result.scalar_one_or_none()

    async def update(self, state: DialogueState) -> DialogueState:
        """更新对话状态"""
        state.updated_at = datetime.utcnow()
        self.db.add(state)
        await self.db.flush()
        await self.db.refresh(state)
        return state

    async def delete(self, dialogue_id: int) -> bool:
        """删除对话状态"""
        state = await self.get(dialogue_id)
        if state:
            await self.db.delete(state)
            return True
        return False

    async def get_user_dialogues(
        self,
        user_id: int,
        limit: int = 10,
        offset: int = 0
    ) -> List[DialogueState]:
        """获取用户的所有对话"""
        result = await self.db.execute(
            select(DialogueState)
            .where(DialogueState.user_id == user_id)
            .order_by(desc(DialogueState.updated_at))
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def count_user_dialogues(self, user_id: int) -> int:
        """统计用户的对话数量"""
        result = await self.db.execute(
            select(func.count())
            .select_from(DialogueState)
            .where(DialogueState.user_id == user_id)
        )
        return result.scalar() or 0
