"""OpenAI LLM实现 - LangChain版本"""

from typing import List, Optional, Any
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.outputs import ChatResult, ChatGeneration
from langchain_core.callbacks import CallbackManagerForLLMRun

from config import get_settings
from llm.base import LangChainLLM
from models.message import Message, MessageRole


class OpenAILLM(LangChainLLM):
    """OpenAI LLM实现 - 基于LangChain"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ):
        settings = get_settings()
        
        self.api_key = api_key or settings.llm_api_key
        self.base_url = base_url or settings.llm_base_url
        self.model_name = model or settings.llm_model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # 初始化LangChain的ChatOpenAI
        self._chat = ChatOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.model_name,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            streaming=False
        )
        
        # 初始化LangChain的OpenAIEmbeddings
        self._embeddings = OpenAIEmbeddings(
            api_key=settings.embedding_api_key,
            base_url=settings.embedding_base_url,
            model=settings.embedding_model
        )
        
        # 意图检测提示词
        self._intent_prompt = """请分析以下用户输入，判断其意图。

用户输入: {text}

可选意图:
- greeting: 问候
- question: 提问
- homework_help: 作业帮助
- knowledge_explain: 知识点解释
- course_query: 课程查询
- confusion: 表示困惑
- goodbye: 告别
- unknown: 未知

请只输出意图名称，不要其他内容。"""

        # 情感分析提示词
        self._sentiment_prompt = """请分析以下文本的情感倾向。

文本: {text}

请输出一个-1到1之间的数值:
- 1: 完全正面/兴奋
- 0: 中性
- -1: 完全负面/沮丧

只输出数值，不要其他内容。"""

    @property
    def _llm_type(self) -> str:
        return "openai_chat"

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        """同步生成"""
        response = self._chat.invoke(messages, stop=stop)
        return ChatResult(generations=[ChatGeneration(message=response)])

    async def agenerate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        """异步生成"""
        response = await self._chat.ainvoke(messages, stop=stop)
        return ChatResult(generations=[ChatGeneration(message=response)])

    async def async_generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> str:
        """异步生成回复"""
        response = await self._chat.ainvoke(messages, stop=stop)
        return response.content

    async def generate(
        self,
        messages: List[Message],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """生成回复（兼容现有接口）"""
        lc_messages = self.messages_to_langchain(messages, system_prompt)
        
        # 动态调整参数
        chat_params = {"model": self.model_name}
        if temperature is not None:
            chat_params["temperature"] = temperature
        else:
            chat_params["temperature"] = self.temperature
        if max_tokens is not None:
            chat_params["max_tokens"] = max_tokens
        else:
            chat_params["max_tokens"] = self.max_tokens
        
        # 使用临时ChatOpenAI实例
        chat = ChatOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            **chat_params
        )
        
        response = await chat.ainvoke(lc_messages)
        return response.content

    async def embed(self, text: str) -> List[float]:
        """获取文本向量"""
        return await self._embeddings.aembed_query(text)

    async def detect_intent(self, text: str) -> str:
        """检测意图"""
        prompt = self._intent_prompt.format(text=text)
        messages = [HumanMessage(content=prompt)]
        
        response = await self._chat.ainvoke(messages)
        return response.content.strip().lower()

    async def analyze_sentiment(self, text: str) -> float:
        """分析情感"""
        prompt = self._sentiment_prompt.format(text=text)
        messages = [HumanMessage(content=prompt)]
        
        response = await self._chat.ainvoke(messages)
        
        try:
            return float(response.content.strip())
        except ValueError:
            return 0.0
