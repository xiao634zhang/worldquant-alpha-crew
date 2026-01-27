"""
回测师智能体
调用WorldQuant平台API执行回测并返回指标
"""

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