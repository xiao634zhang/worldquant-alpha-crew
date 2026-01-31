"""
回测师智能体
调用WorldQuant平台API执行回测并返回指标
"""

import json
import os
import re
import time
from typing import Dict, Any, List
from crewai import Task
from agents.base_agent import BaseAgent
from tools.worldquant_client import WorldQuantClient


class BacktesterAgent(BaseAgent):
    """
    回测师智能体
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化回测师智能体

        Args:
            config_path: 配置文件路径
        """
        super().__init__(
            name="Backtester",
            role="量化回测专家",
            goal="执行Alpha因子回测并评估其绩效表现",
            backstory="你是一位资深的量化回测专家，精通各种回测方法和绩效评估指标。你能够准确评估Alpha因子的有效性，并提供详细的回测报告。",
            config_path=config_path
        )
        self.role = "量化回测专家"  # 添加role属性
        self.log_info("回测师智能体初始化完成")

        # 初始化WorldQuant客户端
        self.wq_client = WorldQuantClient(config_path)

        # 加载WorldQuant平台数据规范
        self.worldquant_fields = []
        self.worldquant_operators = []
        self.load_worldquant_specs()

        # 加载回测settings配置
        self.settings_config = self.config.get('backtest', {}).get('settings', {})

    def load_worldquant_specs(self):
        """加载WorldQuant平台的数据字段和操作符"""
        specs_file = 'worldquant_specs.json'
        operators_file = 'worldquant_operators.json'

        try:
            # 加载完整的数据规范
            if os.path.exists(specs_file):
                with open(specs_file, 'r', encoding='utf-8') as f:
                    specs = json.load(f)
                    # specs是一个数组，直接提取id
                    if isinstance(specs, list):
                        self.worldquant_fields = [f['id'] for f in specs if isinstance(f, dict) and 'id' in f]
                    else:
                        self.worldquant_fields = [f['id'] for f in specs.get('fields', [])]
                    self.log_info(f"从WorldQuant平台加载了 {len(self.worldquant_fields)} 个数据字段")
            else:
                self.log_warning(f"未找到 {specs_file}，将使用通用字段列表")
                self.worldquant_fields = ['cap', 'close', 'open', 'high', 'low', 'volume', 'returns', 'eps']

            # 加载操作符（从WorldQuant API爬取的完整列表）
            if os.path.exists(operators_file):
                with open(operators_file, 'r', encoding='utf-8') as f:
                    op_data = json.load(f)
                    operators = op_data.get('operators', [])
                    # 确保操作符是字典格式
                    if isinstance(operators, list):
                        self.worldquant_operators = [
                            op if isinstance(op, dict) else {'name': str(op), 'category': 'Unknown', 'definition': str(op)}
                            for op in operators
                        ]
                    else:
                        self.worldquant_operators = []
                    self.log_info(f"从WorldQuant API加载了 {len(self.worldquant_operators)} 个操作符")
            else:
                self.worldquant_operators = [
                    {'name': 'rank', 'category': 'Ranking', 'definition': 'rank(x)'},
                    {'name': 'zscore', 'category': 'Normalization', 'definition': 'zscore(x)'},
                    {'name': 'inverse', 'category': 'Math', 'definition': 'inverse(x)'},
                    {'name': 'ts_mean', 'category': 'Time Series', 'definition': 'ts_mean(x, d)'},
                    {'name': 'ts_stddev', 'category': 'Time Series', 'definition': 'ts_stddev(x, d)'},
                    {'name': 'ts_sum', 'category': 'Time Series', 'definition': 'ts_sum(x, d)'},
                    {'name': 'ts_max', 'category': 'Time Series', 'definition': 'ts_max(x, d)'},
                    {'name': 'ts_min', 'category': 'Time Series', 'definition': 'ts_min(x, d)'},
                    {'name': 'ts_rank', 'category': 'Time Series', 'definition': 'ts_rank(x, d)'},
                    {'name': 'ts_delta', 'category': 'Time Series', 'definition': 'ts_delta(x, d)'},
                    {'name': 'ts_corr', 'category': 'Time Series', 'definition': 'ts_corr(x, y, d)'},
                    {'name': 'delay', 'category': 'Time Series', 'definition': 'delay(x, d)'},
                    {'name': 'sign', 'category': 'Math', 'definition': 'sign(x)'},
                    {'name': 'abs', 'category': 'Math', 'definition': 'abs(x)'},
                    {'name': 'log', 'category': 'Math', 'definition': 'log(x)'},
                    {'name': 'exp', 'category': 'Math', 'definition': 'exp(x)'},
                    {'name': 'power', 'category': 'Math', 'definition': 'power(x, y)'},
                    {'name': 'sqrt', 'category': 'Math', 'definition': 'sqrt(x)'},
                    {'name': 'min', 'category': 'Cross-Sectional', 'definition': 'min(x, y)'},
                    {'name': 'max', 'category': 'Cross-Sectional', 'definition': 'max(x, y)'},
                    {'name': 'mean', 'category': 'Cross-Sectional', 'definition': 'mean(x)'},
                    {'name': 'stddev', 'category': 'Cross-Sectional', 'definition': 'stddev(x)'},
                    {'name': 'sum', 'category': 'Cross-Sectional', 'definition': 'sum(x)'}
                ]
                self.log_warning(f"未找到 {operators_file}，使用默认操作符列表")

        except Exception as e:
            self.log_error(f"加载WorldQuant数据规范失败: {str(e)}")
            # 使用默认值
            self.worldquant_fields = ['cap', 'close', 'open', 'high', 'low', 'volume', 'returns']
            self.worldquant_operators = [
                {'name': 'rank', 'category': 'Ranking', 'definition': 'rank(x)'},
                {'name': 'ts_mean', 'category': 'Time Series', 'definition': 'ts_mean(x, d)'},
                {'name': 'ts_stddev', 'category': 'Time Series', 'definition': 'ts_stddev(x, d)'},
                {'name': 'delay', 'category': 'Time Series', 'definition': 'delay(x, d)'}
            ]

    def create_backtest_task(
        self,
        formula: str,
        backtest_config: Dict[str, Any] = None
    ) -> Task:
        """
        创建回测任务

        Args:
            formula: Alpha因子公式
            backtest_config: 回测配置

        Returns:
            CrewAI Task对象
        """
        config = backtest_config or {}

        description = f"""
        执行以下Alpha因子的回测：

        公式: {formula}

        回测配置:
        - 股票池: {config.get('universe', 'all')}
        - 开始日期: {config.get('start_date', '2020-01-01')}
        - 结束日期: {config.get('end_date', '2024-12-31')}
        - 频率: {config.get('frequency', 'daily')}
        - 基准: {config.get('benchmark', '000300.SH')}

        请计算以下绩效指标：
        1. 年化收益率 (Annual Return)
        2. 夏普比率 (Sharpe Ratio)
        3. 最大回撤 (Max Drawdown)
        4. 信息比率 (Information Ratio)
        5. 胜率 (Win Rate)
        6. 换手率 (Turnover)

        返回详细的回测结果和绩效指标。
        """

        expected_output = """
        {
            "success": true,
            "formula": "使用的公式",
            "backtest_period": {
                "start_date": "开始日期",
                "end_date": "结束日期"
            },
            "performance": {
                "annual_return": 年化收益率,
                "sharpe_ratio": 夏普比率,
                "max_drawdown": 最大回撤,
                "information_ratio": 信息比率,
                "win_rate": 胜率,
                "turnover": 换手率
            },
            "equity_curve": "净值曲线数据"
        }
        """

        return self.create_task(
            description=description,
            expected_output=expected_output
        )

    def execute_backtest(
        self,
        formula: str,
        backtest_config: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        执行回测（使用真实WorldQuant API）

        Args:
            formula: Alpha因子公式
            backtest_config: 回测配置

        Returns:
            回测结果
        """
        try:
            self.log_info("开始执行回测")

            # 【重要】先验证公式中的字段是否都在WorldQuant平台存在
            validation_result = self.validate_formula(formula)
            if not validation_result["valid"]:
                error_msg = f"公式包含不存在的WorldQuant字段: {', '.join(validation_result['missing_fields'])}"
                self.log_error(error_msg)
                return {
                    "success": False,
                    "error": error_msg,
                    "validation": validation_result,
                    "hint": "请使用worldquant_specs.json中列出的真实字段"
                }

            if validation_result["missing_count"] > 0:
                warning_msg = f"⚠️ 警告: 公式包含 {validation_result['missing_count']} 个不存在的字段: {', '.join(validation_result['missing_fields'][:5])}"
                self.log_warning(warning_msg)
                # 继续执行，但返回警告

            self.log_info(f"公式验证通过，使用的字段: {', '.join(validation_result['matched_fields'][:5])}")

            config = backtest_config or {}

            # 转换配置格式
            wq_settings = {
                "universe": config.get("universe", "TOP3000"),
                "start_date": config.get("start_date", "2020-01-01"),
                "end_date": config.get("end_date", "2024-12-31"),
                "frequency": config.get("frequency", "daily"),
                "region": "USA",
                "neutralization": "SECTOR"
            }

            # 调用WorldQuant API创建回测
            sim_result = self.wq_client.create_simulation_sync(formula, wq_settings)

            if not sim_result["success"]:
                self.log_error(f"创建回测失败: {sim_result['error']}")
                return {
                    "success": False,
                    "error": sim_result["error"],
                    "detail": sim_result.get("detail", "")
                }

            sim_data = sim_result["data"]

            # 获取回测结果
            simulation_id = sim_data.get("id") or sim_data.get("simulation_id")
            if not simulation_id:
                return {
                    "success": False,
                    "error": "未获取到回测ID"
                }

            self.log_info(f"回测已创建，ID: {simulation_id}")

            # 获取回测详细结果
            result_result = self.wq_client.get_simulation_sync(simulation_id)

            if not result_result["success"]:
                self.log_error(f"获取回测结果失败: {result_result['error']}")
                return {
                    "success": False,
                    "error": result_result["error"]
                }

            result_data = result_result["data"]

            # 添加调试日志查看simulation数据结构
            self.log_info(f"Simulation数据键: {list(result_data.keys()) if isinstance(result_data, dict) else type(result_data)}")
            if isinstance(result_data, dict):
                self.log_info(f"Simulation数据样本: {dict(list(result_data.items())[:5])}")
                # 检查是否有is对象（WorldQuant性能指标）
                if "is" in result_data:
                    self.log_info(f"发现is对象！键: {list(result_data['is'].keys())}")
                    self.log_info(f"is数据样本: {dict(list(result_data['is'].items())[:5])}")
                # 检查是否有alpha对象
                if "alpha" in result_data:
                    self.log_info(f"发现alpha对象: {result_data['alpha']}")

            # 直接检查simulation数据中是否包含性能指标
            performance = None
            
            if isinstance(result_data, dict) and "is" in result_data:
                # simulation数据中直接包含性能指标
                self.log_info("从simulation数据中直接提取性能指标")
                performance = self._parse_worldquant_performance(result_data)
            else:
                # 尝试获取Alpha详情
                alpha_id = None
                if isinstance(result_data, dict):
                    alpha_id = result_data.get("alpha")  # alpha字段直接是字符串ID
                
                if alpha_id:
                    self.log_info(f"从simulation数据中找到alpha_id: {alpha_id}")
                    alpha_details_result = self.wq_client.get_alpha_details_sync(alpha_id)
                    
                    if alpha_details_result["success"]:
                        alpha_data = alpha_details_result["data"]
                        performance = self._parse_worldquant_performance(alpha_data)
                        self.log_info(f"Alpha详情获取成功")
                    else:
                        self.log_warning(f"获取Alpha详情失败: {alpha_details_result.get('error', '未知错误')}")
                        performance = self._parse_performance(result_data)
                else:
                    self.log_info("simulation数据中没有找到alpha_id，直接使用simulation数据")
                    performance = self._parse_performance(result_data)

            result = {
                "success": True,
                "formula": formula,
                "simulation_id": simulation_id,
                "backtest_period": {
                    "start_date": config.get("start_date", "2020-01-01"),
                    "end_date": config.get("end_date", "2024-12-31")
                },
                "performance": performance,
                "raw_data": result_data,
                "alpha_details": alpha_data if alpha_details_result["success"] else None
            }

            self.log_info(f"回测完成，适配度: {performance.get('fitness', 0):.2f}, 夏普比率: {performance.get('sharpe', 0):.2f}")
            return result

        except Exception as e:
            return self.handle_error(e, "执行回测时发生错误")

    def validate_formula(self, formula: str) -> Dict[str, Any]:
        """
        验证公式中使用的字段是否都在WorldQuant平台存在

        Args:
            formula: Alpha因子公式

        Returns:
            验证结果
        """
        # 从公式字符串中提取字段名
        pattern = r'\b[a-z_][a-z0-9_]*\b'
        all_words = set(re.findall(pattern, formula.lower()))

        # 从worldquant_operators中提取操作符名称（现在它包含字典）
        operator_names = [op.get('name', '') for op in self.worldquant_operators if isinstance(op, dict)]
        
        # 过滤掉操作符、关键字和常见参数
        keywords = set(operator_names + [
            'if', 'else', 'and', 'or', 'not', 'true', 'false', 'null',
            'x', 'n', 'y', 'abs', 'log', 'exp', 'sign', 'sqrt', 'power',
            # WorldQuant常见参数
            'scale', 'longscale', 'shortscale', 'delay', 'decay', 'truncation',
            'pasteurization', 'unithandling', 'nanhandling', 'maxtrade',
            'language', 'visualization', 'region', 'universe', 'neutralization',
            'instrumenttype', 'freq', 'frequency', 'start_date', 'end_date'
        ])

        # 获取公式中实际使用的字段
        formula_fields = list(all_words - keywords)

        # 验证字段是否存在
        worldquant_field_set = set(self.worldquant_fields)
        missing_fields = [f for f in formula_fields if f not in worldquant_field_set]
        matched_fields = [f for f in formula_fields if f in worldquant_field_set]

        self.log_info(f"公式验证: 共使用 {len(formula_fields)} 个字段，匹配 {len(matched_fields)} 个，缺失 {len(missing_fields)} 个")

        return {
            "valid": len(missing_fields) == 0,
            "matched_fields": matched_fields,
            "missing_fields": missing_fields,
            "total_used": len(formula_fields),
            "matched_count": len(matched_fields),
            "missing_count": len(missing_fields)
        }

    def _parse_worldquant_performance(self, alpha_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析WorldQuant Alpha详情中的性能指标（参考machine_lib.py）
        
        Args:
            alpha_data: Alpha详情数据
            
        Returns:
            WorldQuant性能指标字典
        """
        try:
            # WorldQuant性能指标在"is"对象中
            is_data = alpha_data.get("is", {})
            
            # 添加调试日志
            self.log_info(f"Alpha数据结构: {list(alpha_data.keys()) if isinstance(alpha_data, dict) else type(alpha_data)}")
            if isinstance(alpha_data, dict) and "is" in alpha_data:
                self.log_info(f"is对象键: {list(is_data.keys())}")
                self.log_info(f"is数据样本: {dict(list(is_data.items())[:5])}")
            
            performance = {
                "fitness": is_data.get("fitness", 0),
                "sharpe": is_data.get("sharpe", 0),
                "turnover": is_data.get("turnover", 0),
                "margin": is_data.get("margin", 0),
                "longCount": is_data.get("longCount", 0),
                "shortCount": is_data.get("shortCount", 0),
                # 保留旧指标以便兼容
                "annual_return": 0,
                "sharpe_ratio": is_data.get("sharpe", 0),
                "max_drawdown": 0,
                "information_ratio": 0,
                "win_rate": 0
            }
            
            return performance
            
        except Exception as e:
            self.log_error(f"解析WorldQuant性能指标时发生错误: {str(e)}")
            return {
                "fitness": 0,
                "sharpe": 0,
                "turnover": 0,
                "margin": 0,
                "longCount": 0,
                "shortCount": 0
            }

    def _parse_performance(self, result_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析绩效指标

        Args:
            result_data: 回测结果数据

        Returns:
            绩效指标字典
        """
        # 根据实际API响应格式解析
        # 这里需要根据真实的API响应格式调整
        performance = {
            "annual_return": result_data.get("annual_return", 0),
            "sharpe_ratio": result_data.get("sharpe", 0),
            "max_drawdown": result_data.get("max_drawdown", 0),
            "information_ratio": result_data.get("information_ratio", 0),
            "win_rate": result_data.get("win_rate", 0),
            "turnover": result_data.get("turnover", 0)
        }

        return performance

    # ==================== 批量回测功能 ====================

    def login_with_retry(self, max_retries: int = 3, retry_delay: int = 5) -> bool:
        """
        带重试机制的登录

        Args:
            max_retries: 最大重试次数
            retry_delay: 重试延迟（秒）

        Returns:
            是否登录成功
        """
        for attempt in range(max_retries):
            try:
                self.log_info(f"[登录] 尝试登录 ({attempt + 1}/{max_retries})...")
                result = self.wq_client.login_sync()

                if result['success']:
                    self.log_info(f"[登录] ✅ 登录成功")
                    return True
                else:
                    self.log_error(f"[登录] ❌ 登录失败: {result['error']}")
                    if attempt < max_retries - 1:
                        self.log_info(f"[登录] 等待 {retry_delay} 秒后重试...")
                        time.sleep(retry_delay)

            except Exception as e:
                self.log_error(f"[登录] ❌ 登录异常: {str(e)}")
                if attempt < max_retries - 1:
                    self.log_info(f"[登录] 等待 {retry_delay} 秒后重试...")
                    time.sleep(retry_delay)

        return False

    def load_formulas(self, formula_file: str) -> List[Dict[str, Any]]:
        """
        加载公式列表

        Args:
            formula_file: 公式文件路径

        Returns:
            公式列表
        """
        with open(formula_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        results = data.get('results', [])
        formulas = []

        for r in results:
            formula_data = r.get('formula', {})
            if formula_data.get('formula'):
                formulas.append({
                    'title': r.get('report_title', ''),
                    'formula_name': formula_data.get('formula_name', ''),
                    'formula': formula_data.get('formula', ''),
                    'fields_used': formula_data.get('fields_used', [])
                })

        self.log_info(f"[加载] 成功加载 {len(formulas)} 条公式")
        return formulas

    def group_formulas(self, formulas: List[Dict[str, Any]], group_size: int = 3) -> List[List[Dict[str, Any]]]:
        """
        将公式分组

        Args:
            formulas: 公式列表
            group_size: 每组大小（默认3）

        Returns:
            分组后的公式列表
        """
        groups = []
        for i in range(0, len(formulas), group_size):
            group = formulas[i:i + group_size]
            groups.append(group)

        self.log_info(f"[分组] 将 {len(formulas)} 条公式分成 {len(groups)} 组，每组 {group_size} 条")
        return groups

    def generate_simulation_data(
        self,
        formulas: List[Dict[str, Any]],
        decay: int = 20,
        region: str = "USA",
        universe: str = "TOP3000",
        neutralization: str = "SECTOR"
    ) -> Dict[str, Any]:
        """
        生成多回测数据（从配置文件读取settings参数）

        Args:
            formulas: 公式列表
            decay: 衰减参数（会覆盖配置文件中的值）
            region: 区域（会覆盖配置文件中的值）
            universe: 股票池（会覆盖配置文件中的值）
            neutralization: 中性化（会覆盖配置文件中的值）

        Returns:
            多回测请求数据
        """
        sim_data_list = []

        # 构建settings（配置文件 + 函数参数覆盖）
        settings = self.settings_config.copy()
        settings['decay'] = decay  # 覆盖decay
        settings['region'] = region  # 覆盖region
        settings['universe'] = universe  # 覆盖universe
        settings['neutralization'] = neutralization  # 覆盖neutralization

        for formula_info in formulas:
            formula = formula_info['formula']
            sim_data = {
                'type': 'REGULAR',
                'settings': settings,
                'regular': formula
            }
            sim_data_list.append(sim_data)

        # 包装成multi-simulation格式
        return {
            'type': 'SIMULATION_GROUP',
            'simulations': sim_data_list
        }

    def save_progress(self, group_index: int, completed_groups: List[int], results: List[Dict[str, Any]], progress_file: str = "batch_backtest_progress.json"):
        """
        保存进度

        Args:
            group_index: 当前组索引
            completed_groups: 已完成的组索引列表
            results: 回测结果列表
            progress_file: 进度文件路径
        """
        progress = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'current_group': group_index,
            'completed_groups': completed_groups,
            'results': results
        }

        with open(progress_file, 'w', encoding='utf-8') as f:
            json.dump(progress, f, ensure_ascii=False, indent=2)

        self.log_info(f"[进度] 进度已保存，当前组: {group_index + 1}/{len(completed_groups)}")

    def load_progress(self, progress_file: str = "batch_backtest_progress.json") -> Dict[str, Any]:
        """
        加载进度

        Args:
            progress_file: 进度文件路径

        Returns:
            进度信息
        """
        if not os.path.exists(progress_file):
            return {
                'current_group': 0,
                'completed_groups': [],
                'results': []
            }

        with open(progress_file, 'r', encoding='utf-8') as f:
            progress = json.load(f)

        self.log_info(f"[进度] 加载进度，上次完成到第 {progress['current_group']} 组")
        return progress

    def wait_for_completion(self, progress_url: str, timeout: int = 3600) -> Dict[str, Any]:
        """
        等待回测完成

        Args:
            progress_url: 进度URL
            timeout: 超时时间（秒）

        Returns:
            回测结果
        """
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                session = self.wq_client.session
                response = session.get(progress_url)

                # 检查是否需要重试
                retry_after = response.headers.get("Retry-After", 0)
                if retry_after != "0" and int(retry_after) > 0:
                    self.log_info(f"[等待] 回测进行中，等待 {retry_after} 秒...")
                    time.sleep(int(retry_after))
                    continue

                result = response.json()
                status = result.get("status", "")

                if status == "COMPLETE":
                    self.log_info(f"[完成] 回测完成")
                    return result
                elif status == "ERROR":
                    self.log_error(f"[错误] 回测出错: {result}")
                    return result
                else:
                    self.log_info(f"[进行中] 回测状态: {status}")
                    time.sleep(10)

            except Exception as e:
                self.log_error(f"[异常] 等待回测时发生异常: {str(e)}")
                time.sleep(10)

        self.log_error(f"[超时] 回测超时")
        return {"status": "TIMEOUT"}

    def run_batch_backtest(
        self,
        formula_file: str,
        group_size: int = 3,
        start_group: int = 0,
        decay: int = 20,
        region: str = "USA",
        universe: str = "TOP3000",
        neutralization: str = "SECTOR",
        progress_file: str = "batch_backtest_progress.json"
    ) -> List[Dict[str, Any]]:
        """
        运行批量回测

        Args:
            formula_file: 公式文件路径
            group_size: 每组大小（默认3）
            start_group: 起始组索引（用于断点续传）
            decay: 衰减参数
            region: 区域
            universe: 股票池
            neutralization: 中性化
            progress_file: 进度文件路径

        Returns:
            回测结果列表
        """
        self.log_info("=" * 80)
        self.log_info("批量回测开始")
        self.log_info("=" * 80)

        # 加载公式
        formulas = self.load_formulas(formula_file)

        # 分组
        groups = self.group_formulas(formulas, group_size)

        # 加载进度
        progress = self.load_progress(progress_file)
        completed_groups = set(progress.get('completed_groups', []))
        results = progress.get('results', [])

        # 登录
        if not self.login_with_retry():
            self.log_error("[错误] 登录失败，无法继续")
            return results

        # 从start_group开始执行
        for group_index in range(start_group, len(groups)):
            group = groups[group_index]

            # 跳过已完成的组
            if group_index in completed_groups:
                self.log_info(f"[跳过] 第 {group_index + 1} 组已完成，跳过")
                continue

            self.log_info(f"\n{'=' * 80}")
            self.log_info(f"[组 {group_index + 1}/{len(groups)}] 开始回测")
            self.log_info(f"{'=' * 80}")

            # 检查登录状态，如果超时则重新登录
            try:
                # 发送一个测试请求
                test_response = self.wq_client.session.get('https://api.worldquantbrain.com/users/self')
                if test_response.status_code == 401:
                    self.log_info("[登录] 会话过期，重新登录...")
                    if not self.login_with_retry():
                        self.log_error("[错误] 重新登录失败，保存进度并退出")
                        self.save_progress(group_index, list(completed_groups), results, progress_file)
                        break
            except:
                self.log_info("[登录] 检查登录状态失败，重新登录...")
                if not self.login_with_retry():
                    self.log_error("[错误] 重新登录失败，保存进度并退出")
                    self.save_progress(group_index, list(completed_groups), results, progress_file)
                    break

            # 生成回测数据
            sim_data = self.generate_simulation_data(
                group,
                decay=decay,
                region=region,
                universe=universe,
                neutralization=neutralization
            )

            # 提交回测（逐个提交，参考machine_lib.py的实现）
            try:
                self.log_info(f"[提交] 提交 {len(group)} 条公式...")
                session = self.wq_client.session
                
                progress_urls = []
                
                for formula_info in group:
                    sim_data = self.generate_simulation_data(
                        [formula_info],  # 每次提交一条
                        decay=decay,
                        region=region,
                        universe=universe,
                        neutralization=neutralization
                    )
                    
                    # 只取单个simulation数据
                    single_sim = sim_data['simulations'][0]
                    
                    response = session.post(
                        'https://api.worldquantbrain.com/simulations',
                        json=single_sim
                    )

                    if response.status_code == 429:
                        self.log_info(f"[限制] 遇到并发限制，等待30秒...")
                        time.sleep(30)
                        # 重试
                        response = session.post(
                            'https://api.worldquantbrain.com/simulations',
                            json=single_sim
                        )

                    response.raise_for_status()

                    # 获取进度URL
                    progress_url = response.headers.get('Location')
                    if not progress_url:
                        self.log_error(f"[错误] 未获取到进度URL")
                        continue
                    
                    progress_urls.append(progress_url)
                    self.log_info(f"[提交] ✅ 公式已提交: {formula_info['formula_name']}")

                self.log_info(f"[提交] ✅ 组 {group_index + 1} 的 {len(group)} 条公式已全部提交")

                # 等待所有回测完成
                results_list = []
                for idx, progress_url in enumerate(progress_urls):
                    self.log_info(f"[等待] 等待第 {idx + 1} 条公式回测完成...")
                    result = self.wait_for_completion(progress_url)
                    results_list.append(result)

                # 保存结果
                group_result = {
                    'group_index': group_index,
                    'formulas': [f['formula_name'] for f in group],
                    'statuses': [r.get('status', 'UNKNOWN') for r in results_list],
                    'results': results_list
                }
                results.append(group_result)

                # 标记为已完成
                completed_groups.add(group_index)

                # 保存进度
                self.save_progress(group_index, list(completed_groups), results, progress_file)

                # 组间延迟
                if group_index < len(groups) - 1:
                    self.log_info(f"[等待] 等待10秒后处理下一组...")
                    time.sleep(10)

            except Exception as e:
                self.log_error(f"[错误] 组 {group_index} 回测失败: {str(e)}")
                # 保存进度
                self.save_progress(group_index, list(completed_groups), results, progress_file)
                # 尝试重新登录并继续
                self.log_info(f"[重试] 尝试重新登录...")
                if self.login_with_retry():
                    continue
                else:
                    break

        self.log_info(f"\n{'=' * 80}")
        self.log_info(f"[完成] 批量回测完成")
        self.log_info(f"{'=' * 80}")
        self.log_info(f"总组数: {len(groups)}")
        self.log_info(f"完成组数: {len(completed_groups)}")
        self.log_info(f"失败组数: {len(groups) - len(completed_groups)}")

        return results