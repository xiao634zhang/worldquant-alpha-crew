"""
AI客户端
支持DeepSeek和Qwen3-vl-plus API调用
"""

import json
import time
from typing import Dict, Any, List, Optional
import httpx
from utils.logger import setup_logger
from utils.config_loader import get_config


class AIClient:
    """
    AI客户端基类
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化AI客户端

        Args:
            config_path: 配置文件路径
        """
        self.config = get_config(config_path)
        self.ai_config = self.config.get_section("ai")

        # 配置日志
        log_config = self.config.get_section("logging")
        self.logger = setup_logger(
            name="AIClient",
            log_file=log_config.get("file", "logs/alpha_research.log"),
            level=log_config.get("level", "INFO"),
            max_size_mb=log_config.get("max_size_mb", 10),
            backup_count=log_config.get("backup_count", 5)
        )

        # API配置
        self.api_key = self.ai_config.get("api_key", "")
        self.timeout = self.ai_config.get("timeout", 30)
        self.max_retries = self.ai_config.get("max_retries", 3)
        self.retry_delay = self.ai_config.get("retry_delay", 2)

        self.logger.info("AI客户端初始化完成")


class DeepSeekClient(AIClient):
    """
    DeepSeek API客户端
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化DeepSeek客户端

        Args:
            config_path: 配置文件路径
        """
        super().__init__(config_path)

        self.base_url = self.ai_config.get("base_url", "https://api.deepseek.com/v1")
        self.model = self.ai_config.get("model", "deepseek-chat")
        self.temperature = self.ai_config.get("temperature", 0.1)
        self.max_tokens = self.ai_config.get("max_tokens", 2000)

        self.logger.info(f"DeepSeek客户端初始化完成，模型: {self.model}")

    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        调用DeepSeek聊天API

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数

        Returns:
            API响应结果
        """
        url = f"{self.base_url}/chat/completions"

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens
        }

        return await self._call_api(url, headers, payload)

    async def _call_api(
        self,
        url: str,
        headers: Dict[str, str],
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        调用API（带重试）

        Args:
            url: API地址
            headers: 请求头
            payload: 请求体

        Returns:
            API响应结果
        """
        for attempt in range(self.max_retries):
            try:
                self.logger.debug(f"调用API，尝试 {attempt + 1}/{self.max_retries}")

                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(url, headers=headers, json=payload)
                    response.raise_for_status()

                    result = response.json()
                    self.logger.info(f"API调用成功")

                    return {
                        "success": True,
                        "content": result["choices"][0]["message"]["content"],
                        "usage": result.get("usage", {}),
                        "raw": result
                    }

            except httpx.HTTPStatusError as e:
                self.logger.error(f"API调用失败: {e.response.status_code} - {e.response.text}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return {
                    "success": False,
                    "error": f"HTTP错误: {e.response.status_code}",
                    "detail": e.response.text
                }

            except Exception as e:
                self.logger.error(f"API调用异常: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return {
                    "success": False,
                    "error": str(e),
                    "error_type": type(e).__name__
                }

        return {
            "success": False,
            "error": "重试次数耗尽"
        }

    def chat_sync(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        同步调用DeepSeek聊天API

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数

        Returns:
            API响应结果
        """
        import asyncio
        return asyncio.run(self.chat(messages, temperature, max_tokens))


class QwenVLClient(AIClient):
    """
    Qwen3-vl-plus API客户端（支持图片识别）
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化Qwen3-vl-plus客户端

        Args:
            config_path: 配置文件路径
        """
        super().__init__(config_path)

        self.qwen_config = self.ai_config.get("qwen", {})
        self.api_key = self.qwen_config.get("api_key", "")
        self.base_url = self.qwen_config.get("base_url", "https://dashscope.aliyuncs.com/compatible-mode/v1")
        self.model = self.qwen_config.get("model", "qwen-vl-plus")
        self.temperature = self.qwen_config.get("temperature", 0.1)
        self.max_tokens = self.qwen_config.get("max_tokens", 2000)

        self.logger.info(f"Qwen3-vl-plus客户端初始化完成，模型: {self.model}")

    async def chat(
        self,
        messages: List[Dict[str, Any]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        调用Qwen聊天API（支持图片）

        Args:
            messages: 消息列表（可包含图片）
            temperature: 温度参数
            max_tokens: 最大token数

        Returns:
            API响应结果
        """
        url = f"{self.base_url}/chat/completions"

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens
        }

        return await self._call_api(url, headers, payload)

    async def analyze_image(
        self,
        image_url: str,
        prompt: str
    ) -> Dict[str, Any]:
        """
        分析图片（如研报截图）

        Args:
            image_url: 图片URL或base64编码
            prompt: 分析提示

        Returns:
            分析结果
        """
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": image_url}},
                    {"type": "text", "text": prompt}
                ]
            }
        ]

        return await self.chat(messages)

    async def _call_api(
        self,
        url: str,
        headers: Dict[str, str],
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        调用API（带重试）

        Args:
            url: API地址
            headers: 请求头
            payload: 请求体

        Returns:
            API响应结果
        """
        for attempt in range(self.max_retries):
            try:
                self.logger.debug(f"调用Qwen API，尝试 {attempt + 1}/{self.max_retries}")

                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(url, headers=headers, json=payload)
                    response.raise_for_status()

                    result = response.json()
                    self.logger.info(f"Qwen API调用成功")

                    return {
                        "success": True,
                        "content": result["choices"][0]["message"]["content"],
                        "usage": result.get("usage", {}),
                        "raw": result
                    }

            except httpx.HTTPStatusError as e:
                self.logger.error(f"Qwen API调用失败: {e.response.status_code} - {e.response.text}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return {
                    "success": False,
                    "error": f"HTTP错误: {e.response.status_code}",
                    "detail": e.response.text
                }

            except Exception as e:
                self.logger.error(f"Qwen API调用异常: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return {
                    "success": False,
                    "error": str(e),
                    "error_type": type(e).__name__
                }

        return {
            "success": False,
            "error": "重试次数耗尽"
        }

    def chat_sync(
        self,
        messages: List[Dict[str, Any]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        同步调用Qwen聊天API

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数

        Returns:
            API响应结果
        """
        import asyncio
        return asyncio.run(self.chat(messages, temperature, max_tokens))


def get_ai_client(model: str = "deepseek", config_path: str = "config.yaml"):
    """
    获取AI客户端工厂函数

    Args:
        model: 模型名称 (deepseek, qwen)
        config_path: 配置文件路径

    Returns:
        AI客户端实例
    """
    if model == "deepseek":
        return DeepSeekClient(config_path)
    elif model == "qwen":
        return QwenVLClient(config_path)
    else:
        raise ValueError(f"不支持的模型: {model}")