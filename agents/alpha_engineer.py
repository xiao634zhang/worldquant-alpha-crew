"""
Alpha工程师智能体
将量化逻辑转换为WorldQuant语法的Alpha公式
"""

import json
from typing import Dict, Any
from crewai import Task
from agents.base_agent import BaseAgent
from tools.ai_client import get_ai_client


class AlphaEngineerAgent(BaseAgent):
    """
    Alpha工程师智能体
    """

    def __init__(self, config_path: str = "config.yaml", ai_model: str = "deepseek"):
        """
        初始化Alpha工程师智能体

        Args:
            config_path: 配置文件路径
            ai_model: AI模型选择 (deepseek, qwen)
        """
        super().__init__(
            name="AlphaEngineer",
            role="Alpha因子工程师",
            goal="将量化策略逻辑转化为符合WorldQuant语法的Alpha因子公式",
            backstory="你是一位精通WorldQuant平台的Alpha因子工程师，熟悉平台的所有数据字段、操作符和函数。你能够将复杂的量化逻辑转化为高效、准确的Alpha公式。",
            config_path=config_path
        )
        self.ai_client = get_ai_client(ai_model, config_path)
        self.log_info(f"Alpha工程师智能体初始化完成，使用AI模型: {ai_model}")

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
        根据以下策略分析结果，生成WorldQuant语法的Alpha因子公式：

        策略分析:
        {strategy_analysis}

        要求：
        1. 使用WorldQuant平台支持的数据字段和操作符
        2. 公式结构清晰，易于理解和维护
        3. 充分利用时间序列函数（如ts_mean、rank等）
        4. 处理异常值和极端情况
        5. 确保公式能够高效计算

        返回完整的Alpha因子公式，包含公式名称和详细说明。
        """

        expected_output = """
        {
            "formula_name": "alpha_xxx",
            "formula": "完整的WorldQuant公式",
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
        生成Alpha公式（使用真实AI）

        Args:
            strategy_analysis: 策略分析结果

        Returns:
            公式生成结果
        """
        try:
            self.log_info("开始使用AI生成Alpha因子公式")

            # 构建AI提示
            system_prompt = """你是一位精通WorldQuant平台的Alpha因子工程师，熟悉平台的所有数据字段、操作符和函数。

请根据策略分析结果，生成符合WorldQuant语法的Alpha因子公式。

WorldQuant常用字段：
- market_cap: 市值
- pe_ratio: 市盈率
- pb_ratio: 市净率
- close: 收盘价
- open: 开盘价
- high: 最高价
- low: 最低价
- volume: 成交量
- returns: 收益率
- turnover_rate: 换手率

WorldQuant常用函数：
- rank(x): 计算排名
- ts_mean(x, n): 计算n日均值
- ts_stddev(x, n): 计算n日标准差
- ts_sum(x, n): 计算n日和
- delta(x, n): 计算n日差值
- log(x): 对数
- abs(x): 绝对值
- sign(x): 符号函数
- corr(x, y, n): 计算n日相关系数
- covariance(x, y, n): 计算n日协方差

返回格式要求：
{
    "formula_name": "alpha_xxx",
    "formula": "完整的WorldQuant公式",
    "description": "公式描述（1-2句话）",
    "fields_used": ["market_cap", "pe_ratio", ...],
    "logic_explanation": "逻辑说明（1-2句话）"
}

注意事项：
1. 公式必须使用WorldQuant支持的语法
2. 充分利用rank、ts_mean等函数
3. 处理异常值和极端情况
4. 确保公式结构清晰、高效
5. 确保返回的是有效的JSON格式
"""

            user_prompt = f"""请根据以下策略分析生成Alpha因子公式：

策略核心逻辑：{strategy_analysis.get('core_logic', '')}
涉及字段：{strategy_analysis.get('involved_fields', [])}
时间周期：{strategy_analysis.get('time_period', 'daily')}
预期关系：{strategy_analysis.get('expected_relation', 'positive')}
关键条件：{strategy_analysis.get('key_conditions', [])}

请生成WorldQuant语法的Alpha因子公式。"""

            # 调用AI
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

            result = self.ai_client.chat_sync(messages)

            if not result["success"]:
                self.log_error(f"AI生成公式失败: {result['error']}")
                return self.handle_error(Exception(result['error']), "AI生成公式失败")

            # 解析AI返回的JSON
            try:
                # 提取JSON部分（AI可能返回额外的文本）
                content = result["content"]
                json_start = content.find("{")
                json_end = content.rfind("}") + 1

                if json_start >= 0 and json_end > json_start:
                    json_str = content[json_start:json_end]
                    formula_result = json.loads(json_str)
                else:
                    # 如果找不到JSON，尝试直接解析
                    formula_result = json.loads(content)

                # 验证必要字段
                required_fields = ["formula_name", "formula", "description"]
                for field in required_fields:
                    if field not in formula_result:
                        formula_result[field] = ""

                if "fields_used" not in formula_result:
                    formula_result["fields_used"] = strategy_analysis.get("involved_fields", [])

                if "logic_explanation" not in formula_result:
                    formula_result["logic_explanation"] = formula_result["description"]

                self.log_info(f"AI生成Alpha公式完成: {formula_result['formula_name']}")
                return formula_result

            except json.JSONDecodeError as e:
                self.log_error(f"解析AI返回结果失败: {str(e)}")
                # 返回默认结果
                return {
                    "formula_name": "alpha_default",
                    "formula": "rank(close)",
                    "description": content[:200],
                    "fields_used": strategy_analysis.get("involved_fields", []),
                    "logic_explanation": "默认公式"
                }

        except Exception as e:
            return self.handle_error(e, "生成Alpha公式时发生错误")