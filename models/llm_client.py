"""大模型API统一调用客户端 - OpenAI兼容格式"""
import json
import logging
from typing import AsyncGenerator, Optional

import httpx
from config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """统一大模型调用客户端，通过OpenAI兼容接口调用不同模型"""

    def __init__(self):
        self._clients: dict[str, httpx.AsyncClient] = {}

    def _get_client(self, model_id: str) -> httpx.AsyncClient:
        """获取或创建指定模型的HTTP客户端"""
        if model_id not in self._clients:
            config = settings.model_configs.get(model_id)
            if not config:
                raise ValueError(f"模型 {model_id} 不可用，请检查API Key配置")
            self._clients[model_id] = httpx.AsyncClient(
                base_url=config["base_url"],
                headers={
                    "Authorization": f"Bearer {config['api_key']}",
                    "Content-Type": "application/json",
                },
                timeout=60.0,
            )
        return self._clients[model_id]

    async def chat_stream(
        self,
        messages: list[dict],
        model_id: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncGenerator[str, None]:
        """
        流式调用大模型API

        Args:
            messages: 对话消息列表 [{"role": "user", "content": "..."}]
            model_id: 模型ID，默认使用settings.DEFAULT_MODEL
            temperature: 生成温度
            max_tokens: 最大生成token数

        Yields:
            流式输出的文本片段
        """
        model_id = model_id or settings.DEFAULT_MODEL
        config = settings.model_configs.get(model_id)
        if not config:
            raise ValueError(f"模型 {model_id} 不可用")

        client = self._get_client(model_id)
        payload = {
            "model": config["model"],
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }

        logger.info(f"调用模型: {model_id}, 消息数: {len(messages)}")

        try:
            async with client.stream(
                "POST",
                "/chat/completions",
                json=payload,
            ) as response:
                if response.status_code != 200:
                    error_text = await response.aread()
                    logger.error(f"API调用失败: {response.status_code} - {error_text}")
                    yield f"[错误] API调用失败 (HTTP {response.status_code})"
                    return

                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    if line.startswith("data: "):
                        data = line[6:]
                        if data.strip() == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data)
                            delta = chunk.get("choices", [{}])[0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue

        except httpx.TimeoutException:
            logger.error(f"模型 {model_id} 调用超时")
            yield "[错误] 请求超时，请稍后重试"
        except httpx.ConnectError:
            logger.error(f"模型 {model_id} 连接失败")
            yield "[错误] 无法连接到API服务，请检查网络"
        except Exception as e:
            logger.error(f"模型 {model_id} 调用异常: {e}")
            yield f"[错误] 调用异常: {str(e)}"

    async def chat(
        self,
        messages: list[dict],
        model_id: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> str:
        """
        非流式调用大模型API，返回完整响应

        Returns:
            模型生成的完整文本
        """
        model_id = model_id or settings.DEFAULT_MODEL
        config = settings.model_configs.get(model_id)
        if not config:
            raise ValueError(f"模型 {model_id} 不可用")

        client = self._get_client(model_id)
        payload = {
            "model": config["model"],
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }

        try:
            response = await client.post("/chat/completions", json=payload)
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"非流式调用失败: {e}")
            raise

    async def close(self):
        """关闭所有HTTP客户端"""
        for client in self._clients.values():
            await client.aclose()
        self._clients.clear()


# 全局单例
llm_client = LLMClient()
