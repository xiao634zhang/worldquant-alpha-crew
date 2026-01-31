"""
WorldQuant API客户端
对接WorldQuant Brain平台的API
"""

import time
import json
from typing import Dict, Any, List, Optional
import httpx
from utils.logger import setup_logger
from utils.config_loader import get_config


class WorldQuantClient:
    """
    WorldQuant API客户端
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化WorldQuant客户端

        Args:
            config_path: 配置文件路径
        """
        self.config = get_config(config_path)
        self.wq_config = self.config.get_section("worldquant")

        # 配置日志
        log_config = self.config.get_section("logging")
        self.logger = setup_logger(
            name="WorldQuantClient",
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

        self.logger.info(f"WorldQuant客户端初始化完成，API地址: {self.base_url}")

    def login_sync(self) -> Dict[str, Any]:
        """
        同步登录WorldQuant平台（使用requests.Session()）

        Returns:
            登录结果
        """
        import requests
        
        url = f"{self.base_url}/authentication"
        
        try:
            self.logger.info("正在登录WorldQuant平台...")
            
            # 创建session
            self.session = requests.Session()
            
            # 设置认证
            self.session.auth = (self.username, self.password)
            
            # 发送登录请求
            response = self.session.post(url)
            response.raise_for_status()
            
            self.logger.info("登录成功")
            return {
                "success": True,
                "session": self.session
            }
            
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"登录失败: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP错误: {e.response.status_code}",
                "details": e.response.text
            }
        except Exception as e:
            self.logger.error(f"登录失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def login(self) -> Dict[str, Any]:
        """
        登录WorldQuant平台（异步方法，调用同步版本）

        Returns:
            登录结果
        """
        return self.login_sync()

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

    def get_data_fields_sync(
        self,
        instrument_type: str = 'EQUITY',
        region: str = 'USA',
        delay: int = 1,
        universe: str = 'TOP3000',
        dataset_id: str = '',
        search: str = ''
    ) -> Dict[str, Any]:
        """
        同步获取数据字段（参考machine_lib.py实现）

        Args:
            instrument_type: 证券类型（默认EQUITY）
            region: 区域（默认USA）
            delay: 延迟（默认1）
            universe: 股票池（默认TOP3000）
            dataset_id: 数据集ID（可选）
            search: 搜索关键词（可选）

        Returns:
            数据字段列表
        """
        import requests
        import time

        try:
            # 重新登录
            login_result = self.login_sync()
            if not login_result["success"]:
                return {
                    "success": False,
                    "error": "登录失败",
                    "data": []
                }

            # 获取session
            session = self.session

            # 构建URL（参考machine_lib.py）
            if len(search) == 0:
                url_template = f"{self.base_url}/data-fields?" + \
                    f"instrumentType={instrument_type}" + \
                    f"&region={region}&delay={str(delay)}&universe={universe}&dataset.id={dataset_id}&limit=50" + \
                    "&offset={x}"
                # 获取总数
                count_response = session.get(url_template.format(x=0))
                if count_response.status_code == 200:
                    count = count_response.json().get('count', 50)
                else:
                    count = 50
            else:
                url_template = f"{self.base_url}/data-fields?" + \
                    f"instrumentType={instrument_type}" + \
                    f"&region={region}&delay={str(delay)}&universe={universe}&limit=50" + \
                    f"&search={search}" + \
                    "&offset={x}"
                count = 100

            self.logger.info(f"开始获取数据字段，总数: {count}")

            # 分页获取
            datafields_list = []
            for x in range(0, count, 50):
                try:
                    response = session.get(url_template.format(x=x))
                    response.raise_for_status()

                    result = response.json()
                    datafields_list.append(result.get('results', []))

                    # 避免频率限制
                    time.sleep(1)

                except Exception as e:
                    self.logger.error(f"获取数据字段失败（offset={x}）: {str(e)}")
                    time.sleep(5)
                    # 重新登录
                    login_result = self.login_sync()
                    if login_result["success"]:
                        session = self.session
                        # 重试
                        response = session.get(url_template.format(x=x))
                        if response.status_code == 200:
                            datafields_list.append(response.json().get('results', []))

            # 展平列表
            datafields_list_flat = [item for sublist in datafields_list for item in sublist]

            self.logger.info(f"成功获取 {len(datafields_list_flat)} 个数据字段")

            return {
                "success": True,
                "data": datafields_list_flat,
                "count": len(datafields_list_flat)
            }

        except Exception as e:
            self.logger.error(f"获取数据字段失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "data": []
            }

    def get_data_sets_sync(
        self,
        instrument_type: str = 'EQUITY',
        region: str = 'USA',
        delay: int = 1,
        universe: str = 'TOP3000'
    ) -> Dict[str, Any]:
        """
        同步获取数据集列表（参考machine_lib.py实现）

        Args:
            instrument_type: 证券类型（默认EQUITY）
            region: 区域（默认USA）
            delay: 延迟（默认1）
            universe: 股票池（默认TOP3000）

        Returns:
            数据集列表
        """
        import requests

        try:
            # 重新登录
            login_result = self.login_sync()
            if not login_result["success"]:
                return {
                    "success": False,
                    "error": "登录失败",
                    "data": []
                }

            # 获取session
            session = self.session

            # 构建URL（参考machine_lib.py）
            url = f"{self.base_url}/data-sets?" + \
                f"instrumentType={instrument_type}&region={region}&delay={str(delay)}&universe={universe}"

            self.logger.info(f"获取数据集: {url}")

            response = session.get(url)
            response.raise_for_status()

            result = response.json()
            datasets = result.get('results', [])

            self.logger.info(f"成功获取 {len(datasets)} 个数据集")

            return {
                "success": True,
                "data": datasets,
                "count": len(datasets)
            }

        except Exception as e:
            self.logger.error(f"获取数据集失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "data": []
            }

    def create_simulation_sync(
        self,
        alpha: str,
        settings: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        同步创建回测（使用requests.Session()）
        参考machine_lib.py的正确实现
        """
        import requests
        import json

        try:
            # 确保已登录
            login_result = self.login_sync()
            if not login_result["success"]:
                return {
                    "success": False,
                    "error": "登录失败"
                }

            # 使用machine_lib.py的正确格式
            simulation_data = {
                'type': 'REGULAR',
                'settings': {
                    'instrumentType': 'EQUITY',
                    'region': 'USA',
                    'universe': 'TOP3000',
                    'delay': 1,
                    'decay': 20,
                    'neutralization': 'SECTOR',
                    'truncation': 0.08,
                    'pasteurization': 'ON',
                    'testPeriod': 'P0Y',  # 使用P0Y而不是P2Y
                    'unitHandling': 'VERIFY',
                    'nanHandling': 'ON',
                    'language': 'FASTEXPR',
                    'visualization': False,
                },
                'regular': alpha
            }

            # 合并设置
            if settings:
                if "settings" in settings:
                    simulation_data["settings"].update(settings["settings"])
                if "universe" in settings:
                    simulation_data["settings"]["universe"] = settings["universe"]
                if "region" in settings:
                    simulation_data["settings"]["region"] = settings["region"]
                if "decay" in settings:
                    simulation_data["settings"]["decay"] = settings["decay"]
                if "neutralization" in settings:
                    simulation_data["settings"]["neutralization"] = settings["neutralization"]

            self.logger.info(f"创建回测，公式: {alpha[:50]}...")
            self.logger.debug(f"回测设置: {simulation_data}")

            # 使用session.post，参考machine_lib.py
            response = self.session.post(
                'https://api.worldquantbrain.com/simulations',
                json=simulation_data
            )
            response.raise_for_status()

            # 从响应头获取Location（进度URL）
            if 'Location' not in response.headers:
                self.logger.error(f"响应中没有Location头: {response.headers}")
                return {
                    "success": False,
                    "error": "API响应中没有Location头"
                }

            progress_url = response.headers['Location']
            self.logger.info(f"回测创建成功，进度URL: {progress_url}")

            # 等待回测完成
            self.logger.info("等待回测完成...")
            max_retries = 60  # 最多等待60次
            retry_count = 0

            while retry_count < max_retries:
                try:
                    simulation_progress = self.session.get(progress_url)
                    simulation_progress.raise_for_status()

                    retry_after = simulation_progress.headers.get("Retry-After", 0)
                    if retry_after != "0" and float(retry_after) > 0:
                        self.logger.info(f"回测进行中，等待 {retry_after} 秒...")
                        import time
                        time.sleep(float(retry_after))
                        retry_count += 1
                        continue

                    # 检查状态
                    progress_result = simulation_progress.json()
                    status = progress_result.get("status", "")
                    
                    if status == "COMPLETE":
                        self.logger.info(f"回测完成: {progress_url}")
                        # 额外等待30秒，确保performance数据完全计算完成
                        import time
                        self.logger.info("等待performance数据计算完成（30秒）...")
                        time.sleep(30)
                        return {
                            "success": True,
                            "data": progress_result,
                            "simulation_id": progress_result.get("alpha", ""),
                            "progress_url": progress_url
                        }
                    elif status == "ERROR":
                        self.logger.error(f"回测出错: {progress_result}")
                        return {
                            "success": False,
                            "error": "回测执行出错",
                            "detail": progress_result
                        }
                    elif status == "WARNING":
                        self.logger.warning(f"回测完成但有警告: {progress_url}")
                        return {
                            "success": True,
                            "data": progress_result,
                            "simulation_id": progress_result.get("alpha", ""),
                            "progress_url": progress_url,
                            "warning": True
                        }
                    else:
                        self.logger.info(f"回测状态: {status}")
                        import time
                        time.sleep(10)  # 等待10秒后再检查
                        retry_count += 1

                except Exception as e:
                    self.logger.error(f"检查回测进度时出错: {str(e)}")
                    import time
                    time.sleep(10)
                    retry_count += 1

            # 超时
            self.logger.error(f"回测超时: {progress_url}")
            return {
                "success": False,
                "error": "回测超时"
            }

        except requests.exceptions.HTTPError as e:
            self.logger.error(f"创建回测失败: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP错误: {e.response.status_code}",
                "detail": e.response.text
            }
        except Exception as e:
            self.logger.error(f"创建回测异常: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    def get_simulation_sync(self, simulation_id: str) -> Dict[str, Any]:
        """
        同步获取回测结果（使用requests.Session()）
        """
        import requests

        try:
            # 确保已登录
            login_result = self.login_sync()
            if not login_result["success"]:
                return {
                    "success": False,
                    "error": "登录失败"
                }

            self.logger.info(f"获取回测结果，ID: {simulation_id}")

            response = self.session.get(
                f"{self.base_url}/simulations/{simulation_id}"
            )
            response.raise_for_status()

            result = response.json()
            self.logger.info(f"回测结果获取成功")

            return {
                "success": True,
                "data": result,
                "raw": result
            }

        except requests.exceptions.HTTPError as e:
            self.logger.error(f"获取回测结果失败: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP错误: {e.response.status_code}",
                "detail": e.response.text
            }
        except Exception as e:
            self.logger.error(f"获取回测结果异常: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    def get_alpha_details_sync(self, alpha_id: str) -> Dict[str, Any]:
        """
        同步获取Alpha详情（包含WorldQuant真实性能指标）
        
        Args:
            alpha_id: Alpha ID
            
        Returns:
            Alpha详情数据，包含is对象中的性能指标
        """
        import requests
    
        try:
            # 确保已登录
            login_result = self.login_sync()
            if not login_result["success"]:
                return {
                    "success": False,
                    "error": "登录失败"
                }
    
            self.logger.info(f"获取Alpha详情，ID: {alpha_id}")
    
            # 使用正确的端点：/alphas/{alpha_id}
            response = self.session.get(
                f"{self.base_url}/alphas/{alpha_id}"
            )
            response.raise_for_status()
    
            result = response.json()
            self.logger.info(f"Alpha详情获取成功")
    
            return {
                "success": True,
                "data": result,
                "raw": result
            }
    
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"获取Alpha详情失败: {e.response.status_code} - {e.response.text}")
            return {
                "success": False,
                "error": f"HTTP错误: {e.response.status_code}",
                "detail": e.response.text
            }
        except Exception as e:
            self.logger.error(f"获取Alpha详情异常: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }