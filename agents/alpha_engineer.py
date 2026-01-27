"""
Alpha工程师智能体
将量化逻辑转换为WordQuant语法的Alpha公式
"""

from typing import Dict, Any
from crewai import Task
from agents.base_agent import BaseAgent


class AlphaEngineerAgent(BaseAgent):
    """
    Alpha工程师智能体
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化Alpha工程师智能体

        Args:
            config_path: 配置文件路径
        """
        super().__init__(
            name="AlphaEngineer",
            role="Alpha因子工程师",
            goal="将量化策略逻辑转化为符合WordQuant语法的Alpha因子公式",
            backstory="你是一位精通WordQuant平台的Alpha因子工程师，熟悉平台的所有数据字段、操作符和函数。你能够将复杂的量化逻辑转化为高效、准确的Alpha公式。",
            config_path=config_path
        )
        self.log_info("Alpha工程师智能体初始化完成")

    def create_formula_task(
        self,
        strategy_analysis: Dict[str, Any]
    ) -> Task:
        """
        创建公式生成任务

        Args:
            strategy_analysis: 策略分析结果

        Returns:
            CrewAI Task对象
        """
        description = f"""
        根据以下策略分析结果，生成WordQuant语法的Alpha因子公式：

        策略分析:
        {strategy_analysis}

        要求：
        1. 使用WordQuant平台支持的数据字段和操作符
        2. 公式结构清晰，易于理解和维护
        3. 充分利用时间序列函数（如ts_mean、rank等）
        4. 处理异常值和极端情况
        5. 确保公式能够高效计算

        返回完整的Alpha因子公式，包含公式名称和详细说明。
        """

        expected_output = """
        {
            "formula_name": "alpha_xxx",
            "formula": "完整的WordQuant公式",
            "description": "公式描述",
            "fields_used": ["使用的字段列表"],
            "logic_explanation": "逻辑说明"
        }
        """

        return self.create_task(
            description=description,
            expected_output=expected_output
        )

    def generate_formula(self, strategy_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成Alpha公式（向后兼容的方法）

        Args:
            strategy_analysis: 策略分析结果

        Returns:
            公式生成结果
        """
        try:
            self.log_info("开始生成Alpha因子公式")

            # 简单的公式生成逻辑（后续可以使用AI增强）
            fields = strategy_analysis.get("involved_fields", [])
            expected_relation = strategy_analysis.get("expected_relation", "positive")

            # 构建基础公式
            formula_parts = []

            # 添加字段部分
            for field in fields:
                if field == "market_cap":
                    formula_parts.append(f"rank({field}) * -1")  # 市值通常反向
                elif field == "pe_ratio":
                    formula_parts.append(f"({field} < 30)")  # 低市盈率
                elif field == "close":
                    formula_parts.append(f"({field} > ts_mean({field}, 20))")  # 价格突破均线
                elif field == "volume":
                    formula_parts.append(f"({field} > ts_mean({field}, 5))")  # 成交量放大
                else:
                    formula_parts.append(f"rank({field})")

            # 组合公式
            if formula_parts:
                formula = " * ".join(formula_parts)
            else:
                formula = "rank(close)"

            # 根据预期关系调整
            if expected_relation == "negative":
                formula = f"-1 * ({formula})"

            result = {
                "formula_name": f"alpha_{len(fields)}factors",
                "formula": formula,
                "description": f"基于策略生成的{len(fields)}因子组合",
                "fields_used": fields,
                "logic_explanation": f"使用{'负相关' if expected_relation == 'negative' else '正相关'}逻辑组合{len(fields)}个因子"
            }

            self.log_info(f"Alpha公式生成完成: {result['formula_name']}")
            return result

        except Exception as e:
            return self.handle_error(e, "生成Alpha公式时发生错误")