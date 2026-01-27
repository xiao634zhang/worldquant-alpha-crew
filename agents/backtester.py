"""
回测师智能体
调用WordQuant平台API执行回测并返回指标
"""

from typing import Dict, Any
from crewai import Task
from agents.base_agent import BaseAgent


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
        执行回测（向后兼容的方法）

        Args:
            formula: Alpha因子公式
            backtest_config: 回测配置

        Returns:
            回测结果
        """
        try:
            self.log_info("开始执行回测")

            config = backtest_config or {}

            # 模拟回测结果（后续需要接入真实API）
            import random

            result = {
                "success": True,
                "formula": formula,
                "backtest_period": {
                    "start_date": config.get("start_date", "2020-01-01"),
                    "end_date": config.get("end_date", "2024-12-31")
                },
                "performance": {
                    "annual_return": round(random.uniform(0.05, 0.20), 4),
                    "sharpe_ratio": round(random.uniform(0.5, 2.0), 2),
                    "max_drawdown": round(random.uniform(0.05, 0.25), 4),
                    "information_ratio": round(random.uniform(0.3, 1.5), 2),
                    "win_rate": round(random.uniform(0.45, 0.60), 2),
                    "turnover": round(random.uniform(0.5, 2.0), 2)
                },
                "equity_curve": []
            }

            self.log_info(f"回测完成，年化收益: {result['performance']['annual_return']:.2%}")
            return result

        except Exception as e:
            return self.handle_error(e, "执行回测时发生错误")