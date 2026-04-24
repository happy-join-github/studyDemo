"""对话管理器主类"""

from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from models.message import Message, MessageRole, MessageCreate
from models.state import DialogueState, Intent
from dialogue_manager.context import ContextManager
from dialogue_manager.state_tracker import DialogueStateTracker
from dialogue_manager.strategy_engine import StrategyEngine, ResponseStrategy
from llm.base import LangChainLLM
from llm.openai_llm import OpenAILLM
from rag.retriever import RAGRetriever
from database.repositories.message_repository import MessageRepository


class DialogueManager:
    """对话管理器主类"""

    def __init__(
        self,
        db: AsyncSession,
        llm: Optional[LangChainLLM] = None
    ):
        settings = get_settings()

        # 初始化各模块
        self.db = db
        self.llm = llm or OpenAILLM()
        self.context_manager = ContextManager(max_history_length=settings.max_history_length)
        self.state_tracker = DialogueStateTracker()
        self.strategy_engine = StrategyEngine(default_strategy=ResponseStrategy.HELPFUL)
        self.rag_retriever = RAGRetriever(db)
        self.message_repo = MessageRepository(db)

        # 当前策略
        self.current_strategy: Optional[ResponseStrategy] = None

    async def process_message(
        self,
        dialogue_id: int,
        user_id: int,
        user_input: str
    ) -> str:
        """
        处理用户消息，生成回复

        Args:
            dialogue_id: 对话ID
            user_id: 用户ID
            user_input: 用户输入

        Returns:
            生成的回复
        """
        # 1. 检测意图和情感
        intent_str = await self.llm.detect_intent(user_input)
        sentiment = await self.llm.analyze_sentiment(user_input)

        # 转换意图字符串为枚举
        try:
            intent = Intent(intent_str)
        except ValueError:
            intent = Intent.UNKNOWN

        # 2. 更新对话状态
        state = self.state_tracker.update_state(
            dialogue_id=dialogue_id,
            intent=intent,
            sentiment=sentiment,
            confusion_level=max(0, -sentiment) if sentiment < 0 else 0
        )

        # 3. 保存用户消息
        user_message = await self.message_repo.create(
            MessageCreate(
                dialogue_id=dialogue_id,
                role=MessageRole.USER,
                content=user_input
            )
        )
        self.context_manager.add_message(dialogue_id, user_message)

        # 4. 选择策略
        self.current_strategy = self.strategy_engine.select_strategy(
            state,
            self.current_strategy
        )

        # 5. 获取RAG检索结果
        rag_context = ""
        try:
            docs = await self.rag_retriever.retrieve(user_input)
            if docs:
                rag_context = "\n".join([f"- {content}" for content, _ in docs[:3]])
        except Exception:
            rag_context = ""

        # 6. 构建系统提示
        system_prompt = self._build_system_prompt(rag_context)

        # 7. 获取对话历史
        history = self.context_manager.get_context(dialogue_id)

        # 8. 调用LLM生成回复
        response = await self.llm.generate(
            messages=history,
            system_prompt=system_prompt
        )

        # 9. 保存助手回复
        assistant_message = await self.message_repo.create(
            MessageCreate(
                dialogue_id=dialogue_id,
                role=MessageRole.ASSISTANT,
                content=response
            )
        )
        self.context_manager.add_message(dialogue_id, assistant_message)

        # 10. 增加对话轮次
        self.state_tracker.increment_turn(dialogue_id)

        return response

    def _build_system_prompt(self, rag_context: str = "") -> str:
        """构建系统提示词"""
        base_prompt = self.strategy_engine.get_system_prompt_for_strategy(
            self.current_strategy or ResponseStrategy.HELPFUL
        )

        if rag_context:
            base_prompt += f"\n\n相关知识点:\n{rag_context}"

        return base_prompt

    async def get_dialogue_state(self, dialogue_id: int) -> Optional[DialogueState]:
        """获取对话状态"""
        return self.state_tracker.get_state(dialogue_id)

    async def get_dialogue_history(
        self,
        dialogue_id: int,
        limit: Optional[int] = None
    ) -> List[Message]:
        """获取对话历史"""
        if limit:
            return self.context_manager.get_context(dialogue_id, limit)
        return self.context_manager.get_context(dialogue_id)

    async def clear_dialogue(self, dialogue_id: int) -> None:
        """清空对话"""
        self.context_manager.clear_session(dialogue_id)
        self.state_tracker.remove_state(dialogue_id)

    async def reset(self) -> None:
        """重置管理器"""
        self.context_manager.sessions.clear()
        self.state_tracker.states.clear()
        self.current_strategy = None
