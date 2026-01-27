"""
策略分析师智能体
将研报文本转化为量化逻辑描述
"""

import json
from typing import Dict, Any
from crewai import Task
from agents.base_agent import BaseAgent
from tools.ai_client import get_ai_client


class StrategyAnalystAgent(BaseAgent):
    """
    策略分析师智能体
    """

    def __init__(self, config_path: str = "config.yaml", ai_model: str = "deepseek"):
        """
        初始化策略分析师智能体

        Args:
            config_path: 配置文件路径
            ai_model: AI模型选择 (deepseek, qwen)
        """
        super().__init__(
            name="StrategyAnalyst",
            role="量化策略分析师",
            goal="将金融研报的自然语言描述转化为清晰的量化逻辑",
            backstory="你是一位资深的量化策略分析师，擅长从研报中提取核心策略思想，并将其转化为可执行的量化逻辑。你能够识别关键参数、条件和预期关系。",
            config_path=config_path
        )
        self.ai_client = get_ai_client(ai_model, config_path)
        self.log_info(f"策略分析师智能体初始化完成，使用AI模型: {ai_model}")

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
        分析研报（使用真实AI）

        Args:
            report_text: 研报文本

        Returns:
            分析结果
        """
        try:
            self.log_info("开始使用AI分析研报策略")

            # 构建AI提示
            system_prompt = """你是一位资深的量化策略分析师，擅长从金融研报中提取核心策略思想，并将其转化为可执行的量化逻辑。

请分析以下研报，提取量化策略的关键信息，并返回JSON格式的结果。

返回格式要求：
{
    "core_logic": "策略的核心思想描述（1-2句话）",
    "involved_fields": ["market_cap", "pe_ratio", ...],
    "time_period": "daily/weekly/monthly",
    "expected_relation": "positive/negative",
    "key_conditions": [
        {"field": "market_cap", "operator": "<", "value": "50亿"},
        {"field": "pe_ratio", "operator": "<", "value": "30"}
    ],
    "parameters": {
        "threshold": "50亿",
        "pe_limit": "30"
    }
}

注意事项：
1. involved_fields使用英文字段名，如market_cap, pe_ratio, close, volume等
2. time_period只能是daily/weekly/monthly之一
3. expected_relation只能是positive/negative之一
4. key_conditions中的field也使用英文字段名
5. 确保返回的是有效的JSON格式
"""

            user_prompt = f"""请分析以下研报内容：

{report_text}

请提取量化策略的关键信息。"""

            # 调用AI
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

            result = self.ai_client.chat_sync(messages)

            if not result["success"]:
                self.log_error(f"AI分析失败: {result['error']}")
                return self.handle_error(Exception(result['error']), "AI分析失败")

            # 解析AI返回的JSON
            try:
                # 提取JSON部分（AI可能返回额外的文本）
                content = result["content"]
                json_start = content.find("{")
                json_end = content.rfind("}") + 1

                if json_start >= 0 and json_end > json_start:
                    json_str = content[json_start:json_end]
                    analysis = json.loads(json_str)
                else:
                    # 如果找不到JSON，尝试直接解析
                    analysis = json.loads(content)

                # 验证必要字段
                required_fields = ["core_logic", "involved_fields", "time_period", "expected_relation"]
                for field in required_fields:
                    if field not in analysis:
                        analysis[field] = ""

                self.log_info(f"AI策略分析完成，识别到 {len(analysis.get('involved_fields', []))} 个字段")
                return analysis

            except json.JSONDecodeError as e:
                self.log_error(f"解析AI返回结果失败: {str(e)}")
                # 返回默认结果
                return {
                    "core_logic": content[:200],
                    "involved_fields": [],
                    "time_period": "daily",
                    "expected_relation": "positive",
                    "key_conditions": [],
                    "parameters": {}
                }

        except Exception as e:
            return self.handle_error(e, "分析研报时发生错误")