"""
Alpha工程师智能体
将量化逻辑转换为WorldQuant语法的Alpha公式
"""

import json
import os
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

        # 加载WorldQuant平台数据规范
        self.worldquant_fields = []
        self.worldquant_operators = []
        self.load_worldquant_specs()

    def load_worldquant_specs(self):
        """加载WorldQuant平台的数据字段和操作符"""
        specs_file = 'worldquant_specs.json'
        operators_file = 'worldquant_operators.json'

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

            # 加载操作符（从WorldQuant API爬取的完整列表）
            if os.path.exists(operators_file):
                with open(operators_file, 'r', encoding='utf-8') as f:
                    op_data = json.load(f)
                    self.worldquant_operators = op_data.get('operators', [])
                    self.log_info(f"从WorldQuant API加载了 {len(self.worldquant_operators)} 个操作符")
            else:
                self.worldquant_operators = [
                    'rank', 'zscore', 'ts_mean', 'ts_stddev', 'ts_sum', 'ts_max', 'ts_min',
                    'ts_rank', 'ts_delta', 'ts_corr', 'delay', 'sign', 'abs', 'log', 'exp',
                    'power', 'sqrt', 'min', 'max', 'mean', 'stddev', 'sum'
                ]
                self.log_warning(f"未找到 {operators_file}，使用默认操作符列表")

        except Exception as e:
            self.log_error(f"加载WorldQuant数据规范失败: {str(e)}")
            # 使用默认值
            self.worldquant_fields = ['cap', 'close', 'open', 'high', 'low', 'volume', 'returns']
            self.worldquant_operators = ['rank', 'ts_mean', 'ts_stddev', 'ts_sum']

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

            # 构建WorldQuant真实字段列表（发送所有字段）
            # 测试证明DeepSeek可以处理所有2645个字段（约31,846 tokens）
            available_fields_text = "\n".join([
                f"- {field}" for field in self.worldquant_fields
            ])

            # 构建操作符列表（包含详细定义和描述）
            operators_with_details = []
            for op in self.worldquant_operators:
                op_name = op.get('name', '')
                op_def = op.get('definition', '')
                op_desc = op.get('description', '')
                op_category = op.get('category', '')
                
                op_text = f"- {op_name} ({op_category}): {op_def}"
                if op_desc:
                    op_text += f"\n  {op_desc}"
                operators_with_details.append(op_text)
            
            operators_text = "\n".join(operators_with_details)

            # 构建AI提示
            system_prompt = f"""你是一位精通WorldQuant平台的Alpha因子工程师，熟悉平台的所有数据字段、操作符和函数。

请根据策略分析结果，生成符合WorldQuant语法的Alpha因子公式。

【重要】WorldQuant平台字段和操作符规范：

1. WorldQuant平台共有 {len(self.worldquant_fields)} 个数据字段（以下为完整列表）：
{available_fields_text}

2. WorldQuant平台支持的操作符和函数（共{len(self.worldquant_operators)}个，包含完整定义）：
{operators_text}

3. 常用字段使用说明：
   - 市值字段：使用 "cap" (不是market_cap)
   - 市盈率字段：使用 "news_pe_ratio" (不是pe_ratio)
   - 每股收益：使用 "eps"
   - 价格字段：使用 close, open, high, low
   - 成交量：使用 volume
   - 收益率：使用 returns
   - 股息率：使用 "news_dividend_yield"

4. 重要提醒：
   - 每个操作符都有详细的定义和使用说明（见上面列表）
   - 请严格按照操作符的定义格式使用（如ts_mean(x, d)中的d表示天数）
   - 时间序列操作符需要指定天数参数（如ts_mean(x, 20)表示20日均值）
   - 逻辑操作符用于条件判断（如and, or, if_else等）
   - 分组操作符需要指定分组变量（如group_zscore(x, industry)表示行业内归一化）

返回格式要求（必须严格遵循）：
{{
    "formula_name": "alpha_xxx",
    "formula": "完整的WorldQuant公式（可以使用上面列表中的任何字段）",
    "description": "公式描述（1-2句话）",
    "fields_used": ["cap", "close", "returns", ...],  // 必须是上面列表中存在的真实字段
    "logic_explanation": "逻辑说明（1-2句话）"
}}

注意事项：
1. ⚠️ 公式必须使用WorldQuant平台真实存在的字段（从上面的2645个字段中选择）
2. ⚠️ 如果策略分析中提到的字段名称与WorldQuant不一致，请使用最相似的替代字段
3. ⚠️ 确保返回的fields_used中所有字段都在WorldQuant平台存在
4. ⚠️ 你可以使用上面列表中的任何字段，不限于示例字段
5. 充分利用rank、ts_mean等函数
6. 处理异常值和极端情况
7. 确保公式结构清晰、高效
8. 确保返回的是有效的JSON格式
"""

            user_prompt = f"""请根据以下策略分析生成Alpha因子公式：

策略核心逻辑：{strategy_analysis.get('core_logic', '')}
涉及字段：{strategy_analysis.get('involved_fields', [])}
时间周期：{strategy_analysis.get('time_period', 'daily')}
预期关系：{strategy_analysis.get('expected_relation', 'positive')}
关键条件：{strategy_analysis.get('key_conditions', [])}

请生成WorldQuant语法的Alpha因子公式。
你可以使用上面列出的任何WorldQuant字段（共{len(self.worldquant_fields)}个字段）。
如果策略分析中提到的字段名称不一致，请使用WorldQuant中最相似的字段。"""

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

                # 验证字段是否都在WorldQuant平台存在
                validation_result = self.validate_formula_fields(formula_result)
                if not validation_result["valid"]:
                    self.log_warning(f"公式包含不存在的字段: {validation_result['missing_fields']}")
                    formula_result["validation_warning"] = validation_result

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

    def validate_formula_fields(self, formula_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证公式中使用的字段是否都在WorldQuant平台存在

        Args:
            formula_result: AI生成的公式结果

        Returns:
            验证结果
        """
        used_fields = formula_result.get("fields_used", [])
        formula_str = formula_result.get("formula", "")

        # 从公式字符串中提取字段名
        import re
        pattern = r'\b[a-z_][a-z0-9_]*\b'
        all_words = set(re.findall(pattern, formula_str.lower()))

        # 从worldquant_operators中提取操作符名称（现在它包含字典）
        operator_names = [op.get('name', '') for op in self.worldquant_operators if isinstance(op, dict)]
        
        # 过滤掉操作符和关键字
        keywords = set(operator_names + [
            'if', 'else', 'and', 'or', 'not', 'true', 'false', 'null',
            'x', 'n', 'y', 'abs', 'log', 'exp', 'sign', 'sqrt', 'power'
        ])

        # 获取公式中实际使用的字段
        formula_fields = list(all_words - keywords)

        # 合并fields_used和formula中提取的字段
        all_used_fields = set(used_fields + formula_fields)

        # 验证字段是否存在
        worldquant_field_set = set(self.worldquant_fields)
        missing_fields = [f for f in all_used_fields if f not in worldquant_field_set]
        matched_fields = [f for f in all_used_fields if f in worldquant_field_set]

        return {
            "valid": len(missing_fields) == 0,
            "matched_fields": matched_fields,
            "missing_fields": missing_fields,
            "total_used": len(all_used_fields),
            "matched_count": len(matched_fields),
            "missing_count": len(missing_fields)
        }