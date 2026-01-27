"""
WordQuant API客户端
对接WorldQuant Brain平台的API
"""

import time
import json
from typing import Dict, Any, List, Optional
import httpx
from utils.logger import setup_logger
from utils.config_loader import get_config


class WordQuantClient:
    """
    WordQuant API客户端
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化WordQuant客户端

        Args:
            config_path: 配置文件路径
        """
        self.config = get_config(config_path)
        self.wq_config = self.config.get_section("wordquant")

        # 配置日志
        log_config = self.config.get_section("logging")
        self.logger = setup_logger(
            name="WordQuantClient",
            log_file=log_config.get("file", "logs/alpha_research.log"),
            level=log_config.get("level", "INFO"),
            max_size_mb=log_config.get("max_size_mb", 10),
            backup_count=log_config.get("backup_count", 5)
        )

        # API配置
        self.base_url = self.wq_config.get("base_url", "https://api.worldquantbrain.com")
        self.username = self.wq_config.get("username", "")
        self.password = self.wq_config.get("password", "")
        self.timeout = self.wq_config.get("timeout", 30)
        self.max_retries = self.wq_config.get("retry_times", 3)
        self.retry_delay = self.wq_config.get("retry_delay", 2)

        # 会话和认证
        self.session = None
        self.token = None

        self.logger.info(f"WordQuant客户端初始化完成，API地址: {self.base_url}")

    async def login(self) -> Dict[str, Any]:
        """
        登录WordQuant平台

        Returns:
            登录结果
        """
        url = f"{self.base_url}/authentication"

        payload = {
            "username": self.username,
            "password": self.password
        }

        headers = {
            "Content-Type": "application/json"
        }

        try:
            self.logger.info("正在登录WordQuant平台...")

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()

                result = response.json()

                # 保存token
                if "token" in result:
                    self.token = result["token"]
                    self.logger.info("登录成功，已获取token")
                    return {
                        "success": True,
                        "token": self.token,
                        "user": result.get("user", {})
                    }
                else:
                    self.logger.error(f"登录失败，响应中未找到token: {result}")
                    return {
                        "success": False,
                        "error": "登录失败，未获取到token"
                    }

        except httpx.HTTPStatusError as e:
            self.logger.error(f"登录失败: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP错误: {e.response.status_code}",
                "detail": e.response.text
            }
        except Exception as e:
            self.logger.error(f"登录异常: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "error_type": type(e).__name__
            }

    def _get_headers(self) -> Dict[str, str]:
        """
        获取请求头（包含认证token）

        Returns:
            请求头字典
        """
        headers = {
            "Content-Type": "application/json"
        }

        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        return headers

    async def get_data_sets(self) -> Dict[str, Any]:
        """
        获取数据集列表

        Returns:
            数据集列表
        """
        url = f"{self.base_url}/data-sets"

        return await self._call_api(url, method="GET")

    async def get_data_fields(self, data_set: Optional[str] = None) -> Dict[str, Any]:
        """
        获取数据字段列表

        Args:
            data_set: 数据集名称（可选）

        Returns:
            数据字段列表
        """
        url = f"{self.base_url}/data-fields"

        if data_set:
            url += f"?data_set={data_set}"

        return await self._call_api(url, method="GET")

    async def create_simulation(
        self,
        alpha: str,
        settings: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        创建回测

        Args:
            alpha: Alpha因子公式
            settings: 回测设置

        Returns:
            回测结果
        """
        url = f"{self.base_url}/simulations"

        # 默认设置
        default_settings = {
            "universe": "TOP3000",
            "start_date": "2020-01-01",
            "end_date": "2024-12-31",
            "frequency": "daily",
            "region": "USA",
            "neutralization": "SECTOR"
        }

        # 合并设置
        if settings:
            default_settings.update(settings)

        payload = {
            "alpha": alpha,
            "settings": default_settings
        }

        return await self._call_api(url, method="POST", data=payload)

    async def get_simulation(self, simulation_id: str) -> Dict[str, Any]:
        """
        获取回测结果

        Args:
            simulation_id: 回测ID

        Returns:
            回测结果
        """
        url = f"{self.base_url}/simulations/{simulation_id}"

        return await self._call_api(url, method="GET")

    async def check_alpha(self, alpha_id: str) -> Dict[str, Any]:
        """
        检查Alpha状态

        Args:
            alpha_id: Alpha ID

        Returns:
            检查结果
        """
        url = f"{self.base_url}/alphas/{alpha_id}/check"

        return await self._call_api(url, method="GET")

    async def get_user_alphas(self) -> Dict[str, Any]:
        """
        获取用户的Alpha列表

        Returns:
            Alpha列表
        """
        url = f"{self.base_url}/users/self/alphas"

        return await self._call_api(url, method="GET")

    async def _call_api(
        self,
        url: str,
        method: str = "GET",
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        调用API（带重试）

        Args:
            url: API地址
            method: 请求方法
            data: 请求数据

        Returns:
            API响应结果
        """
        for attempt in range(self.max_retries):
            try:
                self.logger.debug(f"调用API: {method} {url}，尝试 {attempt + 1}/{self.max_retries}")

                headers = self._get_headers()

                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    if method == "GET":
                        response = await client.get(url, headers=headers)
                    elif method == "POST":
                        response = await client.post(url, headers=headers, json=data)
                    elif method == "PATCH":
                        response = await client.patch(url, headers=headers, json=data)
                    else:
                        return {
                            "success": False,
                            "error": f"不支持的HTTP方法: {method}"
                        }

                    response.raise_for_status()

                    result = response.json()
                    self.logger.info(f"API调用成功: {method} {url}")

                    return {
                        "success": True,
                        "data": result,
                        "raw": result
                    }

            except httpx.HTTPStatusError as e:
                self.logger.error(f"API调用失败: {e.response.status_code} - {e.response.text}")

                # 如果是401未授权，尝试重新登录
                if e.response.status_code == 401 and attempt < self.max_retries - 1:
                    self.logger.info("Token过期，尝试重新登录...")
                    login_result = await self.login()
                    if login_result["success"]:
                        time.sleep(self.retry_delay)
                        continue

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

    # 同步方法封装
    def login_sync(self) -> Dict[str, Any]:
        """
        同步登录
        """
        import asyncio
        return asyncio.run(self.login())

    def get_data_fields_sync(self, data_set: Optional[str] = None) -> Dict[str, Any]:
        """
        同步获取数据字段
        """
        import asyncio
        return asyncio.run(self.get_data_fields(data_set))

    def create_simulation_sync(
        self,
        alpha: str,
        settings: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        同步创建回测
        """
        import asyncio
        return asyncio.run(self.create_simulation(alpha, settings))

    def get_simulation_sync(self, simulation_id: str) -> Dict[str, Any]:
        """
        同步获取回测结果
        """
        import asyncio
        return asyncio.run(self.get_simulation(simulation_id))