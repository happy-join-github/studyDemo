"""对话状态跟踪器 (Dialogue State Tracker)"""

from datetime import datetime
from typing import Optional, List, Dict

from models.state import DialogueState, Intent, KnowledgePoint


class DialogueStateTracker:
    """对话状态跟踪器"""

    def __init__(self):
        self.states: dict[int, DialogueState] = {}

    def get_or_create_state(self, dialogue_id: int, user_id: Optional[int] = None) -> DialogueState:
        """获取或创建对话状态"""
        if dialogue_id not in self.states:
            self.states[dialogue_id] = DialogueState(
                dialogue_id=dialogue_id,
                user_id=user_id
            )
        return self.states[dialogue_id]

    def update_state(
        self,
        dialogue_id: int,
        intent: Optional[Intent] = None,
        entities: Optional[Dict[str, str]] = None,
        sentiment: Optional[float] = None,
        confusion_level: Optional[float] = None,
        knowledge_points: Optional[List[KnowledgePoint]] = None,
        metadata: Optional[Dict[str, str]] = None
    ) -> DialogueState:
        """
        更新对话状态

        Args:
            dialogue_id: 对话ID
            intent: 新识别的意图
            entities: 更新的实体
            sentiment: 情感值
            confusion_level: 困惑程度
            knowledge_points: 知识点列表
            metadata: 元数据

        Returns:
            更新后的状态
        """
        state = self.get_or_create_state(dialogue_id)

        if intent is not None:
            state.current_intent = intent
            state.intent_history.append(intent)

        if entities is not None:
            state.entities.update(entities)

        if sentiment is not None:
            state.sentiment = sentiment

        if confusion_level is not None:
            state.confusion_level = confusion_level

        if knowledge_points is not None:
            state.knowledge_points = knowledge_points

        if metadata is not None:
            state.metadata.update(metadata)

        state.turn_count += 1
        state.last_turn_at = datetime.utcnow()
        state.updated_at = datetime.utcnow()

        return state

    def get_state(self, dialogue_id: int) -> Optional[DialogueState]:
        """获取对话状态"""
        return self.states.get(dialogue_id)

    def increment_turn(self, dialogue_id: int) -> int:
        """增加对话轮次"""
        state = self.get_or_create_state(dialogue_id)
        state.turn_count += 1
        state.last_turn_at = datetime.utcnow()
        return state.turn_count

    def add_knowledge_point(
        self,
        dialogue_id: int,
        name: str,
        difficulty: float = 0.5,
        mastered: bool = False
    ) -> None:
        """添加知识点"""
        state = self.get_or_create_state(dialogue_id)
        kp = KnowledgePoint(name=name, difficulty=difficulty, mastered=mastered)
        state.knowledge_points.append(kp)

    def update_knowledge_mastery(
        self,
        dialogue_id: int,
        name: str,
        mastered: bool
    ) -> None:
        """更新知识点掌握状态"""
        state = self.get_or_create_state(dialogue_id)
        for kp in state.knowledge_points:
            if kp.name == name:
                kp.mastered = mastered
                break

    def remove_state(self, dialogue_id: int) -> None:
        """删除对话状态"""
        if dialogue_id in self.states:
            del self.states[dialogue_id]
