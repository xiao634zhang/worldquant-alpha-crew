"""
策略分析师智能体
将研报文本转化为量化逻辑描述
"""

from typing import Dict, Any
from crewai import Task
from agents.base_agent import BaseAgent


class StrategyAnalystAgent(BaseAgent):
    """
    策略分析师智能体
    """

    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化策略分析师智能体

        Args:
            config_path: 配置文件路径
        """
        super().__init__(
            name="StrategyAnalyst",
            role="量化策略分析师",
            goal="将金融研报的自然语言描述转化为清晰的量化逻辑",
            backstory="你是一位资深的量化策略分析师，擅长从研报中提取核心策略思想，并将其转化为可执行的量化逻辑。你能够识别关键参数、条件和预期关系。",
            config_path=config_path
        )
        self.log_info("策略分析师智能体初始化完成")

    def create_analysis_task(
        self,
        report_text: str
    ) -> Task:
        """
        创建策略分析任务

        Args:
            report_text: 研报文本

        Returns:
            CrewAI Task对象
        """
        description = f"""
        分析以下金融研报，提取量化策略逻辑：

        研报内容:
        {report_text}

        请提取以下信息：
        1. 核心逻辑：策略的核心思想
        2. 涉及字段：需要使用的数据字段（如市值、市盈率、价格等）
        3. 时间周期：策略适用的周期（日、周、月等）
        4. 预期关系：因子与收益的预期关系（正相关、负相关）
        5. 关键条件：策略中的筛选条件
        6. 参数设置：关键参数的值

        返回结构化的策略分析结果。
        """

        expected_output = """
        {
            "core_logic": "核心策略逻辑描述",
            "involved_fields": ["字段1", "字段2", ...],
            "time_period": "daily/weekly/monthly",
            "expected_relation": "positive/negative",
            "key_conditions": [
                {"field": "字段名", "operator": "操作符", "value": "值"}
            ],
            "parameters": {
                "参数名": "参数值"
            }
        }
        """

        return self.create_task(
            description=description,
            expected_output=expected_output
        )

    def analyze(self, report_text: str) -> Dict[str, Any]:
        """
        分析研报（向后兼容的方法）

        Args:
            report_text: 研报文本

        Returns:
            分析结果
        """
        try:
            self.log_info("开始分析研报策略")

            # 简单的分析逻辑（后续可以使用AI增强）
            result = {
                "core_logic": "",
                "involved_fields": [],
                "time_period": "daily",
                "expected_relation": "positive",
                "key_conditions": [],
                "parameters": {}
            }

            # 识别常见字段
            field_keywords = {
                "市值": "market_cap",
                "市盈率": "pe_ratio",
                "市净率": "pb_ratio",
                "收盘价": "close",
                "开盘价": "open",
                "最高价": "high",
                "最低价": "low",
                "成交量": "volume",
                "换手率": "turnover_rate",
                "涨跌幅": "returns"
            }

            for cn_name, en_name in field_keywords.items():
                if cn_name in report_text:
                    result["involved_fields"].append(en_name)

            # 识别时间周期
            if "月" in report_text:
                result["time_period"] = "monthly"
            elif "周" in report_text:
                result["time_period"] = "weekly"

            # 识别核心逻辑（简单提取）
            result["core_logic"] = report_text[:100] + "..."

            self.log_info(f"策略分析完成，识别到 {len(result['involved_fields'])} 个字段")
            return result

        except Exception as e:
            return self.handle_error(e, "分析研报时发生错误")