"""
AI Provider 抽象基类
定义统一的 AI 对话接口规范，实际模型（DeepSeek/OpenAI/Gemini）实现此接口
通过依赖注入切换不同的 AI 后端
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncIterator


@dataclass
class ChatOptions:
    """对话参数"""
    deep_think: bool = False
    web_search: bool = False
    temperature: float = 0.7
    max_tokens: int = 2048


@dataclass
class StreamChunk:
    """流式响应的单个数据块"""
    type: str  # 'text' | 'think' | 'sources' | 'done' | 'error'
    content: str = ""
    sources: list[dict] = field(default_factory=list)


class BaseAIProvider(ABC):
    """
    AI 对话抽象接口
    新增 AI 模型只需实现此接口并注册到 AIProviderRegistry
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """提供商标识，如 'deepseek', 'openai'"""
        ...

    @abstractmethod
    async def stream_chat(
        self,
        messages: list[dict],
        system_prompt: str,
        options: ChatOptions,
    ) -> AsyncIterator[StreamChunk]:
        """流式对话：逐个 yield 数据块（用于 SSE）"""
        ...

    @abstractmethod
    async def chat(
        self,
        messages: list[dict],
        system_prompt: str,
        options: ChatOptions,
    ) -> str:
        """非流式对话：一次性返回完整回复（降级方案）"""
        ...

    @abstractmethod
    async def web_search(self, query: str) -> list[dict]:
        """联网搜索（如 provider 支持）"""
        ...
