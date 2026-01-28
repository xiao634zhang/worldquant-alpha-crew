"""
回测师智能体
调用WorldQuant平台API执行回测并返回指标
"""

import json
import os
import re
from typing import Dict, Any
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
        self.log_info("回测师智能体初始化完成")

        # 初始化WorldQuant客户端
        self.wq_client = WorldQuantClient(config_path)

        # 加载WorldQuant平台数据规范
        self.worldquant_fields = []
        self.worldquant_operators = []
        self.load_worldquant_specs()

    def load_worldquant_specs(self):
        """加载WorldQuant平台的数据字段和操作符"""
        specs_file = 'worldquant_specs.json'
        common_fields_file = 'common_fields.json'

        try:
            # 加载完整的数据规范
            if os.path.exists(specs_file):
                with open(specs_file, 'r', encoding='utf-8') as f:
                    specs = json.load(f)
                    self.worldquant_fields = [f['id'] for f in specs.get('fields', [])]
                    self.log_info(f"从WorldQuant平台加载了 {len(self.worldquant_fields)} 个数据字段")
            else:
                self.log_warning(f"未找到 {specs_file}，将使用通用字段列表")
                self.worldquant_fields = ['cap', 'close', 'open', 'high', 'low', 'volume', 'returns', 'eps']

            # 加载常用字段映射
            if os.path.exists(common_fields_file):
                with open(common_fields_file, 'r', encoding='utf-8') as f:
                    common = json.load(f)
                    # 获取所有操作符
                    self.worldquant_operators = common.get('common_operators', [])
                    self.log_info(f"加载了 {len(self.worldquant_operators)} 个常用操作符")
            else:
                self.worldquant_operators = [
                    'rank', 'zscore', 'ts_mean', 'ts_stddev', 'ts_sum', 'ts_max', 'ts_min',
                    'ts_rank', 'ts_delta', 'ts_corr', 'delay', 'sign', 'abs', 'log', 'exp',
                    'power', 'sqrt', 'min', 'max', 'mean', 'stddev', 'sum'
                ]
                self.log_warning(f"未找到 {common_fields_file}，使用默认操作符列表")

        except Exception as e:
            self.log_error(f"加载WorldQuant数据规范失败: {str(e)}")
            # 使用默认值
            self.worldquant_fields = ['cap', 'close', 'open', 'high', 'low', 'volume', 'returns']
            self.worldquant_operators = ['rank', 'ts_mean', 'ts_stddev', 'ts_sum']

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

            # 解析绩效指标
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
                "raw_data": result_data
            }

            self.log_info(f"回测完成，年化收益: {performance.get('annual_return', 0):.2%}")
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

        # 过滤掉操作符和关键字
        keywords = set(self.worldquant_operators + [
            'if', 'else', 'and', 'or', 'not', 'true', 'false', 'null',
            'x', 'n', 'y', 'abs', 'log', 'exp', 'sign', 'sqrt', 'power',
            'rank', 'zscore', 'ts_mean', 'ts_stddev', 'ts_sum', 'ts_max', 'ts_min',
            'ts_rank', 'ts_delta', 'ts_corr', 'delay', 'sign'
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