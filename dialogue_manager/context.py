"""对话上下文管理器"""

from typing import List, Optional
from collections import deque

from models.message import Message, MessageRole


class ConversationMemory:
    """对话上下文存储器"""

    def __init__(self, max_length: int = 20):
        """
        初始化上下文存储器

        Args:
            max_length: 最大历史消息数量
        """
        self.max_length = max_length
        self.messages: deque[Message] = deque(maxlen=max_length)

    def add_message(self, message: Message) -> None:
        """添加消息到上下文"""
        self.messages.append(message)

    def get_recent_messages(self, count: int = 10) -> List[Message]:
        """获取最近N条消息"""
        return list(self.messages)[-count:]

    def get_all_messages(self) -> List[Message]:
        """获取所有消息"""
        return list(self.messages)

    def get_context_string(self, system_prompt: Optional[str] = None) -> str:
        """
        生成上下文字符串，用于LLM调用

        Args:
            system_prompt: 系统提示词

        Returns:
            格式化的上下文字符串
        """
        parts = []

        if system_prompt:
            parts.append(f"System: {system_prompt}")

        for msg in self.messages:
            role_name = msg.role.value.capitalize()
            parts.append(f"{role_name}: {msg.content}")

        return "\n".join(parts)

    def clear(self) -> None:
        """清空上下文"""
        self.messages.clear()

    def __len__(self) -> int:
        return len(self.messages)


class ContextManager:
    """对话上下文管理器（支持多会话）"""

    def __init__(self, max_history_length: int = 20):
        self.max_history_length = max_history_length
        self.sessions: dict[int, ConversationMemory] = {}

    def get_session(self, dialogue_id: int) -> ConversationMemory:
        """获取或创建会话上下文"""
        if dialogue_id not in self.sessions:
            self.sessions[dialogue_id] = ConversationMemory(
                max_length=self.max_history_length
            )
        return self.sessions[dialogue_id]

    def add_message(self, dialogue_id: int, message: Message) -> None:
        """添加消息到指定会话"""
        session = self.get_session(dialogue_id)
        session.add_message(message)

    def get_context(self, dialogue_id: int, count: Optional[int] = None) -> List[Message]:
        """获取指定会话的上下文"""
        session = self.get_session(dialogue_id)
        if count is None:
            return session.get_all_messages()
        return session.get_recent_messages(count)

    def clear_session(self, dialogue_id: int) -> None:
        """清空指定会话"""
        if dialogue_id in self.sessions:
            self.sessions[dialogue_id].clear()

    def remove_session(self, dialogue_id: int) -> None:
        """删除指定会话"""
        if dialogue_id in self.sessions:
            del self.sessions[dialogue_id]
