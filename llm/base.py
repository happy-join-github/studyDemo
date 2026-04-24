"""LLM基类 - LangChain接口"""

from abc import ABC
from typing import List, Optional, Any, Dict
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.outputs import ChatResult, ChatGeneration
from langchain_core.callbacks import CallbackManagerForLLMRun
from pydantic import Field

from config import get_settings
from models.message import Message, MessageRole


class LangChainLLM(BaseChatModel):
    """
    LangChain封装的聊天模型
    
    兼容现有的LLM调用接口，同时支持LangChain生态
    """

    model_name: str = Field(default="gpt-3.5-turbo")
    temperature: float = Field(default=0.7)
    max_tokens: int = Field(default=1000)
    
    @property
    def _llm_type(self) -> str:
        return "custom_chat"

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        """同步生成（LangChain要求）"""
        raise NotImplementedError("请使用异步方法 async_generate")

    async def agenerate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        """异步生成（实际调用）"""
        raise NotImplementedError("请使用 async_generate 方法")

    async def async_generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> str:
        """
        异步生成回复
        
        Args:
            messages: LangChain消息列表
            stop: 停止词
            
        Returns:
            生成的回复文本
        """
        raise NotImplementedError("子类必须实现")

    async def generate(
        self,
        messages: List[Message],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        生成回复（兼容现有接口）
        
        Args:
            messages: 对话历史消息
            system_prompt: 系统提示词
            temperature: 温度参数
            max_tokens: 最大token数
            
        Returns:
            生成的回复文本
        """
        raise NotImplementedError("子类必须实现")

    async def embed(self, text: str) -> List[float]:
        """
        获取文本向量
        
        Args:
            text: 输入文本
            
        Returns:
            向量列表
        """
        raise NotImplementedError("子类必须实现")

    async def detect_intent(self, text: str) -> str:
        """
        检测意图
        
        Args:
            text: 输入文本
            
        Returns:
            意图名称
        """
        raise NotImplementedError("子类必须实现")

    async def analyze_sentiment(self, text: str) -> float:
        """
        分析情感
        
        Args:
            text: 输入文本
            
        Returns:
            情感值 (-1 到 1)
        """
        raise NotImplementedError("子类必须实现")

    def messages_to_langchain(self, messages: List[Message], system_prompt: Optional[str] = None) -> List[BaseMessage]:
        """
        将Message列表转换为LangChain消息列表
        
        Args:
            messages: 消息列表
            system_prompt: 系统提示词
            
        Returns:
            LangChain消息列表
        """
        lc_messages: List[BaseMessage] = []
        
        if system_prompt:
            lc_messages.append(SystemMessage(content=system_prompt))
        
        for msg in messages:
            if msg.role == MessageRole.USER:
                lc_messages.append(HumanMessage(content=msg.content))
            elif msg.role == MessageRole.ASSISTANT:
                lc_messages.append(AIMessage(content=msg.content))
            elif msg.role == MessageRole.SYSTEM:
                lc_messages.append(SystemMessage(content=msg.content))
        
        return lc_messages
