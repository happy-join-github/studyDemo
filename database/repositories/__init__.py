"""数据仓库"""

from database.repositories.message_repository import MessageRepository
from database.repositories.dialogue_repository import DialogueRepository

__all__ = ["MessageRepository", "DialogueRepository"]
