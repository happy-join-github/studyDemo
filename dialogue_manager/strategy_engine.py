"""对话策略引擎"""

from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from models.state import DialogueState, Intent


class ResponseStrategy(str, Enum):
    """响应策略枚举"""
    HELPFUL = "helpful"           # helpful 助手策略
    EXPLAIN = "explain"           # 解释性策略
    GUIDE = "guide"               # 引导性策略
    QUIZ = "quiz"                 # 提问测试策略
    ENCOURAGE = "encourage"       # 鼓励性策略
    CLARIFY = "clarify"           # 澄清确认策略
    SUMMARIZE = "summarize"       # 总结归纳策略


class StrategyConfig(BaseModel):
    """策略配置"""
    name: ResponseStrategy
    priority: int = 0
    conditions: Dict[str, Any] = {}


class StrategyEngine:
    """对话策略引擎"""

    # 意图到策略的映射
    INTENT_STRATEGY_MAP: Dict[Intent, List[ResponseStrategy]] = {
        Intent.GREETING: [ResponseStrategy.HELPFUL, ResponseStrategy.ENCOURAGE],
        Intent.QUESTION: [ResponseStrategy.EXPLAIN, ResponseStrategy.HELPFUL],
        Intent.HOMEWORK_HELP: [ResponseStrategy.GUIDE, ResponseStrategy.EXPLAIN],
        Intent.KNOWLEDGE_EXPLAIN: [ResponseStrategy.EXPLAIN, ResponseStrategy.QUIZ],
        Intent.COURSE_QUERY: [ResponseStrategy.HELPFUL, ResponseStrategy.SUMMARIZE],
        Intent.CONFUSION: [ResponseStrategy.CLARIFY, ResponseStrategy.EXPLAIN],
        Intent.GOODBYE: [ResponseStrategy.ENCOURAGE],
        Intent.UNKNOWN: [ResponseStrategy.HELPFUL],
    }

    # 困惑度到策略调整
    CONFUSION_STRATEGY_ADJUSTMENT: Dict[str, float] = {
        "high_confusion": 1.5,    # 高困惑时增加clarify权重
        "medium_confusion": 1.0,
        "low_confusion": 0.8,
    }

    def __init__(self, default_strategy: ResponseStrategy = ResponseStrategy.HELPFUL):
        self.default_strategy = default_strategy
        self.strategy_history: dict[int, List[ResponseStrategy]] = {}

    def select_strategy(
        self,
        state: DialogueState,
        previous_strategy: Optional[ResponseStrategy] = None
    ) -> ResponseStrategy:
        """
        根据对话状态选择最优策略

        Args:
            state: 当前对话状态
            previous_strategy: 上一次使用的策略

        Returns:
            选中的响应策略
        """
        dialogue_id = state.dialogue_id

        # 获取当前意图对应的候选策略
        candidate_strategies = self.INTENT_STRATEGY_MAP.get(
            state.current_intent,
            [self.default_strategy]
        )

        # 根据困惑度调整策略选择
        confusion_factor = self._get_confusion_factor(state.confusion_level)

        # 如果困惑度高，优先使用clarify策略
        if confusion_factor > 1.2 and ResponseStrategy.CLARIFY in candidate_strategies:
            selected = ResponseStrategy.CLARIFY
        # 避免连续使用相同策略
        elif previous_strategy and previous_strategy in candidate_strategies:
            # 尝试选择其他策略
            other_strategies = [s for s in candidate_strategies if s != previous_strategy]
            selected = other_strategies[0] if other_strategies else candidate_strategies[0]
        else:
            selected = candidate_strategies[0]

        # 记录策略历史
        if dialogue_id not in self.strategy_history:
            self.strategy_history[dialogue_id] = []
        self.strategy_history[dialogue_id].append(selected)

        return selected

    def _get_confusion_factor(self, confusion_level: float) -> float:
        """根据困惑度获取调整因子"""
        if confusion_level >= 0.7:
            return self.CONFUSION_STRATEGY_ADJUSTMENT["high_confusion"]
        elif confusion_level >= 0.4:
            return self.CONFUSION_STRATEGY_ADJUSTMENT["medium_confusion"]
        else:
            return self.CONFUSION_STRATEGY_ADJUSTMENT["low_confusion"]

    def get_system_prompt_for_strategy(self, strategy: ResponseStrategy) -> str:
        """
        获取策略对应的系统提示词

        Args:
            strategy: 响应策略

        Returns:
            系统提示词
        """
        prompts = {
            ResponseStrategy.HELPFUL: "你是一个helpful的教学助手，耐心回答学生的问题。",
            ResponseStrategy.EXPLAIN: "你是一个专业的教师，用清晰易懂的方式解释知识点。",
            ResponseStrategy.GUIDE: "你是一个引导者，通过提问和提示帮助学生自己找到答案。",
            ResponseStrategy.QUIZ: "你是一个出题者，根据学生的掌握情况提出合适的问题来检验学习效果。",
            ResponseStrategy.ENCOURAGE: "你是一个温暖的导师，多给予学生鼓励和肯定。",
            ResponseStrategy.CLARIFY: "你是一个耐心的倾听者，先确认学生的疑问是什么。",
            ResponseStrategy.SUMMARIZE: "你是一个总结者，帮助学生梳理和归纳知识点。",
        }
        return prompts.get(strategy, prompts[ResponseStrategy.HELPFUL])

    def get_strategy_history(self, dialogue_id: int) -> List[ResponseStrategy]:
        """获取策略选择历史"""
        return self.strategy_history.get(dialogue_id, [])
