"""
评审员智能体
评估回测结果并提出优化建议
"""

from typing import Dict, Any
from crewai import Task
from agents.base_agent import BaseAgent


class CriticAgent(BaseAgent):
    """
    评审员智能体
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化评审员智能体

        Args:
            config_path: 配置文件路径
        """
        super().__init__(
            name="Critic",
            role="Alpha因子评审专家",
            goal="评估Alpha因子的有效性并提出优化建议",
            backstory="你是一位经验丰富的Alpha因子评审专家，擅长分析回测结果，评估因子的有效性和稳健性。你能够识别因子的问题并提出切实可行的优化建议。",
            config_path=config_path
        )
        self.log_info("评审员智能体初始化完成")

    def create_evaluation_task(
        self,
        backtest_result: Dict[str, Any],
        original_logic: str
    ) -> Task:
        """
        创建评估任务

        Args:
            backtest_result: 回测结果
            original_logic: 原始策略逻辑

        Returns:
            CrewAI Task对象
        """
        description = f"""
        评估以下Alpha因子的回测结果：

        原始策略逻辑:
        {original_logic}

        回测结果:
        {backtest_result}

        请从以下方面进行评估：
        1. 收益表现：年化收益率是否达标
        2. 风险控制：最大回撤是否可接受
        3. 风险调整收益：夏普比率是否合理
        4. 逻辑一致性：回测结果是否符合原始逻辑预期
        5. 稳健性：因子是否过度拟合

        提供评估结论和优化建议（如果需要）。
        """

        expected_output = """
        {
            "overall_rating": "优秀/良好/一般/较差",
            "score": 综合评分(0-100),
            "strengths": ["优点列表"],
            "weaknesses": ["缺点列表"],
            "is_valid": true/false,
            "recommendation": "继续使用/优化/终止",
            "optimization_suggestions": ["优化建议列表"]
        }
        """

        return self.create_task(
            description=description,
            expected_output=expected_output
        )

    def evaluate(
        self,
        backtest_result: Dict[str, Any],
        original_logic: str
    ) -> Dict[str, Any]:
        """
        评估回测结果（向后兼容的方法）

        Args:
            backtest_result: 回测结果
            original_logic: 原始策略逻辑

        Returns:
            评估结果
        """
        try:
            self.log_info("开始评估Alpha因子")

            perf = backtest_result.get("performance", {})

            # 计算评分
            score = 0
            strengths = []
            weaknesses = []

            # 年化收益率评估
            annual_return = perf.get("annual_return", 0)
            if annual_return > 0.15:
                score += 30
                strengths.append(f"年化收益率优秀 ({annual_return:.2%})")
            elif annual_return > 0.10:
                score += 20
                strengths.append(f"年化收益率良好 ({annual_return:.2%})")
            else:
                weaknesses.append(f"年化收益率偏低 ({annual_return:.2%})")

            # 夏普比率评估
            sharpe_ratio = perf.get("sharpe_ratio", 0)
            if sharpe_ratio > 1.5:
                score += 30
                strengths.append(f"夏普比率优秀 ({sharpe_ratio:.2f})")
            elif sharpe_ratio > 1.0:
                score += 20
                strengths.append(f"夏普比率良好 ({sharpe_ratio:.2f})")
            else:
                weaknesses.append(f"夏普比率偏低 ({sharpe_ratio:.2f})")

            # 最大回撤评估
            max_drawdown = perf.get("max_drawdown", 0)
            if max_drawdown < 0.10:
                score += 20
                strengths.append(f"最大回撤控制良好 ({max_drawdown:.2%})")
            elif max_drawdown < 0.20:
                score += 10
                strengths.append(f"最大回撤可控 ({max_drawdown:.2%})")
            else:
                weaknesses.append(f"最大回撤偏大 ({max_drawdown:.2%})")

            # 胜率评估
            win_rate = perf.get("win_rate", 0)
            if win_rate > 0.55:
                score += 20
                strengths.append(f"胜率较高 ({win_rate:.2%})")
            else:
                weaknesses.append(f"胜率偏低 ({win_rate:.2%})")

            # 综合评级
            if score >= 80:
                overall_rating = "优秀"
                recommendation = "继续使用"
            elif score >= 60:
                overall_rating = "良好"
                recommendation = "继续使用"
            elif score >= 40:
                overall_rating = "一般"
                recommendation = "优化"
            else:
                overall_rating = "较差"
                recommendation = "终止"

            result = {
                "overall_rating": overall_rating,
                "score": score,
                "strengths": strengths,
                "weaknesses": weaknesses,
                "is_valid": score >= 60,
                "recommendation": recommendation,
                "optimization_suggestions": self._generate_suggestions(weaknesses)
            }

            self.log_info(f"评估完成，评级: {overall_rating}，评分: {score}")
            return result

        except Exception as e:
            return self.handle_error(e, "评估因子时发生错误")

    def _generate_suggestions(self, weaknesses: list) -> list:
        """
        根据弱点生成优化建议

        Args:
            weaknesses: 弱点列表

        Returns:
            优化建议列表
        """
        suggestions = []

        for weakness in weaknesses:
            if "年化收益率" in weakness:
                suggestions.append("考虑添加更多有效因子，提高因子暴露度")
            elif "夏普比率" in weakness:
                suggestions.append("优化风险调整收益，降低因子波动性")
            elif "最大回撤" in weakness:
                suggestions.append("增加风险控制机制，如止损或仓位管理")
            elif "胜率" in weakness:
                suggestions.append("优化因子逻辑，提高预测准确性")

        return suggestions